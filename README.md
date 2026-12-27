# CageMCP (`v0.2.0`) — Capability-Verified MCP Tool Firewall & Secret Redactor

**100% Native [Blood](https://blood-lang.org/) (`v0.0.24`)** • **Zero Runtime Dependencies** • **Zero `std.Unsafe`** • **Zero Lint Findings** • **Formally Verified (`pkg/verify`, 400 adversarial trials)**

CageMCP is the security pillar of the native Blood AI Agent stack alongside **[ZapD](https://github.com/arm00pv/zapd)** (Block-Parallel Speculative Decoder & Auto-Healing Proxy) and **[VaultIR](https://github.com/arm00pv/vaultir)** (Hybrid Vector + BM25 + Episodic Memory Engine).

It compiles into a single **~680 KiB native executable (`cagemcp`)**, **~150 KiB C-ABI shared library (`cagemcp.dll` / `libcagemcp.so` / `libcagemcp.dylib`)**, and ships with a zero-dependency `pip`-installable Python SDK (`import cagemcp`).

## What's New in `v0.2.0`
- **Upstream MCP HTTP Forwarding (`--upstream URL`):** Evaluates MCP `tools/call` requests first, blocks violations with JSON-RPC `-32003`, forwards allowed calls over native Blood TCP, and automatically scrubs secrets & flags prompt injections in upstream responses.
- **Persistent BLAKE3-256 `.b3log` Audit Chain (`--audit-log FILE.b3log` & `cagemcp verify-log`):** Persists every cryptographic audit link to disk, reloads and verifies on startup, and pinpoints single-bit tampering from CLI.
- **Python SDK (`pip install -e .`):** Zero-dependency `ctypes` bindings to `cagemcp.dll` + `CageClient` HTTP/MCP client.

## Core Capabilities

| Layer | Guarantee |
| :--- | :--- |
| **Zero-Regex O(N) Secret & PII Redactor** | Deterministically redacts PEM private keys, OpenAI/Anthropic `sk-*`, GitHub `ghp_*` / `github_pat_*`, AWS `AKIA*`, Google `AIza*`, Slack `xox*`, `Bearer` tokens, and US SSNs in strict linear time (zero backtracking / zero ReDoS). |
| **Indirect Prompt-Injection Guard** | Flags hostile instructions hidden in untrusted tool outputs (`ignore previous instructions`, `<\|im_start\|>system`, `exfiltrate`, `[system override]`, etc.). |
| **Filesystem Path Jail & Sensitive-File Shield** | Rejects `..` escapes, UNC network paths (`\\server\share`), NUL bytes, and blocks credential files (`.env`, `.ssh/id_rsa`, `credentials.json`, `.aws/credentials`, `/etc/shadow`). |
| **Shell Injection Blocker & Circuit Breaker** | Blocks dangerous metacharacters (`&&`, `||`, `;`, `$(`, `` ` ``, `rm -rf`, `| iex`, `Invoke-Expression`) and enforces deny-first tool allowlists + per-session call caps. |
| **Tamper-Evident BLAKE3-256 Audit Chain** | Cryptographically chains every `ALLOW`, `DENY`, `REDACT`, and `QUARANTINE` decision from genesis (`verify_audit_chain` pinpoints any single-bit tampering to the exact `seq`). |
| **HTTP/1.1 + MCP JSON-RPC 2.0 + Live `/ui`** | Serves `/v1/mcp` (returning JSON-RPC `-32003 Policy Denied` on blocked calls), `/v1/check_call`, `/v1/redact`, `/audit`, `/v1/verify_audit`, `/stats`, and a built-in dark Security Console at `/ui`. |

## Quick Start

```bash
# Run built-in benchmark (redaction, path jail, BLAKE3 audit chain)
cagemcp bench

# Start the live Capability Firewall & Security Console on :8793
cagemcp serve --port 8793 --root /path/to/workspace

# Check a path or tool call from CLI
cagemcp check-path /workspace "../../.env"
cagemcp redact --text "key=sk-proj-1234567890abcdefghij" --json
```

## Install via Package Managers

- **Windows (Scoop):**
  ```powershell
  scoop bucket add arm00pv https://github.com/arm00pv/scoop-bucket
  scoop install arm00pv/cagemcp
  ```
- **macOS / Linux (Homebrew):**
  ```bash
  brew tap arm00pv/tap
  brew install cagemcp
  ```

## Build & Formally Verify from Source

```bash
blood pkg lock
blood check --all-errors
blood lint
blood test --show-output
blood build cagemcp.cli.main -o dist/cagemcp
blood build cagemcp --emit cdylib --emit-header dist/cagemcp.h -o dist/libcagemcp.so
```

### Formal `pkg/verify` Proofs Included (`src/cagemcp_tests.blood`)
1. **Secret Non-Survival (150 trials):** Randomized `sk-*`, `ghp_*`, `AKIA*`, `AIza*`, and SSN secrets never survive `redact_secrets`.
2. **Path-Jail Non-Escape (150 trials):** Randomized `..` traversal depths, backslash variants, and UNC paths never bypass `path_is_jailed`.
3. **BLAKE3 Chain Tamper Detection (100 trials):** Modifying any single entry `k` in a randomized audit chain always causes `verify_audit_chain` to fail at `broken_at_seq == .Some(k)`.

## License

Apache-2.0
