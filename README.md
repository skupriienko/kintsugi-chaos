# kintsugi-chaos-neznaiko-resilience

[![CI](https://github.com/skupriienko/kintsugi-chaos-neznaiko-resilience/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/kintsugi-chaos-neznaiko-resilience/actions/workflows/ci.yml) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

Zero-dependency resilience suite: Kintsugi Golden-Seam post-mortem invariant verifier, Project Neznaiko naive-agent chaos tester, and Bash Negativa destructive shell linter.

## Why It Exists

Post-mortems rot when invariants aren't continuously verified, runbooks fail when agents read them literally, and shell scripts silently destroy state. `kintsugi-chaos-neznaiko-resilience` hardens all three failure modes.

## First-Principles Architecture

- **Kintsugi Golden-Seam Verifier (`kintsugi.py`)**: Verifies `IncidentRecord` post-mortem invariants (`verify_golden_seams`) so past outages cannot recur silently.
- **Project Neznaiko Chaos Tester (`neznaiko.py`)**: Stress-tests runbooks and tool schemas against literal-minded, naive-agent misinterpretations (`run_neznaiko_chaos`).
- **Bash Negativa Linter (`bash_negativa.py`)**: Statically audits shell scripts (`lint_bash_script`) for destructive commands, unquoted expansions, and non-idempotent patterns.

## Installation

```bash
pip install "git+https://github.com/skupriienko/kintsugi-chaos-neznaiko-resilience.git"
```

## CLI Quickstart

Available subcommands: `lint-bash`, `neznaiko-chaos`, `verify-seams`

```bash
kintsugi-chaos-neznaiko-resilience --help
kintsugi-chaos-neznaiko-resilience lint-bash --help
```

## Python API Quickstart

```python
from kintsugi_chaos_neznaiko_resilience import lint_bash_script

report = lint_bash_script("#!/usr/bin/env bash\nset -euo pipefail\nrm -rf /tmp/build\n")
print(report)
```

## MCP Server Configuration

Expose this toolkit over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `kintsugi-chaos-neznaiko-resilience-mcp`.

Available MCP tools: `kintsugi_verify_golden_seams`, `neznaiko_chaos_test`, `bash_negativa_lint`, `resilience_full_audit`, `check_license_status`

```json
{
  "mcpServers": {
    "kintsugi-chaos-neznaiko-resilience": {
      "command": "kintsugi-chaos-neznaiko-resilience-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under the **Apache-2.0** License. See [LICENSE](LICENSE) for full details.
