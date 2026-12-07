---
name: kintsugi-chaos-neznaiko-resilience
description: Zero-dependency resilience suite combining Kintsugi Golden-Seam post-mortem invariant verification, Project Neznaiko naive-agent runbook/schema chaos testing, and Bash Negativa destructive shell linting.
---

# kintsugi-chaos-neznaiko-resilience

Prove post-mortem invariants, stress-test runbooks against literal naive agents, and lint shell scripts for destructive or non-idempotent patterns with zero runtime dependencies.

## CLI Usage

```bash
kintsugi-chaos-neznaiko-resilience verify-seams seams.json
kintsugi-chaos-neznaiko-resilience neznaiko-chaos workflow.json
kintsugi-chaos-neznaiko-resilience lint-bash deploy.sh
kintsugi-chaos-neznaiko-resilience-mcp
```

## Consolidated Capabilities

1. `#180 Kintsugi`: Post-mortem Golden Seam verifier mapping every historical incident to an active invariant test.
2. `#296 Project Neznaiko`: Naive-agent literal-misinterpretation chaos tester for runbooks and schemas.
3. `#263 Bash Negativa`: Via-Negativa destructive shell pattern and non-idempotent script linter.

## MCP Tools (`2026-07-28`)

- `kintsugi_verify_golden_seams`
- `neznaiko_chaos_test`
- `bash_negativa_lint`
- `resilience_full_audit`
- `check_license_status`
