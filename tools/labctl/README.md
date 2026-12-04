# labctl

Stdlib Python 3.8+ MCP streamable-HTTP client for the MCPJungle 0.4.6
gateway. No third-party packages. Uses `LABCTL_URL` **as given** (path
and query included); it does not rewrite a group URL to `/mcp`.

```bash
export LABCTL_URL=http://127.0.0.1:8080/mcp
export LABCTL_TOKEN_FILE=secrets/mcp-client-token
# Default (enterprise) profile requires this token, or pass --token-file.
# Omit the token only in development mode (LAB_DEV_MODE=true).
python3 tools/labctl/labctl.py tools
python3 tools/labctl/labctl.py tools --server labinfo
python3 tools/labctl/labctl.py schema labinfo__endpoints_list
python3 tools/labctl/labctl.py call labmail__mail_state_get --json '{}'
python3 tools/labctl/labctl.py call labldap__ldap_get_account_state --arg id=alice
python3 tools/labctl/labctl.py endpoints
```

JSON on stdout. Transport, JSON-RPC, unknown-tool, and `isError` results
exit non-zero. `--json @file` reads a UTF-8 object; `--arg k=v` is JSON
if it parses, otherwise a string. Do not mix `--json` and `--arg`.

Token sources, in order: `LABCTL_TOKEN`, then `LABCTL_TOKEN_FILE` or
`--token-file` (`LABCTL_TOKEN` wins). There is no `--token` / `--bearer`
flag. Tokens are redacted as `***`. No implicit read of
`secrets/mcp-client-token`. Development mode may omit a token.

Ambient `http_proxy` / `https_proxy` / `ALL_PROXY` (any case) are
ignored. Opt in with `--proxy URL` or `LABCTL_PROXY` (flag wins): only
an https proxy or a loopback proxy is accepted.

`LABCTL_TIMEOUT` / `--timeout` (default 60s) is one deadline for the
network I/O, including DNS, connect, pagination, and best-effort cleanup.
Local JSON encoding after the last network operation is outside that deadline.
`LABCTL_MAX_PAGES` / `LABCTL_MAX_TOOLS` cap pagination (defaults 10000 /
100000). A repeated `nextCursor` is an error that names the cursor.

Handshake: `initialize` (protocol `2025-11-25`, `capabilities: {}`,
`clientInfo`) then `notifications/initialized` (HTTP 202 empty body is
success). `Mcp-Session-Id` is reused and DELETE'd at the end (a 405
keeps the command's exit code). Redirects are not followed.
For chunked responses, Python’s `http.client` consumes the two bytes after each data chunk without checking for CRLF.

```bash
make test-labctl
```

## Live parity harness

The harness compares the CLI with the in-process Client for the root tools
list, the labinfo-filtered list, the endpoints tool schema, and the endpoints
result. It also checks that the group's tools match their root entries and
that the CLI and Client agree on the group tools list.

```bash
python3 tools/labctl/labctl_parity.py --endpoint=http://127.0.0.1:8080/mcp
LABCTL_ENDPOINT=http://127.0.0.1:8080/mcp make test-labctl-live
```

Supply the running gateway's root URL explicitly with `--endpoint`. The caller
owns the stack and verifies its provenance (see slice C). The harness performs
no discovery or lifecycle actions. It sends the same bearer snapshot to both
routes, using `LABCTL_TOKEN`, then `--token-file`, then `LABCTL_TOKEN_FILE`.
Use `--group` to change the default `integration` group (1–64 ASCII letters,
digits, underscores, or hyphens). All sessions share the `--timeout` deadline
(`LABCTL_TIMEOUT` or 60 seconds by default). Unset `LABCTL_PROXY` for this harness.

The harness accepts lowercase `http` or `https` with an ASCII DNS name
(1–127 labels, each at most 63 letters, digits or hyphens, alphanumeric
at each end, at most 253 characters total), a four-octet decimal IPv4
address, or a bracketed IPv6 address. IPv4 octets, including IPv6 dotted
tails, use 0–255 without leading zeros. DNS names omit the trailing dot and
cannot end in a decimal or legacy hexadecimal address label. IPv6 zone IDs
and percent escapes in hosts are excluded. An optional port uses 1–5 decimal
digits and is in 1–65535. The path must end in `/mcp` and may have a
deployment prefix using RFC 3986 path characters except `;`. The optional
query also allows `;`, `/` and `?`. Each percent escape needs two hex
digits. The harness rejects whitespace, userinfo, fragments, and paths
that decode to a group route or gain slashes when decoded. These restrictions
apply to the harness. The group request preserves the prefix and query,
including a bare trailing `?`.

The report contains one JSON line per completed check and a final status
line. Differences show paths, kinds, and types or counts, without live
values. A bearer collision suppresses the entire report if it affects the
status line, or suppresses the check records if it affects only those records.
A token source that cannot be resolved produces no output.

| Status | Script exit |
| --- | --- |
| `PARITY_OK checks=6` | 0, all checks passed |
| `PARITY_FAIL checks=6 failed=N` | 1, at least one check failed |
| `PARITY_ERROR kind=K completed=N` | 1, an error stopped the run |
| `PARITY_USAGE reason=R` | 2, arguments or configuration failed validation |

Set `LABCTL_ENDPOINT` in the environment when using Make. Make reports
a failed recipe with its own exit status (normally 2). Run the script directly
when you need its exit code. The live target runs separately from the offline
`make test-labctl` and `make test` targets.

A non-admin MCP **client** token can invoke allow-listed tools through
`/mcp` and `/v0/groups/:name/mcp` (MCPJungle 0.4.6
`checkAuthForMcpProxyAccess` + `authorizeProxyServerAccess`), not REST
`/api/v0/tools/invoke`. Source-verified against 0.4.6; not live-verified.
