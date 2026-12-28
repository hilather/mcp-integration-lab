# Changelog

High-level summaries of user-visible changes to the MCP Integration Lab.
Land changes with an entry under `[Unreleased]`; cutting a release promotes
that section to a dated version heading, so every release summarizes all
changes since the previous one (AGENTS.md rule 13).

## [Unreleased]

## [0.14.2] - 2026-12-28

### Changed

- Vendor pin: TacLab **v1.6.8** (was v1.6.7). Checkout is the release tag,
  not a SHA. Tag at `0864cff5cf75dc2edeb22b6829cb3b8b22de7976`. v1.6.8 is
  Dependabot dependency refreshes only (go-lab-tacacs-mcp #209–#215):
  `golang.org/x/crypto` 0.61.0 → 0.62.0, `actions/upload-pages-artifact`
  5.0.0 → 5.0.1, and operator UI and its test tooling
  (`@tanstack/react-query` 5.108.9, `eslint` 10.17.0, `@types/react`
  19.3.4, `vite` 8.4.5, `typescript-eslint` 8.76.0).
  No TACACS+, RADIUS, REST, MCP or configuration change is intended;
  RADIUS `conformance_status` stays `partial`. `git diff v1.6.7 v1.6.8`
  touches only `.github/workflows/pages.yml`, `CHANGELOG.md`, `go.mod`,
  `go.sum`, `web/package.json` and `web/package-lock.json`. LabMail
  (`go-lab-maildev`) stays **v1.0.0-rc.6** as in v0.14.1; LabDNS, LabLDAP,
  LabMITM, LabNTP and LabSSO pins are unchanged. go-lab-netconf,
  go-lab-snmp and go-lab-syslog stay unpinned. The only lab edits are the
  version strings and this CHANGELOG entry.

## [0.14.1] - 2026-12-21

### Changed

- Vendor pin: TacLab **v1.6.7** (was v1.6.6). Checkout is the release tag,
  not a SHA. Tag at `ecbc15e8efae876d44aa560e56521eb4a359689a`. v1.6.7 is
  Dependabot dependency refreshes only (go-lab-tacacs-mcp #200–#207):
  MCP Go SDK 1.9.0 → 1.9.1, `golang.org/x/text` 0.44.0 → 0.45.0,
  `golang.org/x/crypto` 0.60.0 → 0.61.0 (indirect `golang.org/x/sys`
  0.50.0 → 0.51.0), and operator UI and its test tooling
  (`@tanstack/react-query` 5.108.7, `@testing-library/user-event`
  14.6.15, `vite` 8.4.3, `jsdom` 31.3.0, `typescript-eslint` 8.75.0).
  No TACACS+, RADIUS, REST, MCP or configuration change is intended;
  RADIUS `conformance_status` stays `partial`. `git diff v1.6.6 v1.6.7`
  touches only `CHANGELOG.md`, `go.mod`, `go.sum`, `web/package.json`
  and `web/package-lock.json`. LabMail (`go-lab-maildev`) stays
  **v1.0.0-rc.6** as in v0.14.0; LabDNS, LabLDAP, LabMITM, LabNTP and
  LabSSO pins are unchanged. go-lab-netconf, go-lab-snmp and
  go-lab-syslog stay unpinned. The only lab edits are the version
  strings and this CHANGELOG entry.

## [0.14.0] - 2026-12-14

### Added

- labctl slice A (#48): a stdlib-only MCPJungle streamable-HTTP client
  under `tools/labctl` (`labctl.py`, `test_labctl.py`). The `labctl-unit`
  CI matrix runs that test on ubuntu-24.04, macos-latest and
  windows-latest with Python 3.8. `make test-labctl` runs the same stub
  tests. `docs/guides/quickstart.md` and `tools/labctl/README.md`
  document the client. Slice B (#50) adds the endpoint-only live parity
  harness (next bullet).
- The labctl live parity harness and `make test-labctl-live` compare CLI and Python client results on a caller-provided gateway and its group route.

### Changed

- Vendor pins move to the 2026-12-14 tags. Each checkout is the
  release tag, not a SHA; tag commits checked with `git ls-remote`:
  LabDNS **v1.5.3** (was v1.5.1; `bc7a839374d715e649c16da9c3d7ea44332e476d`),
  LabLDAP **v0.7.3** (was v0.7.2; `739ff2b19b2a07b96beface85aff2871933575e2`),
  TacLab **v1.6.6** (was v1.6.4, superseding the v1.6.4 bullet below;
  `937cd01d7a8f054a85f5f629256a42e5db844b73`),
  LabMITM **v1.7.5** (was v1.7.4; `16b51ef3bb955b07a5163dd2db57e69d24cb9cba`),
  LabNTP **v1.0.0-rc.6** (was v1.0.0-rc.5;
  `98006753fca5abc3a901e6981f67a98743ad6eeb`),
  and LabSSO **v1.0.0-rc.7** (was v1.0.0-rc.6;
  `9d37b7db95ea8be6170abe41bab01d8700fb0a93`).
  LabMail stays **v1.0.0-rc.6**. LabLDAP v0.7.3, LabMITM v1.7.5, LabNTP
  v1.0.0-rc.6 and LabSSO v1.0.0-rc.7 are toolchain-only patches (Go
  1.26.10 → 1.26.11). LabLDAP: no behavior change and no
  directory-revision change. LabMITM, LabNTP and LabSSO: no behavior,
  API, MCP or configuration change (LabMITM also no UI change). LabDNS
  v1.5.3 spans v1.5.1 → v1.5.2 → v1.5.3 (this lab skipped v1.5.2).
  v1.5.2 is Go 1.26.11, `actions/setup-go` 7.1.0, operator-console
  `react-router` 7.18.2 → 7.18.7 (fixes GHSA-2rq8-3rm6-2w8f,
  GHSA-qhgm-jj2j-75wj and GHSA-x8j4-g9rr-8j87, high, and three moderate;
  see the v1.5.2 notes), and a CI pipefail fix for `make | tee` steps.
  v1.5.2: no DNS, chaos, API or configuration change. v1.5.3 is
  `actions/setup-node` 7.2.0, `miekg/dns` 1.1.74, go-sdk 1.8.0 → 1.9.0 →
  1.9.1 with the SSE keep-alive disabled to keep 1.8 behavior, and Go
  1.26.12. v1.5.3: DNS, chaos and REST behavior unchanged from v1.5.2;
  no MCP-tool or configuration change. TacLab v1.6.6 spans v1.6.4 →
  v1.6.5 → v1.6.6 (this lab skipped v1.6.5). v1.6.5 is the operator-UI
  fix so API token creation omits `Idempotency-Key` (#170, fixes #169),
  Go 1.26.11, `golang.org/x/crypto` 0.59.0, and UI, test-tooling and CI
  action refreshes including `react-router-dom` 7.18.7. v1.6.5 notes:
  no TACACS+, RADIUS, REST, MCP or configuration change; the token
  create fix is the only intended behavior change. v1.6.6 is MCP Go SDK
  1.9.0, with TacLab keeping literal `Mcp-Name` comparison (HTTP 400 /
  -32020 for base64 aliases), `golang.org/x/crypto` 0.60.0,
  `actions/setup-node` 7.2.0, Go 1.26.12 and UI refreshes. No TACACS+,
  RADIUS, REST or configuration change is intended; RADIUS
  `conformance_status` stays `partial`. The lab itself builds with
  go1.26.12 (#51) regardless of the vendored tags' toolchains. `make up`
  and smoke exercise these pins in CI. The lab edits are the version
  strings only. go-lab-controlkit, go-jenkins-mcp and mount-wrapper are
  not pinned here; netconf, snmp and syslog stay unpinned.
- Go toolchain 1.26.11 → 1.26.12 (`go.mod` `toolchain go1.26.12`, CI
  `setup-go` `go-version: "1.26.12"` in the test and smoke-dev jobs, and
  labgraph and labinfo build images `golang:1.26.12-alpine`);
  go1.26.12 fixes the Go standard library advisories GO-2026-7052,
  GO-2026-7051, GO-2026-7049 and GO-2026-7037 (net/http) and GO-2026-7039
  (mime/multipart).
- `github.com/mark3labs/mcp-go` v0.58.0 → v1.6.0 for GO-2026-6911 (SSRF
  and credential leak through cross-origin redirects in the SDK's
  default HTTP clients). v1.6.0 is the first tag that contains the fix
  `2f5b9637` (mcp-go #1192). labgraph and labinfo, the first-party MCP
  servers, and mcplab import only mcp-go's `mcp` and `server` packages
  (which pull in `tracing`) and never link the fixed `client/transport`
  code, so govulncheck symbol scans were already clean; this upgrades
  the pinned dependency. The MCPJungle gateway and registrar images are
  third-party builds with their own mcp-go v0.48.0 and do not change.
  Only mcp-go moves in `go.mod` and in `go list -m all`; `go.sum` also
  records the `golang.org/x/tools` v0.52.0 checksums (that version was
  already in the graph). The `go` and `toolchain` lines stay the same.
  On labgraph and labinfo `/mcp`, the tested exchanges for protocol
  versions up to 2025-11-25 (the version MCPJungle uses) are unchanged.
  A request whose `MCP-Protocol-Version` header is `2026-07-28` now
  selects the stateless 2026-07-28 protocol: `server/discover`,
  per-request `_meta` and `Mcp-Method`/`Mcp-Name` headers. `initialize`
  is removed in that version (404) and GET/DELETE answer 405, so a
  client that pins the header but still uses `initialize` and sessions
  gets HTTP 400. With `allowLegacyClients: false`, labgraph's
  `server/discover` now advertises only `2026-07-28`, the one version
  its pin admits (`labgraph.MCPStreamableServer`). The SDK caps MCP
  request bodies at 4 MiB (HTTP 413 above that). govulncheck still lists
  GO-2026-6911 at module level because vuln.go.dev records no fixed
  version yet (database last modified 2026-11-11).
- mcp-go v1.6.0 has a known upstream limitation on the 2026-07-28 path,
  reported privately to the maintainers.
- Strict-profile limitation (existing pin behaviour, not a bug): with
  `allowLegacyClients: false`, labgraph's `MCPVersion` middleware
  answers any `MCP-Protocol-Version` other than `2026-07-28` with a
  plain-text HTTP 400 before the SDK sees the request. An mcp-go v1.x
  client that proposes a version above 2026-07-28 therefore never
  receives the SDK's structured -32022 unsupported-version error and
  cannot negotiate down to 2026-07-28. The default profile
  (`allowLegacyClients: true`) is unaffected. Revisit when any lab
  client proposes a version above 2026-07-28; that gets its own scoped
  change.
- `golang.org/x/crypto` v0.55.0 → v0.59.0 for GO-2026-5932, GO-2026-6354
  and GO-2026-6355. v0.56.0 fixes the two ssh channel deadlocks (6354,
  6355). v0.59.0 is the first tagged release after the openpgp carve-out
  that closes 5932 (advisory fixed version
  `v0.58.1-0.20261009181718-2f1f834330b2`). The lab reaches x/crypto
  only through `argon2` in `internal/taclabcfg`; ssh and openpgp are
  not called. `go mod tidy` also moves the `go` directive `1.26` →
  `1.26.0` (required by x/crypto v0.59.0; the `toolchain` stays
  go1.26.11) and the indirect modules `golang.org/x/sys` v0.47.0 →
  v0.50.0 and `golang.org/x/text` v0.41.0 → v0.44.0. In the full
  `go list -m all` graph, x/net v0.57.0 → v0.62.0, x/term v0.45.0 →
  v0.48.0, x/mod v0.38.0 → v0.42.0, x/sync v0.22.0 → v0.25.0 and
  x/tools v0.48.0 → v0.52.0 also move; that change wrote none of
  those five into `go.mod`/`go.sum` (the mcp-go bump above adds the
  x/tools checksums). It left `github.com/mark3labs/mcp-go` at v0.58.0;
  the mcp-go entry above covers GO-2026-6911.
- `github.com/klauspost/compress` v1.19.2 → v1.20.2 for GO-2026-6865
  (zstd panic on two-block frames; the lab reaches it through the
  `.tar.zst` archive and fixture code in `internal/lab`). Only this module
  moves in `go.mod`/`go.sum`; nothing else changes.
- Go toolchain 1.26.10 → 1.26.11 (`go.mod` `toolchain go1.26.11`, CI
  `setup-go` `go-version: "1.26.11"` in the test and smoke-dev jobs, and
  labgraph and labinfo build images `golang:1.26.11-alpine`);
  go1.26.11 includes security fixes to cgo, the go command, the compiler,
  the linker and net/http.
- Vendor pin: TacLab **v1.6.4** (was v1.6.2). Checkout is the release tag,
  not a SHA. Tag at `a50a5b36f1a9d6977ca3bb65a85067bb485db411` (go-lab-tacacs-mcp
  #161). This lab never pinned the intermediate v1.6.3 tag
  (`e051b729d24c932b889f863f8f449b71504fecc6`, docs-only release #153).
  v1.6.4 takes in go-lab-tacacs-mcp #147–#152 (v1.6.3: Dependabot refreshes
  and the Node.js pin 22.14.0 → 22.23.4), #155 (closes #154: fix the
  generated-file drift hook self-test), and #156–#160 (frontend Dependabot:
  `eslint` 10.14.0, `@vitejs/plugin-react` 6.2.1, `react-router-dom` 7.18.5,
  `typescript-eslint` 8.72.1, `globals` 17.14.0). This is not a RADIUS
  completeness release; `system.build.get` RADIUS `conformance_status`
  stays `partial`. `git diff v1.6.2 v1.6.4` changes no product Go under
  `internal/`, `cmd/`, or `api/`, and leaves `tools/labgen`,
  `deployments/compose`, and `go.mod`/`go.sum` unchanged. The upstream
  Dockerfile Node pin and web lockfile/package bumps mean the next
  `make up` rebuilds the TacLab image and
  can change the built UI bundle; a pin bump still re-runs `labgen
  -force`. Overlays, bootstrap, smoke, allowlists, and the docs catalog
  counts need no change. The only lab edits for this pin are the version
  strings (and this CHANGELOG entry).

## [0.13.4] - 2026-10-26

### Changed

- Vendor pins move to the 2026-10-26 Batch A tags. Each checkout is the
  release tag, not a SHA; tag commits checked with `git ls-remote`:
  LabDNS **v1.5.1** (was v1.5.0; `7252d1e990a2d577ab884d5d1ab44be4c6aa8d09`),
  LabLDAP **v0.7.2** (was v0.7.1; `d4f52ea108fbc06ef8d6a6bdedbcc6b8d071fcba`),
  TacLab **v1.6.2** (was v1.6.1; `a923386fa6a95238dac083f9c744d6a56e7e5d6b`),
  LabMITM **v1.7.4** (was v1.7.3; `bd17f0e4421d949bcdeb424b0fe7848098e78821`),
  LabSSO **v1.0.0-rc.6** (was v1.0.0-rc.5; `379f3cbdf15ae156e00e7e012ea7acd1fb76ca52`),
  LabMail **v1.0.0-rc.6** (was v1.0.0-rc.4; `b86dadae19a5f9273663e6dc24861171a8e7dd31`),
  and LabNTP **v1.0.0-rc.5** (was v1.0.0-rc.3; `22df31de93be6d92ab7daf233e2eaa278ce3a1d4`).
  The DNS, LDAP, TacLab, MITM and SSO tags are the Go 1.26.10
  (GO-2026-6809) toolchain chore plus dependency bumps (LabDNS undici
  7.30.1 and vitest; LabLDAP control-placeholder digest pin; TacLab web
  Dependabot bumps). LabMail and LabNTP skip a candidate, so they also
  take in rc.5 and rc.4 respectively: auth and reset hardening,
  `mcp-stdio` actor re-resolution, and REST mutation JSON that now
  rejects unknown fields (LabMail MCP change tools also reject
  bare-number durations and sizes). `make up` and smoke exercise these
  pins in CI. The lab edits are the version strings only.
  go-lab-controlkit, go-jenkins-mcp and mount-wrapper are not pinned
  here; netconf, snmp and syslog stay unpinned.
- Go toolchain 1.26.9 → 1.26.10: `go.mod` `toolchain go1.26.10`, CI
  `setup-go` `go-version: "1.26.10"` (test and smoke-dev jobs), and the
  labgraph and labinfo build images `golang:1.26.9-alpine` →
  `golang:1.26.10-alpine`. 1.26.9 lacks the crypto/x509 fix for
  GO-2026-6809.

## [0.13.3] - 2026-10-19

### Changed

- Go toolchain pinned to go1.26.9: `go.mod` gains `toolchain go1.26.9`,
  CI `setup-go` pins `go-version: "1.26.9"` (so it no longer installs an
  older cached 1.26.x and auto-switches), and the labgraph and labinfo
  build images move from floating `golang:1.26-alpine` to
  `golang:1.26.9-alpine`. 1.26.0–1.26.8 lack the stdlib fixes for
  GO-2026-6603–6605, GO-2026-6607–6613 and GO-2026-6617.
- Vendor pin: TacLab **v1.6.1** (was v1.6.0). Checkout is the release tag,
  not a SHA. Tag at `408d1dda6c927916f6c044ec3b01b9381fd07e8d` (the
  release-notes squash, go-lab-tacacs-mcp #139). v1.6.1 takes in
  go-lab-tacacs-mcp #116–#131 and #133–#138 (#132 is not in the range): CI and release-workflow hardening
  (#124–#130), the Go toolchain move to 1.26.9 (#123), frontend
  security lockfile bumps (#116, #117), Dependabot refreshes
  (#118–#122, #131, #133–#138), and `golang.org/x/crypto` 0.57.0 →
  0.58.0 (#131, which also moves x/text, x/sys, and x/sync). This is
  not a RADIUS completeness release; `system.build.get` RADIUS
  `conformance_status` stays `partial`. `git diff v1.6.0 v1.6.1`
  changes no product Go under `internal/`, `cmd/`, or `api/`, no
  schema, config apiVersion, metrics, or MCP catalog, and no compose
  other than the smoke image's Go base. Dockerfile `GO_VERSION` and
  that smoke image move 1.26.8 → 1.26.9. The web changes are lockfile bumps plus direct `web/package.json` bumps (including
  `@tanstack/react-query` 5.104.0 → 5.104.2 and `zod` 4.6.5 → 4.6.6), so the
  built UI bundle can differ; the upstream Dockerfile rebuilds it with `npm ci`
  and `npm run build`. The lab image picks up the
  toolchain and x/crypto bump on the next `make up` / `make reload
  APP=labtacacs` (a pin bump still re-runs `labgen -force`).
  Overlays, bootstrap, smoke, allowlists, and the docs catalog counts
  need no change. The only lab edits for this pin are the version
  strings.
- Vendor pin: LabMITM **v1.7.3** (was v1.7.2). Checkout is the release
  tag, not a SHA. Tag at `bc9e38e47430278b701622706f05f4db799d6ded` (the
  release-notes squash, go-lab-mitmproxy #103). v1.7.3 takes in
  go-lab-mitmproxy #94–#98 and #100–#102. The Go toolchain moves to go1.26.9 and
  `golang.org/x/net` to v0.60.0 (#97; the go1.26.8 pin in #94 is
  superseded). With opt-in HTTP proxy auth (D76, default off), a 407
  to CONNECT now carries `Connection: close` and the proxy closes that
  TCP connection (#97, the Go 1.26.9 `net/http` behavior; #98 adds the
  EOF assertion; absolute-form 407 still retries on the same connection). Web lockfile only:
  `source-map-js`, `undici`, and `vitest` (#95, #96); the embedded SPA
  (`internal/web/dist`) is byte-identical. The image build context
  gains a `.dockerignore` that excludes `.git`, `.github`, `docs`, and
  every `testdata` directory (#100–#102). `COPY . .` still embeds
  `internal/web/dist`, and this lab's compose build adds no extra
  context files. `git diff v1.7.2 v1.7.3` changes no product Go (tests
  and proxy-auth transcripts only), no `api/`, compose, schema,
  metrics, or MCP catalog. Config stays `labmitm.dev/v1alpha1`. The
  `/v1` catalog stays 31 rows and `features.get` 11, and MCP stays
  2026-07-28. The lab overlay keeps `spec.proxy.httpAuth.enabled:
  false`, so the CONNECT-407 close does not apply here. The overlay
  test, profile, smoke, and the docs catalog counts need no change.
  The only profile and compose changes here are version comments.
- Vendor pin: LabLDAP **v0.7.1** (was v0.7.0). Checkout is the release tag,
  not a SHA. Tag at `1574d5d5339282ead896a93a0d01f849ef3cad1b` (the
  release-notes squash, go-lab-ldap-mcp #37). v0.7.1 takes in
  go-lab-ldap-mcp #36 (Go toolchain and builder images 1.26.8 → 1.26.9;
  1.26.0–1.26.8 lack the stdlib fixes for GO-2026-6603..6617) and #35
  (frontend `source-map-js` 1.2.1 → 1.2.2 in `frontend/pnpm-lock.yaml`
  only; production build output is unchanged). No behavior change and
  no new directory revision for a deployment already on v0.7.0. The
  v0.7.0 runtime-ACI revision bump does not repeat. `apiVersion` stays
  `labldap.dev/v1alpha1`. `git diff v0.7.0 v0.7.1` changes no product
  Go under `internal/` or `cmd/`, no `api/`, compose, schema, or MCP
  catalog. The Go files that do change are toolchain pins in `tools/`
  and one integration-test `GOTOOLCHAIN`. Dockerfiles and
  `deploy/docker/golang.digest` move to `golang:1.26.9`. `LabLDAPUp`
  and the labldap reload rebuild labldapd, bootstrap, and control from
  those files, so the image picks up 1.26.9 with no lab Dockerfile
  edit. The default profile stays ephemeral with `startupMode: merge`;
  no new bootstrap. Overlays, smoke, and the docs catalog counts need
  no change. The only lab edits for this pin are the version strings.
- Vendor pin: LabSSO **v1.0.0-rc.5** (was v1.0.0-rc.4). Checkout is the
  release tag, not a SHA. Tag at
  `a7bded7cd4981aac6ecaf6b924bfdeb2df120a9d` (the release-notes squash,
  go-lab-sso #11). rc.5 takes in go-lab-sso #9 (an intermediate toolchain pin to go1.26.8, plus `golang.org/x/crypto`
  v0.47.0 → v0.56.0 and `golang.org/x/sys` v0.41.0 → v0.47.0) and #10
  (go1.26.9, which supersedes #9's toolchain pin). `git diff v1.0.0-rc.4 v1.0.0-rc.5` changes no Go
  source, `api/`, compose, schema, metrics, or MCP catalog. The image
  build stage moves from floating `golang:1.26-alpine` to
  `golang:1.26.9-alpine`; the lab compose build picks that up from the
  pinned checkout. Reset still requires `expectedRevision` (unchanged
  since rc.4); smoke is unchanged here. The only profile and compose
  changes here are version comments. Other pins still at their 0.13.2
  tags are LabMail v1.0.0-rc.4, LabNTP v1.0.0-rc.3, and ratarmount-rs
  0.1.34.
- Vendor pin: LabDNS **v1.5.0** (was v1.4.1). Checkout is the release tag,
  not a SHA. Tag at `cd51866aa5f40b70e73a051126552fdf8163bad9` (the
  release-notes squash, go-lab-dns #70). v1.5.0 takes in go-lab-dns
  #55, #56, #58–#63, and #66–#69 (#57 is not in the range; #64 and #65
  are the inflight-slot fix folded into #67). Breaking, on purpose
  (ADR 0010 and ADR 0011): an omitted
  `spec.management.auth.profile` normalizes to `bearer`. With management
  bound and no usable token, `labdns serve` exits 1 before it listens
  (`validation_failed: bearer profile has no usable token; set
  spec.management.auth.secretRef to a token file, or set profile:
  dev-loopback-unauth`). `labdns validate` fails only when that
  `secretRef` is empty; it does not open the token file. Under
  `profile: bearer`, loopback (`127.0.0.0/8`, `::1`, and IPv4-mapped
  `127/8`) is no longer administrator. REST, MCP, the console, and any
  other non-probe caller, including in-container localhost, must send
  `Authorization: Bearer` (REST may use a live `labdns_session` cookie;
  MCP ignores cookies). Health `/v1/health/live` and `/v1/health/ready`
  stay unauthenticated. Canonical `sha256:` revisions change only for
  documents that omitted `profile` (v1.4.1 materialized
  `dev-loopback-unauth`; v1.5.0 materializes `bearer`). Documents that
  already set `profile` keep the same revision. `hash-v1` does not hash
  the profile. Opt out by setting `profile: dev-loopback-unauth` before
  restart. This lab does not opt out. The default profile already sets
  `profile: bearer` and `secretRef: /etc/labdns/token`
  (`profiles/default/labdns/bootstrap.yaml`). Compose mounts
  `secrets/labdns-token` at that path (0o644, UID 65532). `mcplab
  secrets` writes the file: the dev catalog value
  `lab-dev-labdns-token`, or a random 64-hex mint outside dev. Registrar
  MCP (`profiles/default/mcpjungle/servers/labdns.json`
  `bearer_token`), smoke `labdns__dns_*` through that registrar, and
  labgraph `HTTPFamily` (`/run/lab-secrets/labdns-token` from
  `stageLabgraphCreds`) already send the bearer. The compose
  healthcheck calls `labdns healthcheck` on `/v1/health/ready` and
  stays unauthenticated. No lab fixture stores a labdns `sha256:` or
  `expectedRevision`; smoke and labgraph read the live
  `runtimeRevision`. Because the profile sets `profile`, the canonical
  revision does not change. The dev-catalog token is 20 bytes. v1.5.0
  still loads a token shorter than 32 bytes; v1.6.0 will refuse it.
  Random mints are already 64 hex characters. Also in this tag: a UDP
  query that arrives while every `MaxInflight` slot is taken gets a
  rate-capped SERVFAIL (default 64/s, burst 16) instead of a silent
  drop, and the inflight slot is released before the UDP write. The Go
  toolchain is go1.26.9 and `golang.org/x/net` is v0.60.0 (Dockerfile
  `golang:1.26.6-alpine` → `golang:1.26.9-alpine`, picked up by the
  compose build of `third_party/go-lab-dns`). `web/dist` is
  byte-identical (`source-map-js` 1.2.2 is lockfile-only). OpenAPI
  changes only the `bearerAuth` description. The MCP manifest is
  unchanged. No lab caller change. The next `make up` vendors v1.5.0 and rebuilds the
  image (`make reload APP=labdns` alone does not re-vendor; run `mcplab
  vendor` first).

## [0.13.2] - 2026-10-08

### Changed

- Vendor pin: LabLDAP **v0.7.0** (was v0.6.0). Checkout is the release tag,
  not a SHA. Tag at `ee7f1b8d31afcd660f384bcf3b2144dac4e57190` (the
  release-notes squash, go-lab-ldap-mcp #34); v0.7.0 takes in
  go-lab-ldap-mcp #33. Native implements 389's `moddn` permission, and
  the runtime ACIs `runtime-people-write`, `runtime-groups-write` and
  `runtime-addsuffix-N-write` now grant it, so REST, MCP and the console
  can move entries within and between people and groups (and within each
  additional suffix) on both engines (CAND-39). Moves between managed
  suffixes are affectsMultipleDSAs(71), and REST/MCP refuse them up front
  with a `newDN` / `forbidden` field error. Case-only renames respell the
  DN on native (CAND-30; DNs differing only in internal spaces stay open
  as CAND-40). MCP tool names and schemas are unchanged; only the
  move/rename description text now says the new DN must stay under the
  same managed suffix as the entry, picked up on the next `make up` /
  `make reload APP=labldap` (both rebuild the control image).
  Lab impact: every scenario gets a new directory revision because the
  runtime ACI text changed. The default profile is ephemeral with
  `startupMode: merge`, so the bootstrap writes the new marker and ACIs on
  every `make up` / `make reload APP=labldap`; no action needed.
  `LabLDAPUp` and the labldap reload rebuild the labldapd, bootstrap and
  control images together from the pinned checkout, so upstream's
  mismatched-versions risk does not arise through mcplab. DSL ACLs can no
  longer allow moves on native (the DSL cannot express `moddn`); the
  default profile's only ACL (`staff-read`: read/search/compare) allows
  none, so it is unaffected. A profile whose raw ACIs relied on write +
  add for native moves must grant `moddn` on the destination. Security:
  the runtime credential (`labldap-runtime`) can now move entries under
  people and groups over raw LDAP, including a whole subtree. Smoke does
  not move entries.
- Vendor pin: LabMITM **v1.7.2** (was v1.7.0). Checkout is the release
  tag, not a SHA. Tag at `662538740c4b35360a48ebc029782202f0273d8b` (the
  release-notes squash, go-lab-mitmproxy #93). v1.7.2 was an off-cycle
  patch on top of v1.7.1 (tag `dd2b0e49f485a5d84d3ba2f9d7552adfdc0a8bec`,
  the release-notes squash, go-lab-mitmproxy #90; never pinned here),
  which took in go-lab-mitmproxy #87 and #89: operator UI polish of the
  inspector at `LABMITM_WEB_PORT` only (danger-fill contrast, Clear/Reset
  confirm wording, a Reset count snapshot with **Refresh count**, Filters
  popover focus, narrow and mid-width layout, `<time>` tooltips, a
  confirm focus fallback, `for`/`id` labels on the generation fields,
  and an inline icon so browsers stop requesting `/favicon.ico`). v1.7.2
  then fixed inspector focus restore (go-lab-mitmproxy #91): Status plan
  review captures the opener at click time, so Escape, **Discard plan**,
  **Apply reviewed changes** or a drawer backdrop click land on the main
  content (`#app-main`) instead of the page body; confirms and the plan
  drawer share one fallback (the opener while it is still usable,
  otherwise `#app-main`); and a confirm backdrop click no longer drops
  focus to the page body. It also raised the operator-console build
  floor to Node 22.22.2+ with CI on Node 22.23.3 (go-lab-mitmproxy #92;
  build toolchain and CI only). `git diff v1.7.0 v1.7.2` changes no Go
  code, `api/`, Dockerfile, compose, `go.mod`/`go.sum`, schema or
  metrics; the rest is the rebuilt embedded SPA bundle
  (`internal/web/dist`, which the labmitm image picks up through
  `go build`), web sources and tests, CI, the Makefile (Node help text
  and a CI-only browser-test target), `.gitignore` and docs. The `/v1`
  catalog stayed 31 rows and `features.get` 11, so the overlay test,
  profile, smoke and the docs catalog counts needed no change. The only
  profile and compose changes here are version comments; smoke is
  unchanged here. Other pins are unchanged from 0.13.1 (LabDNS v1.4.1,
  TacLab v1.6.0, LabMail v1.0.0-rc.4, LabNTP v1.0.0-rc.3, LabSSO
  v1.0.0-rc.4, ratarmount-rs 0.1.34).

## [0.13.1] - 2026-10-05

### Changed

- Vendor pin: LabDNS **v1.4.1** (was v1.4.0). Checkout is the release tag,
  not a SHA. Tag at `e709f509bca0d7db50c2477c6e2773700cb43364` (the
  squash of go-lab-dns #54). v1.4.1 is a notes-only patch. The
  go-lab-dns Release `tag-gate` on v1.4.0 failed because
  `docs/releases/v1.4.0.md` did not exist at the tag, so v1.4.1 carries
  those notes, its own `docs/releases/v1.4.1.md`, and the frozen v1.4.0
  CHANGELOG. The v1.4.1 tag-gate passed. `git diff v1.4.0..v1.4.1`
  touches only `CHANGELOG.md`, `MANIFEST.md`, `docs/README.md` and
  `docs/releases/` (v1.4.0.md and v1.4.1.md). Code, generated API
  surfaces and behaviour are identical to v1.4.0. Profiles and smoke
  are unchanged; the only compose change is a version comment. Other
  pins are unchanged from 0.13.0.

## [0.13.0] - 2026-10-04

### Fixed

- LabSSO PKCS#8 signing-key mint treats empty/whitespace leftovers as
  missing. A Docker bind-mount of a missing
  `secrets/labsso-oidc/signing.pem` previously left an empty file that
  `ensureLabssoSigningKey` skipped, so LabSSO crash-looped (SAML/OIDC
  cannot load the key).

### Changed

- Cloud-agent review skills from Origin `matt-brewer/agent-skills`
  refreshed to `@35253e8` under `.cursor/skills/` (#32).
- Vendor pin: LabDNS **v1.4.0**. Checkout is the release tag, not a SHA.
  Tag at `36be79be08d3`.
- Vendor pin: LabLDAP **v0.6.0**. Checkout is the release tag, not a SHA.
  Tag at `175afc76` (the release-notes squash, go-lab-ldap-mcp #32).
  v0.6.0 also takes in go-lab-ldap-mcp #31: native parity with 389 for
  same-parent ModRDN gates and result codes, `*` in `targetattr` lists,
  `(&)`/`(|)` filters (now protocolError, or a `filter` field error on
  REST/MCP), and DSL `attributes.allow`/`deny` lists compiled to real
  389 lists with alias names canonicalised (CAND-36/37/38).
  Upgrade risks (native engine, parity with 389): an unknown attribute
  name in LabLDAP config now fails startup (a raw ACI `targetattr` stops
  `labldapd`; a DSL ACL `attributes.allow`/`deny` fails validation with
  `unknown_attribute`), and an ACI with no `targetattr` no longer grants
  (or denies) attribute access; add `(targetattr="*")` to keep the old
  meaning. User attribute writes also reject alias/option spellings of
  `uid`/`cn`/`sn`. From #31: DSL ACLs that list more than one attribute
  name (or an alias name) get a new compiled revision, so the next
  write-mode bootstrap rewrites their ACIs, and clients that used `(&)`
  as "match everything" must switch to `(objectClass=*)`. The default
  profile (`allow: ["*"]`, `deny: [userPassword]`, `allowRawACI: false`)
  compiles to the same ACI, and the lab sends no `(&)` filters, so it is
  unaffected.
- Vendor pin: TacLab **v1.6.0**. Checkout is the release tag, not a SHA.
  Tag at `23c3745e`; the catch-up tag v1.5.2 at `1a94f18` was pushed
  first.
- Vendor pin: LabMITM **v1.7.0**. Checkout is the release tag, not a SHA.
  Tag at `0b3330b7` (the release-notes squash, go-lab-mitmproxy #86);
  the catch-up tag v1.6.3 at `6c5729888bc1` was pushed first. The
  inspector at `LABMITM_WEB_PORT` gets the new operator UI
  (go-lab-mitmproxy #83/#85): full REST/MCP parity (flow resume/drop/replay, all eight live verbs
  with plan review), in-page confirms instead of browser dialogs, Flows
  status chips and filter popover, Diagnostics tiles and Audit split
  view. REST now rejects unknown request fields; labgraph sends only
  `operations`, `reason`, `expectedRevision` and `state`, so it is
  unaffected.
- Vendor pin: LabSSO **v1.0.0-rc.4**. Checkout is the release tag, not a SHA.
  Tag at `8e936528`. rc.4 validates SAML ACS URLs as HTTPS-only, so the
  default profile's `lab-app` `saml.acsURLs` move from `http://` to
  `https://localhost/acs` and `https://127.0.0.1/acs` (with the old
  URLs LabSSO refused the config and stayed unhealthy). rc.4 reset also
  requires `expectedRevision`; `mcplab smoke` now passes the runtime
  revision from `sso_state_get` to `sso_state_reset`.
- NFS pin: ratarmount-rs **v0.1.34**. Checkout is the release tag, not a SHA.
  Tag at `acec114989f4`.

## [0.12.1] - 2026-09-14

### Fixed

- labinfo serve refuses a missing or empty `--token-file` the same
  way. An empty token previously disabled bearer on the published
  service-directory port, so `connections_list` was reachable without
  auth (credential reveal when `LAB_DEV_MODE=true`). `writeTokenIfMissing`
  remints empty/whitespace files instead of only chmod, and `Register`
  fail-closes on an empty `mcp-client-token`.

### Changed

- Cloud-agent review skills from Origin `matt-brewer/agent-skills`
  refreshed to `@6cc9a40` under `.cursor/skills/` (review/skeptic packs
  and plan/code-review skepticism knowledge). `knowledge/dependencies`
  and `knowledge/documentation-and-tests` left alone.
- Vendor pin: LabMITM **v1.6.2**. Checkout is the release tag, not a SHA.
- Vendor pin: TacLab **v1.5.1**. Checkout is the release tag, not a SHA.
- NFS pin: ratarmount-rs **v0.1.32**. Checkout is the release tag, not a SHA.

## [0.12.0] - 2026-09-07

### Fixed

- labgraph fail-closes LabLDAP apply when `operations` is mixed with
  nested `spec`/`metadata` (or any key besides `operations` /
  `reason` / `expectedRevision`). The previous denylist only caught
  top-level `users`/`groups`/`suffix`, so a copied LabLDAP document
  skeleton still ran `disableUser` and reported success.
- labgraph serve refuses a missing or empty `--token-file`. An empty
  token previously disabled bearer/CSRF on the published management
  port (Docker bind-mount of a missing file creates an empty host
  path).

### Added

- **LabSSO** integrator pin (`go-lab-sso` **v1.0.0-rc.1**, catalog id
  `labsso`): HTTPS dest-443 IdP (OIDC + SAML, generic clothes),
  management 18443, token and Alice password 0o644, dedicated CA
  (`secrets/labsso-tls/`, dir 0o755), PKCS#8 signing key mint-if-missing
  (out of catalog). Issuer YAML must match the derived issuer; catalog
  issuer URLs omit `:443`. No `allowedOrigins` yet. No labgraph SSO
  fan-out. `make reload APP=labsso` does not re-register.


- Named **fixture packs** as `LabScenario` files (`broken-bind`,
  `expired-cert`, `split-horizon-dns`, `mitm-intercept-extra-port`)
  plus MCP resources `labgraph://fixtures/{id}` and tool `fixture.apply`
  (same `Service.Apply` as `scenario.apply`). Agents load a pack instead
  of inventing YAML. `broken-bind` talks to LabLDAP control only
  (`disableUser` / `nsAccountLock`). `expired-cert` is public expired
  leaf material (no private keys). Empty default stays a no-op; `make
  reset` / labgraph reset restore bootstraps. Jenkins stays out.
- Cloud-agent review skills from Origin `matt-brewer/agent-skills` @
  `7e37c3f` live under `.cursor/skills/` (four skills plus
  `.cursor/skills/knowledge/`). `AGENTS.md` has a Cloud section for this
  checkout only: do not clone `origin.cursor.com` from a GitHub cloud
  VM; Helm merges; Keystone drift-checks on Thursday. Exclusive product
  repos stay unvendored.
- **LabNTP** integrator pin (`go-lab-ntp` **v1.0.0-rc.3**, catalog id
  `labntp`): UDP data plane on host 10123 (FR / ADR 0014 default;
  privileged 123 is opt-in), management 18123, token 0o644,
  `allowLegacyClients`. SPA Origins are deny-all. Docker
  `userland-proxy` SNAT / NAT collision is documented only — there is
  no Go `userland-proxy` probe. No labgraph NTP fan-out in this change.
- Always-on **labgraph** scenario orchestrator (catalog id `labgraph`,
  host port 18091): loads `LabScenario` YAML from the profile and fans
  out to native appliance plan/apply/reset (DNS → MITM → mail → LDAP →
  TacLab). Empty default scenario is a no-op so smoke stays green.
  Partial failure is honest (stop, no rollback). LabLDAP file-level
  flatten and TacLab apply fail closed (control-plane disableUser
  landed with fixture packs). Jenkins stays out of the integrator.

### Changed

- LabGraph operator console is the Mira-approved split inspector
  (scenario list | five-node order; JSON stays in the request log).
  Reset asks first (Cancel, then `Reset all five`) and names the walk
  `labdns → labmitm → maildev → labldap → labtacacs`. Empty `spec: {}`
  still skips validate/plan/apply; Reset stays lab-wide. Mutate waits
  for CSRF in memory; sign-out no longer dumps a 204 body into the log.
- Native host-port policy is written down (AGENTS.md rule 15,
  architecture, configuration, Pages). Protocol data planes use IANA
  dests on the host; today's default-profile numbers (DNS 10053, LDAP
  3389/3636, SMTP 1025, NFS 20490) are residual, not a second policy.
  Docker/host feature preflights fail closed with the configuration
  change in the error when a lab feature actually depends on a daemon
  knob. LabNTP NAT collision is documented only (no Go
  `userland-proxy` probe; appliance ADR 0014). No live port remaps in
  this change.
- Default LabMITM overlay now writes every 1.1–1.4 knob the 1.5+
  KnownFields set accepts (`spec.proxy.httpAuth.enabled: false`,
  1.2 nested flags, orig-dest, hop/accept including D22-carve
  websocket/connect/absoluteForm on). The stale v1.1.1 “omit these
  keys or KnownFields fails” rule is gone.
- Vendor pin: LabMITM **v1.6.0** (tag; commit ffb220b; Status
  live-apply + notes). Overlay knobs already landed in #16.
  Checkout is the release tag, not a SHA.
- Vendor pin: LabNTP **v1.0.0-rc.3** (tag; commit 83d568a; ViewSpec
  omit-to-zero / MCP replaceFilters). Checkout is the release tag,
  not a SHA.
- Vendor pin: LabDNS **v1.3.1**. Checkout is the release tag, not a SHA.
- Vendor pin: LabMITM **v1.6.1**. Checkout is the release tag, not a SHA.
- Vendor pin: LabSSO **v1.0.0-rc.3**. Checkout is the release tag, not a SHA.
- NFS pin: ratarmount-rs **v0.1.31**. Checkout is the release tag, not a SHA.

### Fixed

- `EnsureNetwork` treats Docker Engine's `network NAME not found` the
  same as classic `No such network`, so a missing `mcplab-shared` is
  created on first `make up` instead of fail-closing (GH-hosted
  `smoke-dev` inspect text).
- Port preflight treats vendored TacLab `container_name: taclab` as a
  lab holder and attributes publishes from `HostConfig.PortBindings`
  (TCP and UDP). `docker ps` Ports / `--filter publish=` omit RADIUS
  UDP on GH-hosted Engine, so `Register` after `LabTacacsUp` no longer
  fail-closes on 1812/1813 (or 49/300/18049/2083).
- Dev-mode `mcplab secrets` now marks enter-dev reloads pending before
  writing the catalog or running setupsecrets/labgen. A crash after
  files land no longer leaves `reloads=done`; retry still reloads
  running consumers so LDAP `/data` and gateway tokens cannot stay on
  the previous catalog.
- Dev-mode LabMail and LabMITM catalog tokens must be at least 32 bytes
  (appliance `auth.MinTokenBytes`). The previous `lab-dev-labmail-token` /
  `lab-dev-labmitm-token` values made those containers exit on serve, so
  `make up --wait` reported them unhealthy. Catalog validate now
  fail-closes on a short token the same way it does for a short Alice
  password.

## [0.11.0] - 2026-08-29

### Fixed

- Host-port preflight occupancy-checks privileged ports after `EACCES`
  (`/proc/net` TCP LISTEN / UDP bound, TCP dial fallback) instead of
  treating TacLab `49`/`300` as always free.
- Lab docker networks no longer consume a /16 each from the daemon
  default pool. `mcplab-shared` is created as `LAB_DOCKER_SUBNET`
  (default `10.99.42.0/24`), and the main compose project joins that
  network instead of allocating a second `mcplab_default` /16. `make
  down` removes it when empty. A leftover /16 with endpoints needs
  `make down` then `make up`.

## [0.10.0] - 2026-08-29

### Changed

- Vendor pins: LabDNS **v1.3.0**, LabLDAP **v0.5.0**, TacLab **v1.5.0**,
  LabMail **v1.0.0-rc.4**, LabMITM **v1.5.0**. Operator-console chrome;
  TacLab also rehydrates cookie sessions via `GET /api/v1/session`;
  LabMail adds `mail_message_read`. Stay on LabMail rc (not 1.0.0 GA).
  MCPJungle **0.4.6** and ratarmount-rs **0.1.28** are unchanged. A pin
  bump re-gens the TacLab labgen bundle; overlay ports stay the same.
- Docs landing matches the approved mock: one topology, eight service
  cards in a four-column grid, client JSON in the hero
  (`http://<lab-host>:8080/mcp`) instead of the logo, primary CTA
  **Get a lab running**. Dropped the Ecosystem repeat and the ports
  table duplicate. Shared chrome names the product MCP Integration Lab.
  Accessibility: skip link, menu `aria-expanded` / `aria-controls`,
  `:focus-visible`, escaped `<lab-host>` placeholders, `--fg-subtle`
  meets WCAG AA. Code blocks copy to the clipboard.
- Remaining docs pages (quick start, configure, services,
  architecture) share that chrome: landing footer line, current-page
  underline, catalog cards use the landing name/meta row (versions
  where a pin exists), no leftover inline type.

## [0.9.0] - 2026-08-29

### Changed

- Pin MCPJungle gateway + registrar to **0.4.6** (`MCPJUNGLE_IMAGE_TAG`;
  compose default `:-0.4.6`). Copied profiles that omit the key still
  get that compose default. Set the key only to override. This lab’s
  default is 0.4.6, not upstream Compose `latest` / `latest-stdio`. Do
  not set `MCPJUNGLE_BIND_HOST` (unset = all interfaces).
- In `LAB_DEV_MODE=true`, first mint and pin-bump feed catalog secrets
  into TacLab `labgen -secrets-from` so Argon2id is labgen-minted.
  Leave-dev stays random `labgen -force` (unlinks leftover YAML).
  Catalog-only enter-dev still uses `ApplyDevSecrets` (no PKI wipe).

### Added

- labinfo gateway catalog lists the development-mode operator dashboard
  (`GET /`) with a service `note:` that enterprise returns 404.

## [0.8.0] - 2026-08-29

### Changed

- Vendor pin: LabDNS **v1.2.0** (over-length desired-state names).
  Management `resolve` / `explain` can answer those owners; the DNS
  wire is still RFC 1035. The demo zone does not add over-length
  records. `allowLegacyClients` stays true.
- NFS pin: ratarmount-rs **v0.1.28** (was 0.1.24). The lab export stays
  NFSv3 (`nolock`); NFSv4.1 stays off. Overlay commit still last-frame
  splices `.tar.zst`. Remount patches the SQLite sidecar instead of
  reindexing the whole TAR (F-2, v0.1.27).
- Vendor pin: LabMITM **v1.4.0** (was v1.1.1). Flags-off overlay: SOCKS,
  inspectFrames, orig-dest, `httpAuth`, and 1.4 rule items stay omitted
  (`httpAuth` is absent, not `enabled: false`). Native `/v1` catalog is
  31 (includes `features.get`); `GET /v1/features` and MCP
  `mitm_features_list` are the frozen 11-row hop/accept catalog.
  `make reload APP=labmitm` does not re-register.

### Added

- LabLDAP management Host allow-list now includes `LAB_PUBLIC_HOST` via
  the compose overlay (`LABLDAP_MANAGEMENT_ALLOWED_HOSTS`, mapping merge
  — not `environment: !override`). A DNS `LAB_PUBLIC_HOST` can load the
  control UI without `400 host is not allowed`. Changing `LAB_PUBLIC_HOST`
  needs `mcplab secrets` (leaf SAN) and `make reload APP=labldap`
  (container env). Default `localhost` smoke does not prove that
  extra-hostname path.

### Fixed

- Host-port preflight no longer treats `EACCES` / permission-denied as
  occupied. Privileged TacLab ports `49` and `300` cannot be bound by the
  GitHub-hosted `runner` user; dockerd can still publish them, so
  `smoke-dev` can `make up` on those runners.
- `mcplab secrets` no longer fail-closes with `unknown service "labmitm"`
  on enter-dev / token apply. `serviceExists` inspects the main compose
  `labmitm` service the same way as labdns/maildev/labinfo.

## [0.7.0] - 2026-08-23

### Changed

- Vendor pins: LabDNS **v1.1.1**, LabLDAP **v0.4.1**, TacLab **v1.4.0**,
  LabMITM **v1.1.1**. LabMail stays **v1.0.0-rc.3** (still latest). Dropped
  `patches/go-lab-dns-relax-mcp-pin.patch`; LabDNS MCPJungle compatibility
  is now `spec.management.mcp.allowLegacyClients: true` in the profile
  bootstrap, same pattern as LabMail/LabMITM. No appliance patches remain.

## [0.6.0] - 2026-08-23

### Added

- When `LAB_DEV_MODE=true`, `mcplab secrets` reconciles LabDNS, LabMail,
  labinfo, LabMITM, MCP client, LabLDAP tokens/passwords, and TacLab
  lab-user passwords plus AAA shared secrets from the profile's
  `dev-credentials.yaml`. The default profile ships the `lab-dev-*`
  catalog (inert unless that knob is on). Alice's bind password, mail
  Basic, RADIUS/TACACS shared secrets, and the well-known tokens are
  then the same on every clone of that profile. Leaving dev mode remints
  those files and reloads running containers; `mcplab secrets` is enough
  after a catalog or mode change. An interrupted enter-dev retries those
  reloads even if files already match.
- labinfo `connections_list` in dev mode now includes the LabLDAP CA PEM,
  TacLab lab-user passwords, and the TACACS+ shared secret (plus optional
  TacLab client certs). `mcplab creds` / `make creds` prints the same
  shareable sheet from files on disk; it fails closed outside
  `LAB_DEV_MODE` and never prints TLS private keys.
- LabLDAP leaf certs minted by `mcplab secrets` include `LAB_PUBLIC_HOST`
  as a DNS SAN, or as an IP SAN when that value is an IPv4/IPv6 literal.
  Extra SANs are mode-independent (first mint and re-sign use the same
  set) so remote LDAPS and control HTTPS verify without skipping hostname
  checks. Existing labs re-sign leaves with the current CA — the CA
  private key is not rotated or committed. `Secrets()` reloads LabLDAP
  when those leaves change, and retries that reload on the next
  `mcplab secrets` if it failed (SANs already matching is not enough).
- `make smoke` in `LAB_DEV_MODE` asserts Alice's LDAPS bind, RADIUS Accept
  for catalog `taclabAdmin`, and labinfo `connections_list` secrets equal
  the profile catalog / disk files (`devMode=true`). CI copies
  `profiles/default` to gitignored `profiles/ci-dev/` with
  `LAB_DEV_MODE=true` in that `profile.env` and runs that smoke; the
  default-profile job stays non-dev (random secrets, redaction). Never
  set `LAB_DEV_MODE=true` as process env on `default`.

### Changed

- AGENTS.md rule 6: never commit generated/runtime secrets (`secrets/`,
  `third_party/*/secrets/`); documented lab-only values in
  `dev-credentials.yaml` are allowed and inert unless `LAB_DEV_MODE=true`.

## [0.5.0] - 2026-08-23

### Added

- **LabMITM v1.1.0** compose-in: `labmitm:local` (`--management-listen=:8088`),
  0o644 `secrets/labmitm-token`, host ports **18888** (unauthenticated HTTP/1.1
  proxy) / **18088** (inspector / REST / MCP). HTTPS intercept is **:443 only**;
  CONNECT to LabLDAP/TacLab TLS is tunnel-not-decrypt. MCP server `labmitm` is
  in the integration tool group. `make smoke` drives a host-side ProxyURL GET
  and `mitm_flows_wait`; `make reload APP=labmitm` recreates the container
  (wipes flows). Preflight warns (never fails) when `LAB_PUBLIC_HOST` is not
  loopback and `originAllowlist` is empty.

## [0.4.0] - 2026-08-20

### Changed

- **LabDNS v1.1.0** (was an unpinned `main` checkout). MCP is wired into
  `serve` upstream; the local patch is only
  `patches/go-lab-dns-relax-mcp-pin.patch` so MCPJungle can still register.
  The operator console is on the management listener (`GET /` on port
  18080). Omitted `spec.ui` enables it; remote browsers need exact Origins
  in `spec.management.allowedOrigins`.
- **LabLDAP v0.3.0** (was v0.2.2). Native `labldapd` is now upstream's
  default engine; this lab still sets `engine: native` explicitly. Compose
  stacks `compose.yaml` + `compose.ephemeral.yaml` (the v0.2
  `compose.native*.yaml` aliases are not used).
- **LabMail v1.0.0-rc.3** (was rc.2). Default profile sets
  `spec.management.originAllowlist: ["*"]` so the inbox SPA's hashed JS
  loads from a non-loopback browser Origin. Bearer + Basic still required;
  CORS stays off. Tighten with `"private"` or an exact Origin.
- **ratarmount-rs v0.1.24** (was 0.1.22). The lab export stays NFSv3;
  NFSv4.1 (`--nfs-vers 4`) is in the package but not enabled here.

### Added

- `mcplab reload <app>` / `make reload APP=<app>` rebuilds and recreates
  one application (labdns, maildev, nfs, labinfo, mcpjungle, labldap,
  labtacacs) without a full `make up`. Gateway reload re-runs
  `register` because SQLite is tmpfs.
- `mcplab preflight` / `make preflight` now fail fast when critical endpoint
  and mode values (host, control-plane ports, dev/enterprise mode) are
  overridden outside `profiles/<name>/profile.env`, preventing stale
  `localhost`/port drift from being registered into labinfo.
- Preflight probes every host port the active profile publishes (mcplab,
  LabLDAP, and TacLab compose projects) and fails before bring-up when a
  port is held by a non-lab process. Ports already published by this lab's
  containers are allowed so idempotent `make up` still works.
- `profiles/README.md` documents that only `default` is shipped and other
  profile directories are gitignored for team-local customization.

### Changed

- `mcplab up` and `mcplab register` now run the same preflight check before
  starting containers or registering servers. Intentional env overrides can
  still proceed by setting `MCPLAB_ALLOW_PROFILE_OVERRIDES=true` (port checks
  always run).
- Preflight now includes `LABDNS_DNS_PORT`, so a stale `.env` override (for
  example a leftover `10053` while the active profile expects `53`) fails
  before bring-up and labinfo would advertise the wrong resolver port.
- Local Cursor MCP config moves to `.cursor/mcp.json.example`; `.cursor/mcp.json`
  is gitignored so host-specific gateway URLs are not committed.
- Only `profiles/default` is shipped; team-specific profiles live in gitignored
  `profiles/<name>/` directories locally.

## [0.3.0] - 2026-08-18

### Changed

- **Mail sink is LabMail** (`go-lab-maildev` **v1.0.0-rc.2**) instead of the
  Node `maildev/maildev` image. Compose service name and labinfo catalog id
  stay `maildev`. Desired state is `labmail/bootstrap.yaml`; leftover
  `maildev/maildev.yaml` and relay/outbound keys are rejected fail-closed.
  MCP is registered (`labmail` server, `allowLegacyClients: true`). Bind-
  mounted secrets are 0o644 so the unprivileged container can read them.

## [0.2.0] - 2026-08-17

### Changed

- **NFS export is writable.** ratarmount-rs serves an empty-root
  `.tar.zst` (`fixtures.tar.zst` contains only `./`) with a durable write
  overlay (`-w`) and live overlay commit (`--commit-overlay-interval`
  default 15m, plus `--commit-overlay-on-exit`). Writes are visible
  immediately; they land in the archive on that cadence and again when the
  container stops. Gzip is rejected; persist copies the compressed file
  (plan 2× headroom).

### Added

- Project site at [hilather.github.io/mcp-integration-lab](https://hilather.github.io/mcp-integration-lab/)
  (overview, quick start, configuration, services, architecture) with a
  first-class README, logo, and guides under `docs/guides/`.
- Configuration guide now includes every `profile.env` knob and working
  YAML/JSON from `profiles/default` for LabDNS, LabLDAP, maildev, labinfo,
  and MCPJungle.
- CONTRIBUTING.md for humans landing changes.

## [0.1.0] - 2026-08-17

### Changed

- **TacLab v1.3.0** (was the v1.1.0 checkout). Dropped
  `patches/go-lab-tacacs-mcp-relax-mcp-pin.patch`; MCPJungle compatibility
  now uses upstream `api.mcp.allow_legacy_clients` (set on the labgen YAML
  by `mcplab secrets`). `mcplab vendor` pins the release tag and re-runs
  labgen on pin bumps. New MCP surface from 1.2/1.3 (must-change flags,
  RADIUS Challenge/EAP/MS-CHAP test methods, CoA tools) is whatever the
  appliance registers; RadSec/DAS ports are published but stay default off.
- **LabLDAP v0.2.2** (was an earlier main snapshot). No local patch. Profile
  already enables mutation/password MCP tools, so the v0.2 account-workflow
  tools (`ldap_get_account_state`, expire/lock/enable) are live. Smoke now
  calls `ldap_get_account_state`.
- **LabLDAP native engine**: the directory is now `labldapd`
  (`directory.engine: native`) instead of 389 DS. LDAPS clients and
  bootstrap trust the lab CA (`ca.crt`); there is no instance-CA publish
  step. First `make up` after this change drops leftover 389 volumes
  (engine switch is a re-bootstrap).

### Added

- **labinfo `connections_list` tool**: agents can now fetch the protocol-level
  connection details of every lab service (optionally filtered by service) —
  endpoints per protocol (SMTP, LDAP/LDAPS, DNS, NFS, TACACS+, RADIUS, MCP),
  client parameters (LDAP DNs, DNS zones, NFS mount options, SMTP posture,
  AAA specifics), and connection credentials (LDAP bind password, RADIUS
  shared secret) revealed only in dev mode. The catalog now requires a
  `connection` block per service (fail-closed), so future services can't
  ship without connection details.
- **TacLab (TACACS+/RADIUS)** integration: the `go-lab-tacacs-mcp` appliance
  runs as its own compose project on the shared network, with its `labgen`
  baseline generated on first `make up`, TacLab MCP tools behind the
  gateway, standard TACACS+ (49/300) and RADIUS (1812/1813 udp) data
  planes, and a control plane on 18049. Smoke coverage includes a real RADIUS
  PAP Access-Request (accept + reject paths).
- **maildev mail sink (receive-only)**: SMTP ingest on 1025 and basic-authed
  web UI/REST on 1080. Profiles can set any maildev flag via
  `maildev/maildev.yaml`, but relay/outbound flags (`outgoing-*`,
  `auto-relay*`) are rejected fail-closed — the sink never sends mail.
  Captured mail is ephemeral (tmpfs).
- **labinfo service directory**: first-party MCP service whose
  `endpoints_list` tool hands agents the user-facing URL catalog of every
  service, with credentials revealed only in dev mode.
- **`LAB_DEV_MODE`** profile knob: one switch between hardened (enterprise
  gateway, redacted credentials) and dev (open gateway, revealed credentials).
- **Configuration profiles** (`profiles/<name>/`): per-team ports, gateway
  mode, storage paths, and service configs, selected via `PROFILE`.
- **Go orchestration CLI** (`cmd/mcplab`) replacing the original bash
  scripts, with unit/regression tests and an end-to-end smoke test
  (DNS, LDAP, NFS, TACACS+/RADIUS, mail, labinfo).

### Initial POC

- MCPJungle gateway aggregating LabDNS, LabLDAP, and a ratarmount-rs
  userspace NFSv3 export, orchestrated with docker compose on a shared
  network, with static bearer auth on every internal hop and vendored-repo
  patches tracked in `patches/` (upstream PRs open).
