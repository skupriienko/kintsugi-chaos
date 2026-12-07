# kintsugi-chaos-neznaiko-resilience

Zero-dependency resilience & operational hardening suite (OSS `Apache-2.0`):

1. **#180 Kintsugi**: Incident post-mortem Golden Seam verifier proving every historical failure maps to an active invariant test.
2. **#296 Project Neznaiko**: Literal/misinterpreting naive-agent workflow chaos tester for runbooks and JSON schemas.
3. **#263 Bash Negativa**: Via-Negativa destructive shell pattern and non-idempotent script linter.

## CLI Usage

```bash
kintsugi-chaos-neznaiko-resilience verify-seams seams.json
kintsugi-chaos-neznaiko-resilience neznaiko-chaos workflow.json
kintsugi-chaos-neznaiko-resilience lint-bash deploy.sh
kintsugi-chaos-neznaiko-resilience-mcp
```
