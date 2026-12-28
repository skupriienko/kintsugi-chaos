# Architecture — `kintsugi-chaos` (`v1.0.1`)

`kintsugi-chaos` is a deterministic, zero-runtime-dependency Python `3.11+` resilience-hygiene suite combining three complementary static verifiers: the **Kintsugi Golden-Seam post-mortem verifier** (`kintsugi.py`), the **Neznaiko literal-agent runbook chaos tester** (`neznaiko.py`), and the **Bash Negativa destructive-command linter** (`bash_negativa.py`). It exposes a Python SDK, a 3-subcommand CLI (`kintsugi-chaos`), and a stdio JSON-RPC 2.0 MCP `2026-07-28` server (`kintsugi-chaos-mcp`).

## Three-Module Resilience Pipeline

```text
  Historical Incidents   |   Runbook Steps / Schemas   |   Shell Script
          |              |             |               |        |
          v              |             v               |        v
  +--------------------+ | +-------------------------+ | +--------------------+
  |  kintsugi.py       | | |  neznaiko.py            | | |  bash_negativa.py  |
  |  verify_golden_    | | |  run_neznaiko_chaos()   | | |  lint_bash_script()|
  |  seams()           | | |  literal-agent stress   | | |  destructive /     |
  |  Incident -> Test  | | |  test on runbooks/JSON  | | |  non-idempotent    |
  +--------------------+ | +-------------------------+ | +--------------------+
          |              |             |               |        |
          +--------------+-------------+---------------+--------+
                                       |
                                       v
  +-------------------------------------------------------------------+
  |  Structured Verdict Dicts (status: "PASS" | "FAIL", findings)     |
  |  cli.py (verify-seams | neznaiko-chaos | lint-bash)               |
  |  kintsugi-chaos-mcp (stdio JSON-RPC 2.0, 2026-07-28)              |
  +-------------------------------------------------------------------+
```

## Module Breakdown (`src/kintsugi_chaos/`)

| Module | Primary Symbols | Responsibility |
| :--- | :--- | :--- |
| `src/kintsugi_chaos/kintsugi.py` | `IncidentRecord`, `verify_golden_seams`, `verify_golden_seams_raw` | Verifies every historical `IncidentRecord` maps to an active invariant test in `active_tests`, preventing recurring regressions |
| `src/kintsugi_chaos/neznaiko.py` | `run_neznaiko_chaos` | Stress-tests runbook steps and JSON schemas against naive, literal-minded AI agent misinterpretations |
| `src/kintsugi_chaos/bash_negativa.py` | `lint_bash_script` | Statically audits shell scripts for destructive or non-idempotent patterns (`rm -rf`, unchecked pipes, missing strict mode) |
| `src/kintsugi_chaos/cli.py` | `verify-seams`, `neznaiko-chaos`, `lint-bash` | Scriptable CLI interface suited for CI/CD PR gates |
| `src/kintsugi_chaos/mcp_server.py` | `kintsugi-chaos-mcp` | Stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`) |

## Core Verification Semantics

### 1. Kintsugi Golden-Seam Post-Mortem Verifier (`kintsugi.py`)
Named after the Japanese art of repairing broken pottery with gold, `verify_golden_seams(incidents, active_tests)` ensures every historical `IncidentRecord(incident_id, description, required_test)` is backed by an active test name in the current test suite. If a regression test is silently deleted or renamed, the gate returns `status != "PASS"`.

### 2. Neznaiko Literal-Agent Chaos Tester (`neznaiko.py`)
Human operators fill in implicit context when reading vague runbooks ("Restart service if unhealthy"); literal-minded AI agents do not. `run_neznaiko_chaos(runbook_steps=[...])` probes runbook steps and JSON schemas for ambiguity, missing preconditions, and unguarded failure branches.

### 3. Bash Negativa Linter (`bash_negativa.py`)
Complements syntax linters like **`ShellCheck`** (which consider `rm -rf "$dir"` syntactically valid). `lint_bash_script()` statically flags destructive and non-idempotent shell constructs before AI agents execute them.

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Effect | S | O | D | AP | Mitigation |
| :--- | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| KC-01 | Regression test renamed/deleted after incident | Recurring outage | 9 | 4 | 2 | High | `verify_golden_seams()` enforces 1:1 `IncidentRecord` -> test |
| KC-02 | Destructive shell command passes `ShellCheck` | Data loss / system damage | 10 | 3 | 2 | High | `lint_bash_script()` checks destructive/non-idempotent patterns |
| KC-03 | Ambiguous runbook step followed literally by agent | Partial outage or wrong rollback | 8 | 5 | 3 | High | `run_neznaiko_chaos()` flags unguarded instructions |
| KC-04 | Mistaken for live Kubernetes fault injector | No pod/network chaos executed | 6 | 3 | 2 | Low | Document explicit non-goal; use `Chaos Mesh` / `LitmusChaos` |
| KC-05 | Expected full POSIX parser / auto-formatter | Subtle bash syntax quirks missed | 6 | 4 | 2 | Low | Pair with `ShellCheck` and `shfmt` in CI |
| KC-06 | Empty `incidents` or `runbook_steps` list | Vacuous pass | 5 | 3 | 2 | Low | Treat cleanly and validate caller inputs |

## Operational Runbook

```bash
# Editable install (zero external runtime deps)
pip install -e .

# Run bundled quickstart verification script
python examples/quickstart.py

# Inspect CLI subcommands: verify-seams, neznaiko-chaos, lint-bash
kintsugi-chaos --help
```

## Explicit Architectural Non-Goals

- **Not a Live Fault-Injection Platform:** Does not inject pod kills, network partitions, or kernel faults into Kubernetes; use **`Chaos Mesh`**, **`LitmusChaos`**, or **`Gremlin`**.
- **Not a Full POSIX Shell Parser / Formatter:** Pair with **`ShellCheck`** (syntax/quoting rules) and **`shfmt`** (formatting).
- **Not an Incident Pager / Ticketing System:** Consumes structured `IncidentRecord` lists and produces deterministic verdicts; does not manage on-call rotations.

## Packaging & Security Posture

- Python `3.11+` with **zero third-party runtime dependencies**.
- Apache-2.0 licensed (`LICENSE`).
- Zero outbound network calls; completely stateless and safe for pre-execution agent hooks.

## Example Invocation

```python
from kintsugi_chaos import (
    IncidentRecord,
    lint_bash_script,
    run_neznaiko_chaos,
    verify_golden_seams,
)

seams = verify_golden_seams(
    incidents=[IncidentRecord("INC-001", "missing null check", "test_null_guard")],
    active_tests=["test_null_guard"],
)
chaos = run_neznaiko_chaos(runbook_steps=["Check health endpoint", "Restart service if unhealthy"])
bash_res = lint_bash_script("#!/usr/bin/env bash\nset -euo pipefail\necho ok\n")
assert seams["status"] == "PASS" and bash_res["status"] == "PASS"
```

## Related Documentation

- [README](../README.md)
- [Specification](spec.md)
- [Competitive Research](COMPETITIVE_RESEARCH.md)
- [Quickstart Example](../examples/quickstart.py)
- [License](../LICENSE)
