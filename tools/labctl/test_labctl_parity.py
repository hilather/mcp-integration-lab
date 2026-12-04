"""Offline acceptance tests for labctl_parity."""
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import unittest
from unittest.mock import patch

import labctl_parity as parity


PROTO = "2025-11-25"
SENTINEL = "sentinel-0123456789abcdeX"
OTHER_TOKEN = "rotated--0123456789abcdeX"
TOOL = "labinfo__endpoints_list"
SCRIPT = Path(parity.__file__).resolve()
REPO = SCRIPT.parents[2]
GROUP = "/v0/groups/integration/mcp"
CHECKS = ("tools", "tools_server", "schema", "endpoints", "group_subset", "group_tools")
STATUS = re.compile(
    r"PARITY_OK checks=6|PARITY_FAIL checks=6 failed=[1-6]|"
    r"PARITY_ERROR kind=(?:timeout|transport|rpc|tool|pagination|redirect|usage_error|internal)"
    r" completed=[0-5]|PARITY_USAGE reason=(?:args|endpoint|group|timeout|token|proxy)"
)
DROP = object()


def child_env(**explicit):
    env = {}
    if os.name == "nt":
        for key in ("SYSTEMROOT", "WINDIR"):
            if key in os.environ:
                env[key] = os.environ[key]
    env.update(explicit)
    return env


def percent(text):
    return "".join("%%%02X" % byte for byte in text.encode("utf-8"))


def default_tools():
    return [
        {"name": TOOL, "description": "Discover endpoints", "inputSchema": {"type": "object"}},
        {"name": "labinfo__connections_list", "inputSchema": {}},
        {"name": "other__inspect", "inputSchema": {}},
    ]


class RpcError:
    def __init__(self, error):
        self.error = error


class Gateway(ThreadingHTTPServer):
    def __init__(self, tools=None, endpoints=None, fault=None, initialize=None,
                 delete=None, prefix="", group="integration"):
        super().__init__(("127.0.0.1", 0), Handler)
        self.poll_interval = 0.01
        self.accepts = 0
        self.requests = []
        self.sessions = []
        self.prefix = prefix
        self.group = group
        self.tools = tools or (lambda session, grouped: default_tools()[:2 if grouped else 3])
        self.endpoints = endpoints or (lambda session: {"content": [{"type": "text", "text": "ready"}]})
        self.fault = fault or (lambda session, method: False)
        self.on_initialize = initialize or (lambda session: None)
        self.on_delete = delete or (lambda session: 204)

    def get_request(self):
        connection = super().get_request()
        self.accepts += 1
        return connection

    def url(self, suffix=None):
        return "http://127.0.0.1:%d%s" % (
            self.server_address[1], self.prefix + "/mcp" if suffix is None else suffix
        )


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def record(self, session, method, params):
        # BaseHTTPRequestHandler.path can normalize a leading double slash.
        target = self.raw_requestline.split()[1].decode("ascii")
        auth = self.headers.get("Authorization")
        self.server.requests.append((session, method, target, auth, params))
        return target.partition("?")[0]

    def reply(self, status, payload=None, session=None):
        data = b"" if payload is None else json.dumps(payload).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Length", str(len(data)))
            if payload is not None:
                self.send_header("Content-Type", "application/json")
            if session is not None:
                self.send_header("Mcp-Session-Id", str(session))
            self.end_headers()
            self.wfile.write(data)
        except OSError:
            # The deadline test may have closed the client connection.
            pass

    def drop(self):
        self.close_connection = True
        self.connection.shutdown(socket.SHUT_RDWR)

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        method, params = request["method"], request.get("params", {})
        if method == "initialize":
            session = len(self.server.sessions) + 1
        else:
            session = int(self.headers["Mcp-Session-Id"])
        route = self.record(session, method, params)
        grouped = route == self.server.prefix + "/v0/groups/" + self.server.group + "/mcp"
        if not grouped and route != self.server.prefix + "/mcp":
            self.reply(404)
            return
        if self.server.fault(session, method):
            self.drop()
            return
        session_header = None
        if method == "initialize":
            self.server.sessions.append((session, route))
            self.server.on_initialize(session)
            session_header = session
            result = {"protocolVersion": PROTO, "capabilities": {}}
        elif method == "notifications/initialized":
            self.reply(202)
            return
        elif method == "tools/list":
            tools = self.server.tools(session, grouped)
            if "cursor" not in params:
                result = {"tools": tools[:1], "nextCursor": "page-two"}
            elif params["cursor"] == "page-two":
                result = {"tools": tools[1:]}
            else:
                self.reply(400)
                return
        elif method == "tools/call" and params == {"name": TOOL, "arguments": {}}:
            result = self.server.endpoints(session)
        else:
            self.reply(400)
            return
        payload = {"jsonrpc": "2.0", "id": request["id"]}
        if isinstance(result, RpcError):
            payload["error"] = result.error
        else:
            payload["result"] = result
        self.reply(200, payload, session_header)

    def do_DELETE(self):
        session = int(self.headers["Mcp-Session-Id"])
        self.record(session, "DELETE", {})
        status = self.server.on_delete(session)
        if status is DROP:
            self.drop()
        else:
            self.reply(status)


@contextmanager
def gateway(**options):
    with Gateway(**options) as server:
        worker = threading.Thread(target=server.serve_forever, args=(server.poll_interval,), daemon=True)
        worker.start()
        try:
            yield server
        finally:
            server.shutdown()
            worker.join()


class Clock:
    def __init__(self):
        self.now = 100.0

    def monotonic(self):
        return self.now

    def initialize(self, session):
        self.now += 1.0


class ParityTests(unittest.TestCase):
    def assert_output(self, rc, output, errors, tokens):
        # T6 and T14 apply to each invocation.
        self.assertIn(rc, {0, 1, 2})
        self.assertEqual(errors, "")
        for token in filter(None, tokens):
            self.assertNotIn(token, output)
            self.assertNotIn(percent(token), output)
            escaped = "".join("\\u%04x" % ord(char) for char in token)
            self.assertNotIn(escaped, output)
            self.assertEqual(parity.labctl._redact_token(output, parity.labctl._token_pattern(token)),
                             output)
        if not output:
            return [], ""
        self.assertTrue(output.endswith("\n"))
        self.assertNotIn("\r", output)
        output.encode("ascii")
        *records, status = output[:-1].split("\n")
        self.assertRegex(status, r"^(?:" + STATUS.pattern + r")$")
        parsed = [json.loads(line) for line in records]
        self.assertEqual([record["check"] for record in parsed], list(CHECKS[:len(parsed)]))
        for record, line in zip(parsed, records):
            self.assertEqual(line, json.dumps(record, sort_keys=True, ensure_ascii=True))
            self.assertIs(type(record["truncated"]), bool)
            self.assertEqual(record["result"], "fail" if "differences" in record else "pass")
        if status.startswith("PARITY_USAGE"):
            self.assertEqual(parsed, [])
        if parsed:
            count = int(status.rsplit("completed=", 1)[1]) if status.startswith("PARITY_ERROR") else 6
            self.assertEqual(len(parsed), count)
        return parsed, status

    def invoke(self, argv, token=SENTINEL, env=None, known=(), started=None):
        stdout, stderr = io.StringIO(), io.StringIO()
        settings = dict(env or {})
        if token is not None:
            settings["LABCTL_TOKEN"] = token
        with patch.dict(os.environ, settings, clear=True):
            original_environ = os.environ
            before = dict(os.environ)
            with redirect_stdout(stdout), redirect_stderr(stderr):
                original = (parity.labctl.emit, parity.labctl.run_command,
                            parity.labctl.load_token, parity.labctl._token_to_redact)
                rc = parity.main(argv, started=started)
                self.assertIs(sys.stdout, stdout)
                self.assertIs(sys.stderr, stderr)
                self.assertEqual(original, (parity.labctl.emit, parity.labctl.run_command,
                                            parity.labctl.load_token, parity.labctl._token_to_redact))
            self.assertIs(os.environ, original_environ)
            self.assertEqual(os.environ, before)
        output = stdout.getvalue()
        records, status = self.assert_output(rc, output, stderr.getvalue(), (token,) + known)
        return rc, records, status, output

    def run_gateway(self, fake, *args, **kwargs):
        return self.invoke(["--endpoint=" + fake.url(), *args], **kwargs)

    def assert_pass(self, report):
        rc, records, status, _ = report
        self.assertEqual((rc, status), (0, "PARITY_OK checks=6"))
        self.assertEqual([record["result"] for record in records], ["pass"] * 6)

    def assert_failure(self, report, check_number, kinds):
        rc, records, status, _ = report
        self.assertEqual((rc, status), (1, "PARITY_FAIL checks=6 failed=1"))
        self.assertEqual([record["check"] for record in records if record["result"] == "fail"],
                         [CHECKS[check_number - 1]])
        differences = records[check_number - 1]["differences"]
        self.assertEqual([record["kind"] for record in differences], kinds)
        return differences

    def assert_auth(self, fake, token):
        self.assertTrue(fake.requests)
        expected = b"Bearer " + token.encode("iso-8859-1") if token else None
        for _, _, _, auth, _ in fake.requests:
            self.assertEqual(auth.encode("iso-8859-1") if auth is not None else None, expected)

    def assert_usage(self, fake, reason, argv, **kwargs):
        before = fake.accepts
        rc, records, status, output = self.invoke(argv, **kwargs)
        expected = "PARITY_USAGE reason=" + reason if reason else ""
        self.assertEqual((rc, records, status, output), (2, [], expected, expected + "\n" if expected else ""))
        self.assertEqual(fake.accepts, before)

    def test_t1_happy_path_and_pagination(self):
        with gateway() as fake:
            self.assert_pass(self.run_gateway(fake))
            self.assertEqual({request[2] for request in fake.requests}, {"/mcp", GROUP})
            self.assertEqual([route for _, route in fake.sessions], ["/mcp"] * 5 + [GROUP] * 2)
            for session in (1, 2, 3, 4, 6, 7):
                pages = [params for sid, method, _, _, params in fake.requests
                         if sid == session and method == "tools/list"]
                self.assertEqual(pages, [{}, {"cursor": "page-two"}])
            self.assert_auth(fake, SENTINEL)

    def test_t2_group_route_preserves_prefix_and_query(self):
        for prefix, query, group in (("", "?", "integration"), ("", "?q=lab", "integration"),
                                     ("/gw", "", "integration"), ("//gw%2e", "?q=a;b/?", "A_b-1")):
            with self.subTest(prefix=prefix, query=query, group=group):
                with gateway(prefix=prefix, group=group) as fake:
                    report = self.invoke(["--endpoint=" + fake.url() + query, "--group", group])
                    self.assert_pass(report)
                    self.assertEqual({request[2] for request in fake.requests},
                                     {prefix + "/mcp" + query, prefix + "/v0/groups/" + group + "/mcp" + query})
        with gateway() as fake:
            for route in (GROUP, "/%76%30/groups/integration/mcp", "/a%2Fv0%2Fgroups%2Fx/mcp"):
                self.assert_usage(fake, "endpoint", ["--endpoint=" + fake.url(route)])

    def test_t3_raw_first(self):
        def tools(session, grouped):
            result = default_tools()
            result[0]["description"] = percent(SENTINEL) if session == 2 else SENTINEL
            return result[:2] if grouped else result

        with gateway(tools=tools) as fake:
            differences = self.assert_failure(self.run_gateway(fake), 1, ["value"])
            self.assertEqual(differences, [{"path": ["tools", 0, "description"], "kind": "value",
                                            "left": "string", "right": "string", "redacted_equal": True}])

    def test_t4_keys_and_rendered_collisions(self):
        for changed in (False, True):
            def endpoints(session):
                return {"***": 1, percent(SENTINEL) if changed and session == 5 else SENTINEL: 2}

            with gateway(endpoints=endpoints) as fake:
                report = self.run_gateway(fake)
                if changed:
                    differences = self.assert_failure(report, 4, ["extra_key", "missing_key"])
                    self.assertEqual(differences, [
                        {"path": ["#0"], "kind": "extra_key", "left": None, "right": None},
                        {"path": ["#1"], "kind": "missing_key", "left": None, "right": None},
                    ])
                else:
                    self.assert_pass(report)
                self.assertNotIn("***_2", report[3])
        with gateway() as fake:
            status = "PARITY_OK checks=6"
            self.assertEqual(self.run_gateway(fake, token="tools"), (0, [], status, status + "\n"))

    def test_t5_cli_exit_paths(self):
        original = parity.labctl.main

        def returns_error(argv, started):
            return 1 if argv[4] == "endpoints" else original(argv, started=started)

        for case in ("isError", "rpc", "return", "late_render"):
            with self.subTest(case=case):
                clock = Clock()
                original_emit = parity.labctl.emit

                def emit(obj, exit_code=0):
                    if case == "late_render" and exit_code:
                        clock.now += 10
                    return original_emit(obj, exit_code)

                def endpoints(session):
                    if session != 5:
                        return {}
                    if case == "isError":
                        return {"isError": True}
                    return RpcError({"code": -32000, "message": "peer data", "type": "timeout"})

                with gateway(endpoints=endpoints) as fake, \
                        patch.object(parity.labctl, "main", returns_error if case == "return" else original), \
                        patch.object(parity.labctl, "time", clock), patch.object(parity.labctl, "emit", emit):
                    report = self.run_gateway(fake, "--timeout", "5", started=clock.monotonic())
                    if case == "late_render":
                        self.assertEqual((report[0], report[2]), (1, "PARITY_ERROR kind=timeout completed=4"))
                        self.assertEqual(len(fake.sessions), 5)
                        differences = report[1][3]["differences"]
                    else:
                        differences = self.assert_failure(report, 4, ["cli_exit"])
                    self.assertEqual(differences, [{"path": [], "kind": "cli_exit", "left": 0, "right": 1}])

    def test_t6b_output_gate(self):
        with gateway() as fake:
            endpoint = "--endpoint=" + fake.url()
            self.assert_usage(fake, None, ["--endpoint=bad"], token="PARITY_USAGE reason=endpoint")
            for token in ("PARITY_OK checks=6", "e"):
                self.assertEqual(self.run_gateway(fake, token=token), (0, [], "", ""))
            for args, reason in (([endpoint, "--unknown"], "args"),
                                 ([endpoint, "--token", "x"], "args"), ([], "endpoint")):
                self.assert_usage(fake, None, args, token="PARITY_USAGE reason=" + reason)
                self.assert_usage(fake, reason, args, token=SENTINEL)
        clock = Clock()
        with gateway(initialize=clock.initialize) as fake, patch.object(parity.labctl, "time", clock):
            self.assertEqual(self.run_gateway(fake, "--timeout", "3.5", started=clock.monotonic(),
                                              token="PARITY_ERROR kind=timeout completed=2"),
                             (1, [], "", ""))

        def tools(session, grouped):
            entries = default_tools()
            if session == 2:
                entries[0]["description"] = "changed"
            return entries[:2] if grouped else entries

        with gateway(tools=tools) as fake:
            status = "PARITY_FAIL checks=6 failed=1"
            self.assertEqual(self.run_gateway(fake, token='"kind": "value",'),
                             (1, [], status, status + "\n"))

    def test_t6c_live_values_never_print(self):
        credential = "cred-XYZ-123"
        urls = ("https://left.example/test", "https://right.example/test")
        for token in (SENTINEL, None):
            for credential_as_key in (False, True):
                def endpoints(session):
                    url = urls[session == 5]
                    if credential_as_key:
                        return {"structuredContent": {credential: url}}
                    return {"content": [{"type": "text", "text": credential + " " + url}]}

                with gateway(endpoints=endpoints) as fake:
                    report = self.run_gateway(fake, token=token)
                    differences = self.assert_failure(report, 4, ["value"])
                    self.assertEqual(differences[0]["path"][-1], "#0" if credential_as_key else "text")
                    for value in (credential,) + urls:
                        self.assertNotIn(value, report[3])

    def test_t7_endpoint_validation_without_dns_or_tcp(self):
        with gateway() as fake, patch.object(parity.labctl, "_getaddrinfo") as lookup:
            port = fake.server_address[1]
            hosts = ("ho st", "höst", "127.000.000.001", "[::ffff:127.000.0.1]", "[::1x]",
                     "[::1", "[::1]x", "[fe80::1%25eth0]", "x..y", ".x", "x.", "localhost.",
                     "a" * 64, "1.2.3", "999.1.1.1", "0x7f000001", "0x7f.0.0.1", "example.123")
            bad = ["http://%s:%s/mcp" % (host, port) for host in hosts]
            bad.extend(fake.url(path) for path in ("/mc p/mcp", "/café/mcp", "/mcp#fragment",
                                                    "/%ZZ/mcp", "/mcp?q=%4", "/tools", "/mcp;x",
                                                    "/a\x01/mcp"))
            bad.extend(("http://127.0.0.1:0/mcp", "http://h:/mcp", "http://h:+80/mcp",
                        "http://h:99999/mcp", "http://user@127.0.0.1:%s/mcp" % port,
                        "ftp" + fake.url()[4:], "HTTP" + fake.url()[4:], "http:///mcp"))
            for endpoint in bad:
                with self.subTest(endpoint=endpoint):
                    self.assert_usage(fake, "endpoint", ["--endpoint=" + endpoint])
            lookup.assert_not_called()
            self.assertEqual(fake.accepts, 0)

    def test_t8_endpoint_required_even_with_environment_url(self):
        with gateway() as fake:
            for argv in ([], ["--endpoint="]):
                self.assert_usage(fake, "endpoint", argv, env={"LABCTL_URL": fake.url()})

    def test_t9_one_deadline_controlled(self):
        clock = Clock()
        with gateway(initialize=clock.initialize) as fake, patch.object(parity.labctl, "time", clock):
            report = self.run_gateway(fake, "--timeout", "3.5", started=clock.monotonic())
            self.assertEqual((report[0], report[2]), (1, "PARITY_ERROR kind=timeout completed=2"))
            self.assertEqual([sid for sid, _ in fake.sessions], [1, 2, 3, 4])
            self.assertEqual(max(request[0] for request in fake.requests), 4)

    def test_t9b_one_deadline_real_time(self):
        with gateway(initialize=lambda session: time.sleep(1)) as fake:
            started = time.monotonic()
            rc, _, status, _ = self.run_gateway(fake, "--timeout", "3.5", started=started)
            self.assertLess(time.monotonic() - started, 5.0)
            self.assertEqual(rc, 1)
            self.assertRegex(status, r"^PARITY_ERROR kind=timeout completed=[1-3]$")

    def test_t10_group_subset(self):
        for kind in ("extra_key", "empty", "unnamed_entry", "duplicate_name",
                     "missing_in_root", "root_duplicate_name"):
            with self.subTest(kind=kind):
                def tools(session, grouped):
                    root = default_tools()
                    if not grouped:
                        return root + [root[0]] if kind == "root_duplicate_name" else root
                    if kind == "extra_key":
                        root[0]["inputSchema"]["title"] = "changed"
                    return {
                        "extra_key": root[:1], "empty": [], "unnamed_entry": [{}, {"name": []}],
                        "duplicate_name": [root[0], root[0]], "missing_in_root": [{"name": "absent"}],
                        "root_duplicate_name": root[:1],
                    }[kind]

                with gateway(tools=tools) as fake:
                    kinds = [kind, kind] if kind == "unnamed_entry" else [kind]
                    differences = self.assert_failure(self.run_gateway(fake), 5, kinds)
                    paths = {"extra_key": [[0, "inputSchema", "title"]], "empty": [[]],
                             "unnamed_entry": [[0], [1]], "duplicate_name": [[1]],
                             "missing_in_root": [[0]], "root_duplicate_name": [[0]]}
                    self.assertEqual([difference["path"] for difference in differences], paths[kind])
                    self.assertEqual(fake.sessions[-1], (7, GROUP))

        from copy import deepcopy

        for case, kinds, paths in (
            ("duplicate_orphan", ["duplicate_name", "missing_in_root", "missing_in_root"],
             [[1], [0], [1]]),
            ("duplicate_changed", ["duplicate_name", "extra_key"],
             [[1], [1, "inputSchema", "title"]]),
        ):
            with self.subTest(case=case):
                def tools(session, grouped):
                    root = default_tools()
                    if not grouped:
                        return root
                    if case == "duplicate_orphan":
                        return [{"name": "orphan"}, {"name": "orphan"}]
                    changed = deepcopy(root[0])
                    changed["inputSchema"]["title"] = "changed"
                    return [root[0], changed]

                with gateway(tools=tools) as fake:
                    differences = self.assert_failure(self.run_gateway(fake), 5, kinds)
                    self.assertEqual([difference["path"] for difference in differences], paths)
                    self.assertEqual(fake.sessions[-1], (7, GROUP))

    def test_t11_usage_reasons(self):
        with gateway() as fake, tempfile.TemporaryDirectory() as directory:
            argv = ["--endpoint=" + fake.url()]
            for timeout in ("nan", "0", "-1"):
                self.assert_usage(fake, "timeout", argv + ["--timeout=" + timeout])
            self.assert_usage(fake, "group", argv + ["--group", "a/b"])
            self.assert_usage(fake, "proxy", argv, env={"LABCTL_PROXY": "http://localhost:8888"})
            for flag in ("--token", "--bearer"):
                self.assert_usage(fake, "args", argv + [flag, "x"], token=None)
            self.assert_usage(fake, "token", argv, token="euro-€")
            missing = str(Path(directory) / "missing")
            self.assert_usage(fake, None, argv + ["--token-file", missing], token=None)
            self.assert_usage(fake, None, argv, token=None, env={"LABCTL_TOKEN_FILE": missing})
            self.assert_usage(fake, None, argv + ["--token-file"], token=None)
            invalid = Path(directory) / "invalid"
            invalid.write_bytes(b"\xff")
            self.assert_usage(fake, None, argv + ["--token-file", str(invalid)], token=None)

    def test_t11a_token_precedence_and_empty_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            token_file = Path(directory) / "token"
            token_file.write_text(SENTINEL, encoding="utf-8")
            missing = str(Path(directory) / "missing")
            with gateway() as fake, patch.object(parity.labctl, "open", create=True) as opened:
                self.assert_pass(self.run_gateway(fake, "--token-file", missing,
                                                  env={"LABCTL_TOKEN_FILE": missing}))
                opened.assert_not_called()
                self.assert_auth(fake, SENTINEL)
            with gateway() as fake:
                self.assert_pass(self.run_gateway(fake, "--token-file=", token=None, known=(SENTINEL,),
                                                  env={"LABCTL_TOKEN_FILE": str(token_file)}))
                self.assert_auth(fake, SENTINEL)

    def test_t11b_early_collisions_through_files(self):
        with tempfile.TemporaryDirectory() as directory, gateway() as fake:
            token_file = Path(directory) / "token"
            argv = ["--endpoint=" + fake.url()]
            token_file.write_text("PARITY_USAGE reason=args", encoding="utf-8")
            with patch.object(parity.labctl, "open", create=True) as opened:
                self.assert_usage(fake, None, argv + ["--unknown"], token=None,
                                  env={"LABCTL_TOKEN_FILE": str(token_file)})
                self.assert_usage(fake, None, argv + ["--token-file", str(token_file), "--unknown"],
                                  token=None)
                opened.assert_not_called()
            argv += ["--token-file", str(token_file), "--group", "a/b"]
            for token, reason in (("PARITY_USAGE reason=group", None), (SENTINEL, "group")):
                token_file.write_text(token, encoding="utf-8")
                self.assert_usage(fake, reason, argv, token=None, known=(token,))

    def test_t11c_latin1_token_in_ascii_locale(self):
        # -I and -E ignore PYTHONUTF8. Probe the same environment and flags as the harness.
        env = child_env(LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        executable = [sys.executable, "-S", "-B", "-c"]
        probe = subprocess.check_output(executable + [
            "import locale, sys; print(sys.flags.utf8_mode); print(locale.getpreferredencoding(False))"
        ], env=env, timeout=10).decode("ascii").splitlines()
        if sys.platform.startswith("linux"):
            import codecs
            self.assertEqual(probe[0], "0")
            self.assertEqual(codecs.lookup(probe[1]).name, "ascii")
        token = SENTINEL[:-1] + "é"
        with tempfile.TemporaryDirectory() as directory, gateway() as fake:
            token_file = Path(directory) / "token"
            token_file.write_text(token, encoding="utf-8")
            child = subprocess.run(executable + [
                "import os, runpy, sys\n"
                "from unittest.mock import patch\n"
                "sys.argv = sys.argv[1:]\n"
                "with patch.object(type(os.environ), '__setitem__', side_effect=AssertionError), "
                "patch.object(type(os.environ), '__delitem__', side_effect=AssertionError):\n"
                "    runpy.run_path(sys.argv[0], run_name='__main__')\n",
                str(SCRIPT), "--endpoint=" + fake.url(), "--token-file", str(token_file),
            ], env=env, capture_output=True, timeout=10)
            records, status = self.assert_output(child.returncode, child.stdout.decode("ascii"),
                                                 child.stderr.decode("ascii"), (token,))
            self.assert_pass((child.returncode, records, status, child.stdout))
            self.assert_auth(fake, token)

    def test_t11d_rejected_tokens_and_single_file_newline(self):
        with tempfile.TemporaryDirectory() as directory, gateway() as fake:
            token_file = Path(directory) / "token"
            argv = ["--endpoint=" + fake.url()]
            collision = "PARITY_USAGE reason=token"
            for token in (collision + "\n", "embedded\x01control", "embedded\x7fdelete"):
                self.assert_usage(fake, None, argv, token=token)
            for token in (collision + "\n\n", "embedded\x01control", "embedded\x7fdelete"):
                token_file.write_bytes(token.encode("ascii"))
                self.assert_usage(fake, None, argv + ["--token-file", str(token_file)],
                                  token=None, known=(token,))
            token_file.write_bytes((collision + "\n").encode("ascii"))
            self.assert_pass(self.run_gateway(fake, "--token-file", str(token_file), token=None,
                                              known=(collision,)))
            self.assert_auth(fake, collision)

    def test_t12_restoration_after_failure_and_success(self):
        with patch.object(parity.labctl, "_token_to_redact", OTHER_TOKEN):
            with gateway(fault=lambda sid, method: sid == 5 and method == "tools/call") as fake:
                self.assert_failure(self.run_gateway(fake), 4, ["cli_exit"])
                self.assertTrue(any(sid == 5 and method == "DELETE"
                                    for sid, method, _, _, _ in fake.requests))
            with gateway() as fake:
                self.assert_pass(self.run_gateway(fake))
            self.assertEqual(parity.labctl._token_to_redact, OTHER_TOKEN)

    def test_t13_isolated_subprocess(self):
        with gateway() as fake:
            for endpoint, code in ((fake.url(), 0), (fake.url("/m cp/mcp"), 2)):
                child = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT),
                                        "--endpoint=" + endpoint], env=child_env(LABCTL_TOKEN=SENTINEL),
                                       capture_output=True, timeout=10)
                records, status = self.assert_output(child.returncode, child.stdout.decode("ascii"),
                                                     child.stderr.decode("ascii"), (SENTINEL,))
                self.assertEqual(child.returncode, code)
                if code == 0:
                    self.assert_pass((code, records, status, child.stdout))
                else:
                    self.assertEqual(status, "PARITY_USAGE reason=endpoint")

    @unittest.skipIf(os.name == "nt" or not shutil.which("make"), "requires Make and /bin/bash")
    def test_t15_make_passes_endpoint_from_environment_verbatim(self):
        with tempfile.TemporaryDirectory() as directory:
            recorder = Path(directory) / "python3"
            record = Path(directory) / "argv"
            marker = Path(directory) / "P"
            recorder.write_text('#!/bin/sh\nprintf "%s\\0" "$@" > "$PARITY_TEST_ARGV"\n', encoding="ascii")
            recorder.chmod(0o755)
            endpoint = """http://example.test/a b"'$(touch P)$$/mcp"""
            make = [shutil.which("make"), "-f", str(REPO / "Makefile"), "test-labctl-live"]
            env = {"PATH": directory + os.pathsep + os.environ.get("PATH", ""),
                   "PARITY_TEST_ARGV": str(record), "LABCTL_ENDPOINT": endpoint}
            child = subprocess.run(make, cwd=directory, env=env, capture_output=True, timeout=10)
            self.assertEqual((child.returncode, child.stdout, child.stderr), (0, b"", b""))
            self.assertEqual(record.read_bytes(),
                             b"tools/labctl/labctl_parity.py\0--endpoint=" + endpoint.encode("ascii") + b"\0")
            self.assertFalse(marker.exists())
            record.unlink()
            for assignment, message in (
                ("ENDPOINT=x", b"ENDPOINT is not read; set LABCTL_ENDPOINT in the environment"),
                ("LABCTL_ENDPOINT=x", b"set LABCTL_ENDPOINT in the environment, not on the make command line"),
            ):
                child = subprocess.run(make + [assignment], cwd=directory, env=env,
                                       capture_output=True, timeout=10)
                self.assertNotEqual(child.returncode, 0)
                self.assertIn(message, child.stderr)
                self.assertFalse(record.exists())

    def test_t16_bearer_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            token_file = Path(directory) / "token"
            token_file.write_text(SENTINEL, encoding="utf-8")

            def delete(session):
                if session == 1:
                    token_file.write_text(OTHER_TOKEN, encoding="utf-8")
                return 204

            with gateway(delete=delete) as fake:
                self.assert_pass(self.run_gateway(fake, "--token-file", str(token_file), token=None,
                                                  known=(SENTINEL, OTHER_TOKEN)))
                self.assert_auth(fake, SENTINEL)
                self.assertEqual(token_file.read_text(encoding="utf-8"), OTHER_TOKEN)

    def test_t17_raw_delete_failures_silent(self):
        for failure in (405, DROP):
            with gateway(delete=lambda sid: failure if sid in (1, 6) else 204) as fake:
                self.assert_pass(self.run_gateway(fake))
                self.assertEqual([sid for sid, method, _, _, _ in fake.requests if method == "DELETE"],
                                 list(range(1, 8)))

    def test_t18_bad_cli_envelopes(self):
        original = parity.labctl.main
        cases = (("twice", 1), ("no_emit", 1), ("extra_line", 1), ("extra_key", 1),
                 ("list", 3), ("missing_rendered_key", 4), ("renamed_rendered_key", 4),
                 ("nonzero_emit", 1))
        for case, check in cases:
            with self.subTest(case=case):
                calls = []

                def stub(argv, started):
                    calls.append(argv[4:])
                    if len(calls) != check:
                        return original(argv, started=started)
                    obj = {"tools": default_tools()}
                    if case == "no_emit":
                        return 0
                    if case == "twice":
                        parity.labctl.emit(obj)
                    elif case == "extra_line":
                        sys.stdout.write("extra\n")
                        sys.stdout.flush()
                    elif case == "extra_key":
                        obj["x"] = 0
                    elif case == "list":
                        obj = []
                    elif case in ("missing_rendered_key", "renamed_rendered_key"):
                        obj = {"content": [], "structuredContent": {}}
                        rendered = {"content": []}
                        if case == "renamed_rendered_key":
                            rendered["renamed"] = {}
                        fake_dump = lambda value: json.dumps(rendered)
                        with patch.object(parity.labctl, "_json_dumps", fake_dump):
                            return parity.labctl.emit(obj)
                    elif case == "nonzero_emit":
                        try:
                            parity.labctl.emit(obj, exit_code=1)
                        except SystemExit as exc:
                            self.assertEqual(exc.code, 1)
                        return 0
                    return parity.labctl.emit(obj)

                with gateway() as fake, patch.object(parity.labctl, "main", stub):
                    self.assert_failure(self.run_gateway(fake), check, ["envelope"])

    def test_t19_independent_cli_mismatches(self):
        for check, kind in ((2, "length"), (3, "extra_key"), (4, "value")):
            def tools(session, grouped):
                entries = default_tools()
                if session == 3 and check == 2:
                    del entries[1]
                if session == 4 and check == 3:
                    entries[0]["inputSchema"]["title"] = "extra"
                return entries[:2] if grouped else entries

            with gateway(tools=tools, endpoints=lambda sid: {"text": "changed" if check == 4 and sid == 5
                                                            else "original"}) as fake:
                self.assert_failure(self.run_gateway(fake), check, [kind])

    def test_t20_schema_first_match_and_unavailable(self):
        cases = (
            ({"input_schema": {"type": "object"}}, ["first"], []),
            ({"inputSchema": {}, "input_schema": {"type": "object"}}, [], []),
            ({"inputSchema": None, "input_schema": {"type": "object"}}, [], ["schema_unavailable"]),
            ({}, [], ["schema_unavailable"]),
            ({}, ["drop"], ["schema_unavailable", "cli_exit"]),
            ({}, ["cli_schema"], ["schema_unavailable", "envelope"]),
            ({}, ["no_entry"], ["schema_unavailable"]),
        )
        for schema, flags, kinds in cases:
            with self.subTest(schema=schema, flags=flags):
                def tools(session, grouped):
                    entries = default_tools()
                    entries[0] = dict(name=TOOL, **schema)
                    if "first" in flags:
                        entries.insert(1, {"name": TOOL, "inputSchema": {"title": "second"}})
                    if "cli_schema" in flags and session == 4:
                        entries[0]["inputSchema"] = {}
                    if "no_entry" in flags:
                        del entries[0]
                    return entries[-2:-1] if grouped else entries

                def fault(session, method):
                    return "drop" in flags and session == 4 and method == "tools/list"

                with gateway(tools=tools, fault=fault) as fake:
                    report = self.run_gateway(fake)
                    if kinds:
                        differences = self.assert_failure(report, 3, kinds)
                        if "drop" in flags:
                            self.assertEqual(differences[1]["right"], 1)
                    else:
                        self.assert_pass(report)
                    self.assertIn((4, "/mcp"), fake.sessions)
                    self.assertTrue(any(sid == 5 and method == "tools/call"
                                        for sid, method, _, _, _ in fake.requests))

    def test_t21_numbers_are_strictly_typed(self):
        with gateway(endpoints=lambda sid: {"structuredContent": 1.0 if sid == 5 else 1}) as fake:
            differences = self.assert_failure(self.run_gateway(fake), 4, ["type"])
            self.assertEqual(differences, [{"kind": "type", "path": ["structuredContent"],
                                            "left": "integer", "right": "float"}])

    def test_t22_wide_object_stops_at_difference_21(self):
        left = {"k%06d" % index: "left" for index in range(100000)}
        right = dict.fromkeys(left, "right")
        original = parity._compare
        comparisons = []

        def track(left, right, differences, path=None):
            original(left, right, differences, path)
            if type(left) is dict and len(left) == 100000:
                comparisons.append((differences.visited_nodes, differences.peak_pending))

        with gateway(endpoints=lambda sid: right if sid == 5 else left) as fake, \
                patch.object(parity, "_compare", track):
            report = self.run_gateway(fake)
            differences = self.assert_failure(report, 4, ["value"] * 20)
            self.assertTrue(report[1][3]["truncated"])
            self.assertEqual([entry["path"] for entry in differences], [["#%d" % i] for i in range(20)])
            self.assertEqual(comparisons, [(22, 2)])

    def test_lazy_arrays_and_sorted_dict_positions(self):
        left = [0] * 5000
        for right, visits, truncated in (([1] * 5000, 22, True), ([1] + left[1:], 5001, False)):
            differences = parity.Differences()
            parity._compare(left, right, differences)
            self.assertEqual(differences.visited_nodes, visits)
            self.assertEqual(differences.peak_pending, 2)
            self.assertIs(differences.truncated, truncated)
            self.assertEqual(differences.records[0][1], [0])
        differences = parity.Differences()
        parity._compare({"d": 0, "b": {"text": "left"}, "a": 1},
                        {"e": 0, "b": {"text": "right"}, "c": 1}, differences)
        self.assertEqual([(kind, path) for kind, path, _, _ in differences.records],
                         [("missing_key", ["#0"]), ("value", ["#1", "text"]), ("extra_key", ["#1"]),
                          ("missing_key", ["#2"]), ("extra_key", ["#2"])])

    def test_group_subset_stops_on_twenty_first_difference(self):
        def group_entries():
            for _ in range(21):
                yield {}
            self.fail("K5 walked beyond its difference cap")

        differences = parity.Differences()
        parity._group_subset(default_tools(), group_entries(), differences)
        self.assertTrue(differences.truncated)
        self.assertEqual([record[1] for record in differences.records], [[i] for i in range(20)])

    def test_t22b_deep_comparison(self):
        def nest(leaf, depth):
            for _ in range(depth):
                leaf = [leaf]
            return leaf

        left = nest(0, 900)
        for leaf in (0, 1):
            differences = parity.Differences()
            parity._compare(left, nest(leaf, 900), differences)
            self.assertEqual(len(differences.records), leaf)
            if leaf:
                self.assertEqual(differences.records[0][:2], ("value", [0] * 900))
        with gateway(endpoints=lambda sid: {"structuredContent": nest(0, 100)}) as fake:
            self.assert_pass(self.run_gateway(fake))

    def test_t22c_renderer_failure_after_emit_recording(self):
        original = parity.labctl.emit

        def emit(obj, exit_code=0):
            if not exit_code and "content" in obj:
                raise RecursionError("renderer failed")
            return original(obj, exit_code)

        with gateway() as fake, patch.object(parity.labctl, "emit", emit):
            differences = self.assert_failure(self.run_gateway(fake), 4, ["cli_exit"])
            self.assertEqual(differences[0]["right"], 1)

    def test_output_failure_keeps_exit_code_and_stderr_empty(self):
        read_fd, write_fd = os.pipe()
        os.close(read_fd)
        try:
            child = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT)],
                                   env=child_env(), stdout=write_fd, stderr=subprocess.PIPE, timeout=10)
        finally:
            os.close(write_fd)
        self.assert_output(child.returncode, "", child.stderr.decode("ascii"), ())
        self.assertEqual(child.returncode, 2)


if __name__ == "__main__":
    unittest.main()
