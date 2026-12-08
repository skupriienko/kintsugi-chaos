# kintsugi-chaos Technical Specification

**Version:** `1.0.1`  
**License:** `Apache-2.0`  
**Package:** `kintsugi_chaos`

## 1. Problem & Scope

Prevent recurring outages, literal-minded agent runbook failures, and destructive shell commands: Kintsugi Golden-Seam post-mortem verifier, Neznaiko chaos tester, and Bash Negativa linter.

## 2. Module Architecture

- **`kintsugi.py`**: Verifies every historical `IncidentRecord` maps to an active invariant test (`verify_golden_seams`, `verify_golden_seams_raw`).
- **`neznaiko.py`**: Stress-tests runbook steps and JSON schemas against naive literal-agent misinterpretations (`run_neznaiko_chaos`).
- **`bash_negativa.py`**: Statically audits shell scripts for destructive or non-idempotent patterns (`lint_bash_script`).
- **`cli.py` & `mcp_server.py`**: CLI (`verify-seams`, `neznaiko-chaos`, `lint-bash`) and MCP server.

## 3. CLI & MCP Interface

- **CLI binary:** `kintsugi-chaos` (subcommands: `verify-seams`, `neznaiko-chaos`, `lint-bash`)
- **MCP server:** `kintsugi-chaos-mcp` (stdio JSON-RPC 2.0, protocol `2026-07-28`)

## 4. Invariants

- Zero third-party runtime dependencies (`dependencies = []`).
- Deterministic outputs for identical inputs.
- Strict type checking (`mypy --strict`) and zero-warning test suite (`pytest -q`).
