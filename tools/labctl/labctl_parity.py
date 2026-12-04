#!/usr/bin/env python3
"""Compare labctl's CLI and Client against a caller-supplied MCP endpoint."""
import time

_cli_started = time.monotonic() if __name__ == "__main__" else None

import argparse
import importlib.util
import io
import ipaddress
import json
import os
from pathlib import Path
import re
import socket
import sys
from contextlib import redirect_stderr, redirect_stdout
from urllib.parse import unquote


_spec = importlib.util.spec_from_file_location("labctl", Path(__file__).with_name("labctl.py"))
labctl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(labctl)

_GROUP = re.compile(r"[A-Za-z0-9_-]{1,64}")
_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")
_NUMERIC_LABEL = re.compile(r"[0-9]+|0[xX][0-9A-Fa-f]*")
_OCTET = re.compile(r"0|[1-9][0-9]{0,2}")
_ESCAPE = r"%[0-9A-Fa-f]{2}"
_ENDPOINT = re.compile(
    r"https?://(?P<host>\[[0-9A-Fa-f:.]+\]|[A-Za-z0-9.-]+)"
    r"(?::(?P<port>[0-9]{1,5}))?"
    r"(?P<path>(?:/(?:[A-Za-z0-9._~!$&'()*+,=:@-]|" + _ESCAPE + r")*)*/mcp)"
    r"(?:\?(?:[A-Za-z0-9._~!$&'()*+,;=:@/?-]|" + _ESCAPE + r")*)?"
)
_TOOL = "labinfo__endpoints_list"
_PATH_KEYS = frozenset({
    "tools", "name", "title", "description", "inputSchema", "input_schema",
    "outputSchema", "annotations", "content", "type", "text", "isError",
    "structuredContent", "_meta", "properties", "required",
})
_TYPE_NAMES = {
    str: "string", int: "integer", float: "float", bool: "boolean",
    type(None): "null", dict: "object", list: "array",
}
_ERROR_KINDS = frozenset({
    "timeout", "transport", "rpc", "tool", "pagination", "redirect", "usage_error", "internal",
})


class UsageError(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError("args")


def _arguments(argv):
    try:
        labctl._reject_token_flags(argv)
        parser = Parser(add_help=False, allow_abbrev=False)
        parser.add_argument("--endpoint")
        parser.add_argument("--group", default="integration")
        parser.add_argument("--timeout")
        parser.add_argument("--token-file")
        return parser.parse_args(argv)
    except (UsageError, labctl.LabctlError):
        return None


def _ipv4(host):
    octets = host.split(".")
    return len(octets) == 4 and all(
        _OCTET.fullmatch(octet) and int(octet) <= 255 for octet in octets
    )


def _valid_host(host):
    if host.startswith("["):
        literal = host[1:-1]
        if "." in literal and not _ipv4(literal.rsplit(":", 1)[-1]):
            return False
        try:
            ipaddress.IPv6Address(literal)
        except ValueError:
            return False
        return True
    if _ipv4(host):
        return True
    labels = host.split(".")
    return (
        len(host) <= 253 and len(labels) <= 127
        and not _NUMERIC_LABEL.fullmatch(labels[-1])
        and all(_LABEL.fullmatch(label) for label in labels)
    )


def _validate_endpoint(endpoint):
    if not endpoint:
        raise UsageError("endpoint")
    try:
        labctl._parse_url(endpoint)
    except labctl.LabctlError:
        raise UsageError("endpoint") from None
    match = _ENDPOINT.fullmatch(endpoint)
    if not match or not _valid_host(match["host"]):
        raise UsageError("endpoint")
    if match["port"] is not None and not 1 <= int(match["port"]) <= 65535:
        raise UsageError("endpoint")
    path = match["path"]
    decoded = unquote(path)
    if "/v0/groups/" in decoded or decoded.count("/") != path.count("/"):
        raise UsageError("endpoint")


def _settings(args, token):
    if args is None:
        raise UsageError("args")
    if token:
        try:
            token.encode("iso-8859-1")
        except UnicodeEncodeError:
            raise UsageError("token") from None
    _validate_endpoint(args.endpoint)
    if not _GROUP.fullmatch(args.group):
        raise UsageError("group")
    prefix, separator, query = args.endpoint.partition("?")
    group_url = prefix[:-len("/mcp")] + "/v0/groups/" + args.group + "/mcp" + separator + query
    try:
        timeout = labctl._parse_timeout(args.timeout)
        if timeout is None:
            timeout = labctl._parse_timeout(os.environ.get("LABCTL_TIMEOUT"))
    except labctl.LabctlError:
        raise UsageError("timeout") from None
    if os.environ.get("LABCTL_PROXY"):
        raise UsageError("proxy")
    return group_url, timeout if timeout is not None else labctl.DEFAULT_TIMEOUT


class Differences:
    def __init__(self):
        self.records = []
        self.truncated = False
        self.visited_nodes = 0
        self.peak_pending = 0

    def add(self, kind, path=(), left=None, right=None):
        if len(self.records) == 20:
            self.truncated = True
            return
        self.records.append((kind, list(path), left, right))

    def render(self):
        for kind, path, left, right in self.records:
            record = {"kind": kind, "path": path, "left": left, "right": right}
            if kind in ("value", "type"):
                record.update(left=_TYPE_NAMES[type(left)], right=_TYPE_NAMES[type(right)])
            if kind == "value" and type(left) is type(right) is str:
                record["redacted_equal"] = labctl.redact(left) == labctl.redact(right)
            yield record


def _path_segments(path):
    segments = []
    while path is not None:
        path, segment = path
        segments.append(segment)
    return reversed(segments)


def _dict_children(left, right, path):
    left_keys, right_keys = sorted(left), sorted(right)
    i = j = 0
    while i < len(left_keys) or j < len(right_keys):
        left_key = left_keys[i] if i < len(left_keys) else None
        right_key = right_keys[j] if j < len(right_keys) else None
        if left_key is not None and left_key == right_key:
            key, position, kind = left_key, i, None
            i += 1
            j += 1
        elif right_key is None or (left_key is not None and left_key < right_key):
            key, position, kind = left_key, i, "missing_key"
            i += 1
        else:
            key, position, kind = right_key, j, "extra_key"
            j += 1
        segment = key if key in _PATH_KEYS else "#%d" % position
        if kind:
            yield kind, (path, segment), None, None
        else:
            yield None, (path, segment), left[key], right[key]


def _array_children(left, right, path):
    for index in range(min(len(left), len(right))):
        yield None, (path, index), left[index], right[index]


def _compare(left, right, differences, path=None):
    # A frame yields one child at a time. The stack grows with nesting depth.
    stack = [iter(((None, path, left, right),))]
    while stack and not differences.truncated:
        differences.peak_pending = max(differences.peak_pending, len(stack))
        node = next(stack[-1], None)
        if node is None:
            stack.pop()
            continue
        kind, path, left, right = node
        differences.visited_nodes += 1
        if kind:
            differences.add(kind, _path_segments(path))
        elif type(left) is not type(right):
            differences.add("type", _path_segments(path), left, right)
        elif type(left) is dict:
            stack.append(_dict_children(left, right, path))
        elif type(left) is list:
            if len(left) != len(right):
                differences.add("length", _path_segments(path), len(left), len(right))
            if not differences.truncated:
                stack.append(_array_children(left, right, path))
        elif left != right:
            differences.add("value", _path_segments(path), left, right)


def _name(entry):
    if isinstance(entry, dict) and isinstance(entry.get("name"), str):
        return entry["name"]
    return None


def _group_subset(root, group, differences):
    if not group:
        differences.add("empty")
        return

    # Emit each kind in v7 order, with indices ascending within the kind.
    for index, tool in enumerate(group):
        if _name(tool) is None:
            differences.add("unnamed_entry", [index])
            if differences.truncated:
                return

    seen = set()
    for index, tool in enumerate(group):
        name = _name(tool)
        if name is None:
            continue
        if name in seen:
            differences.add("duplicate_name", [index])
            if differences.truncated:
                return
        else:
            seen.add(name)

    by_name = {}
    root_duplicates = set()
    for tool in root:
        name = _name(tool)
        if name is not None:
            if name in by_name:
                root_duplicates.add(name)
            else:
                by_name[name] = tool

    for index, tool in enumerate(group):
        name = _name(tool)
        if name is not None and name not in by_name:
            differences.add("missing_in_root", [index])
            if differences.truncated:
                return

    for index, tool in enumerate(group):
        name = _name(tool)
        if name is not None and name in root_duplicates:
            differences.add("root_duplicate_name", [index])
            if differences.truncated:
                return

    for index, tool in enumerate(group):
        name = _name(tool)
        if name is not None and name in by_name and name not in root_duplicates:
            _compare(by_name[name], tool, differences, (None, index))
            if differences.truncated:
                return


def _run_cli(url, token, timeout, started, command):
    original_emit = labctl.emit
    original_run = labctl.run_command
    original_load = labctl.load_token
    emissions = []
    failure = None

    def emit(obj, exit_code=0):
        emissions.append((obj, exit_code))
        return original_emit(obj, exit_code)

    def run_command(*args, **kwargs):
        nonlocal failure
        try:
            return original_run(*args, **kwargs)
        except BaseException as exc:
            failure = exc
            raise

    with io.TextIOWrapper(io.BytesIO(), encoding="ascii", newline="\n") as stdout:
        try:
            labctl.emit = emit
            labctl.run_command = run_command
            labctl.load_token = lambda _path: token
            with redirect_stdout(stdout):
                try:
                    rc = labctl.main(["--url", url, "--timeout", repr(timeout)] + command,
                                     started=started)
                except SystemExit as exc:
                    rc = exc.code
        finally:
            labctl.emit = original_emit
            labctl.run_command = original_run
            labctl.load_token = original_load
        stdout.flush()
        return rc if isinstance(rc, int) else 1, emissions, stdout.buffer.getvalue(), failure


def _verify_envelope(emissions, stdout, tools):
    if len(emissions) != 1 or emissions[0][1] != 0:
        return False
    obj = emissions[0][0]
    if not isinstance(obj, dict) or (
        tools and (obj.keys() != {"tools"} or not isinstance(obj["tools"], list))
    ):
        return False
    if stdout.count(b"\n") != 1 or not stdout.endswith(b"\n"):
        return False
    try:
        rendered = json.loads(stdout)
        return (
            isinstance(rendered, dict)
            and rendered.keys() == labctl._redact_obj(obj).keys()
            and stdout == (labctl._json_dumps(obj) + "\n").encode("ascii")
        )
    except (ValueError, TypeError, RecursionError):
        return False


def _cli_check(url, token, timeout, started, command, expected, differences):
    rc, emissions, stdout, failure = _run_cli(url, token, timeout, started, command)
    if rc and isinstance(failure, (labctl.DeadlineExceeded, socket.timeout)):
        raise failure
    if command[0] == "schema" and not isinstance(expected, dict):
        differences.add("schema_unavailable")
        if not rc:
            differences.add("envelope")
        elif not isinstance(failure, labctl.LabctlError) or failure.kind != "tool":
            differences.add("cli_exit", left=0, right=rc)
    elif rc:
        differences.add("cli_exit", left=0, right=rc)
    elif not _verify_envelope(emissions, stdout, command[0] == "tools"):
        differences.add("envelope")
    else:
        _compare(expected, emissions[0][0], differences)


def _expected_schema(tools):
    for tool in tools:
        if _name(tool) == _TOOL:
            return tool.get("inputSchema", tool.get("input_schema"))
    return None


def _checks(endpoint, group_url, token, timeout, started, completed):
    def cli_check(name, url, command, expected):
        differences = Differences()
        _cli_check(url, token, timeout, started, command, expected, differences)
        completed.append((name, differences))

    with labctl.Client(endpoint, token, timeout, started=started) as client:
        root = client.list_tools()
        endpoints = client.call_tool(_TOOL, {})
    cli_check("tools", endpoint, ["tools"], {"tools": root})
    filtered = [entry for entry in root if isinstance(entry, dict)
                and str(entry.get("name", "")).startswith("labinfo__")]
    cli_check("tools_server", endpoint, ["tools", "--server", "labinfo"], {"tools": filtered})
    cli_check("schema", endpoint, ["schema", _TOOL], _expected_schema(root))
    cli_check("endpoints", endpoint, ["endpoints"], endpoints)
    with labctl.Client(group_url, token, timeout, started=started) as client:
        group = client.list_tools()
    differences = Differences()
    _group_subset(root, group, differences)
    completed.append(("group_subset", differences))
    cli_check("group_tools", group_url, ["tools"], {"tools": group})


def _error_kind(exc):
    if isinstance(exc, (labctl.DeadlineExceeded, socket.timeout)):
        return "timeout"
    if isinstance(exc, labctl.LabctlError):
        return exc.kind if exc.kind in _ERROR_KINDS else "internal"
    return "transport" if isinstance(exc, OSError) else "internal"


def _write_report(completed, status, token):
    if token:
        pattern = labctl._token_pattern(token)
        if labctl._redact_token(status, pattern) != status:
            return
    lines = []
    for name, differences in completed:
        record = {"check": name, "result": "pass", "truncated": differences.truncated}
        if differences.records:
            record.update(result="fail", differences=list(differences.render()))
        lines.append(json.dumps(record, sort_keys=True, ensure_ascii=True) + "\n")
    records = "".join(lines)
    if token and labctl._redact_token(records, pattern) != records:
        records = ""
    report = records + status
    try:
        output = getattr(sys.stdout, "buffer", None)
        if output is None:
            sys.stdout.write(report)
            sys.stdout.flush()
        else:
            output.write(report.encode("ascii"))
            output.flush()
    except Exception:
        # A buffered stream can retry the failed flush during interpreter shutdown.
        if __name__ == "__main__":
            try:
                with open(os.devnull, "wb") as sink:
                    os.dup2(sink.fileno(), 1)
            except OSError:
                pass


def main(argv=None, started=None):
    if started is None:
        started = time.monotonic()
    argv = list(sys.argv[1:] if argv is None else argv)
    args = _arguments(argv)
    if (args is None and not os.environ.get("LABCTL_TOKEN")
            and (os.environ.get("LABCTL_TOKEN_FILE")
                 or any(arg.startswith("--token-file") for arg in argv))):
        return 2
    try:
        token = labctl.load_token(args.token_file if args is not None else None)
    except (labctl.LabctlError, OSError, ValueError):
        return 2
    try:
        group_url, timeout = _settings(args, token)
    except UsageError as exc:
        _write_report([], "PARITY_USAGE reason=%s\n" % exc, token)
        return 2

    saved_token = labctl._token_to_redact
    labctl._token_to_redact = token
    completed = []
    try:
        with redirect_stderr(io.StringIO()):
            try:
                _checks(args.endpoint, group_url, token, timeout, started, completed)
            except Exception as exc:
                status = "PARITY_ERROR kind=%s completed=%d\n" % (_error_kind(exc), len(completed))
                rc = 1
            else:
                failed = sum(bool(differences.records) for _, differences in completed)
                status = "PARITY_FAIL checks=6 failed=%d\n" % failed if failed else "PARITY_OK checks=6\n"
                rc = int(bool(failed))
        _write_report(completed, status, token)
        return rc
    finally:
        labctl._token_to_redact = saved_token


if __name__ == "__main__":
    sys.exit(main(started=_cli_started))
