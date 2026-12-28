# kintsugi-chaos

> Prevent recurring outages, literal-minded agent runbook failures, and destructive shell commands: Kintsugi Golden-Seam post-mortem verifier, Neznaiko chaos tester, and Bash Negativa linter.


[![CI](https://github.com/skupriienko/kintsugi-chaos/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/kintsugi-chaos/actions/workflows/ci.yml) ![Version v1.0.1](https://img.shields.io/badge/version-v1.0.1-blue.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

## The Problem: Recurring Outages and Fragile Runbooks

Prevent recurring outages, literal-minded agent runbook failures, and destructive shell commands: Kintsugi Golden-Seam post-mortem verifier, Neznaiko chaos tester, and Bash Negativa linter.

## Installation

```bash
pip install -e .
```

## Quickstart

Run the verified quickstart script:

```bash
python examples/quickstart.py
kintsugi-chaos --help
```

```python
"""Quickstart example for kintsugi-chaos."""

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
assert seams["status"] == "PASS"

chaos = run_neznaiko_chaos(runbook_steps=["Check health endpoint", "Restart service if unhealthy"])
assert isinstance(chaos, dict)

bash_res = lint_bash_script("#!/usr/bin/env bash\nset -euo pipefail\necho ok\n")
assert bash_res["status"] == "PASS"
print("kintsugi-chaos quickstart OK:", seams["status"])
```

## Competitive Comparison Matrix

| Capability | `kintsugi-chaos` | Chaos Mesh / Gremlin | `shellcheck` |
| :--- | :--- | :--- | :--- |
| Runtime dependencies | `0` (pure stdlib) | Kubernetes / heavy | Haskell binary |
| Incident-to-test golden seams | Built-in | None | None |
| Literal-agent runbook chaos | Built-in | None | None |
| Destructive bash audit | Built-in | None | Style/syntax |

See [Architecture](docs/ARCHITECTURE.md) and [Competitive Research](docs/COMPETITIVE_RESEARCH.md).

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md) for the full specification.

| Component | Responsibility |
| :--- | :--- |
| `kintsugi.py` | Verifies every historical `IncidentRecord` maps to an active invariant test (`verify_golden_seams`, `verify_golden_seams_raw`). |
| `neznaiko.py` | Stress-tests runbook steps and JSON schemas against naive literal-agent misinterpretations (`run_neznaiko_chaos`). |
| `bash_negativa.py` | Statically audits shell scripts for destructive or non-idempotent patterns (`lint_bash_script`). |
| `cli.py` & `mcp_server.py` | CLI (`verify-seams`, `neznaiko-chaos`, `lint-bash`) and MCP server. |

- **CLI subcommands:** `verify-seams`, `neznaiko-chaos`, `lint-bash`
- **MCP server:** `kintsugi-chaos-mcp` (stdio JSON-RPC 2.0)

## When NOT to Use

- You need live Kubernetes/network fault injection (use Chaos Mesh or Gremlin).
- You want a full POSIX shell parser/formatter like `shellcheck` or `shfmt`.
- You need an incident-management pager or ticketing workflow.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
