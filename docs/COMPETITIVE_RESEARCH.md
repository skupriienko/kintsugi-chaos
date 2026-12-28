# Competitive Research — `kintsugi-chaos` (`v1.0.1`)

## Executive Summary

`kintsugi-chaos` fills a **pre-execution resilience-hygiene niche** that sits upstream of live chaos engineering platforms (**`Chaos Mesh`**, **`LitmusChaos`**, **`Gremlin`**) and alongside traditional shell analyzers (**`ShellCheck`**, **`shfmt`**). Live chaos platforms inject real kernel, network, and pod faults inside Kubernetes clusters or hybrid VMs; `ShellCheck` and `shfmt` enforce POSIX syntax correctness and formatting. Neither verifies that **historical post-mortem incidents remain mapped to active regression tests** (`kintsugi.py`), probes **runbooks against literal-minded AI agent misinterpretations** (`neznaiko.py`), or flags **syntactically valid but destructive shell commands** (`bash_negativa.py`) with zero runtime dependencies over stdio MCP `2026-07-28`.

## Key Research Findings

1. **`Chaos Mesh` & `LitmusChaos` Anchor Open-Source Kubernetes Chaos:** Both CNCF Apache-2.0 projects dominate live fault injection in Kubernetes (`https://github.com/chaos-mesh/chaos-mesh`, `https://github.com/litmuschaos/litmuschaos`). **Chaos Mesh** excels at granular low-level fault primitives (kernel/syscall, time skew, I/O, DNS, HTTP, network partitions). **LitmusChaos** excels at GitOps workflow orchestration (`ChaosCenter`, `ChaosHub`, Argo Workflows). Neither runs zero-dependency static post-mortem or shell safety checks.
2. **`Gremlin` Leads Commercial Hybrid-Infrastructure Chaos:** Proprietary SaaS platform **`Gremlin`** (`https://www.gremlin.com/`) spans Kubernetes, VMs, bare metal, and multi-cloud services with enterprise RBAC, SSO, audit logs, and automatic safety aborts/freezes. It is an operational chaos platform rather than a local CLI/MCP linter.
3. **`ShellCheck` Is Blind to Syntactically Valid Destructive Commands:** `koalaman/shellcheck` (`https://github.com/koalaman/shellcheck`) checks ~300+ deterministic AST rules (`SCxxxx`) for quoting, globbing, and syntax bugs in ~100ms. However, `rm -rf "$target_dir"`, `dd`, `mkfs`, or `curl | bash` are syntactically valid shell—so `ShellCheck` passes them. That blind spot is especially dangerous when AI coding agents execute generated scripts.
4. **`shfmt` Enforces Style Consistency Only:** `mvdan/sh` (`shfmt`, `https://github.com/mvdan/sh`) formats shell scripts cleanly using rigid style rules (Google/POSIX) without inspecting semantic danger or idempotency.
5. **Defense-in-Depth for AI-Generated Shell Requires Layered Guards:** Modern agent-safety architectures chain formatting (`shfmt`), syntax/robustness (`ShellCheck`), **destructive/non-idempotent pattern guards (`bash_negativa.py`)**, and sandboxed execution/approval gates before running commands.
6. **Post-Mortem Regressions Recur When Incident-to-Test Links Rot:** Organizations routinely document action items in post-mortems, then lose the corresponding invariant tests during refactors. `verify_golden_seams()` turns incident-to-test traceability into a deterministic CI check.

## Competitor Profiles

### 1. `Chaos Mesh` (`chaos-mesh/chaos-mesh`, CNCF, Apache-2.0)
- **URL:** `https://github.com/chaos-mesh/chaos-mesh`
- **Strengths:** Extremely granular Kubernetes-native fault primitives via CRDs (pod, network, I/O, stress, time skew, kernel/syscall, DNS, HTTP) with a built-in web dashboard.
- **Limitations vs `kintsugi-chaos`:** Requires a Kubernetes cluster; does not check incident-to-test seams, runbook ambiguity, or destructive bash scripts.

### 2. `LitmusChaos` (`litmuschaos/litmuschaos`, CNCF, Apache-2.0)
- **URL:** `https://github.com/litmuschaos/litmuschaos`
- **Strengths:** Multi-cluster `ChaosCenter`, reusable `ChaosHub` experiment catalog, Argo Workflows sequencing, and declarative validation probes.
- **Limitations vs `kintsugi-chaos`:** Heavy Kubernetes control plane; no static post-mortem verification or shell safety linting.

### 3. `Gremlin` (Enterprise Platform)
- **URL:** `https://www.gremlin.com/`
- **Strengths:** Universal support across Kubernetes, VMs, bare metal, and cloud services; enterprise RBAC, SSO, audit trails, and automatic safety freezes.
- **Limitations vs `kintsugi-chaos`:** Paid enterprise licensing and agent deployment; not a zero-dependency local CLI/MCP linter.

### 4. `ShellCheck` (`koalaman/shellcheck`) & `shfmt` (`mvdan/sh`)
- **URLs:** `https://github.com/koalaman/shellcheck`, `https://github.com/mvdan/sh`
- **Strengths:** Gold-standard POSIX/Bash static syntax/quoting linter (~300+ `SCxxxx` rules) and fast automated shell formatter.
- **Limitations vs `kintsugi-chaos`:** Blind to syntactically valid destructive commands (`rm -rf`, `curl | bash`), runbook literalism, and incident-to-test seams.

## Multi-Dimensional Comparison Matrix

| Dimension | `kintsugi-chaos` | `Chaos Mesh` | `LitmusChaos` | `Gremlin` | `ShellCheck` / `shfmt` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Zero External Runtime Deps** | Yes (`stdlib`) | No (K8s) | No (K8s) | No (SaaS) | Haskell / Go bin |
| **Incident-to-Test Golden Seams** | Yes (`kintsugi.py`) | No | No | No | No |
| **Literal-Agent Runbook Chaos** | Yes (`neznaiko.py`) | No | No | No | No |
| **Destructive Bash Pattern Audit** | Yes (`bash_negativa.py`) | No | No | No | No (syntax/style) |
| **POSIX Syntax / Style Rules** | Basic | No | No | No | Yes (300+ `SCxxxx`) |
| **Live K8s Pod / Network Faults** | No | Yes (kernel/net) | Yes (Argo) | Yes (hybrid) | No |
| **Hybrid VM / Bare-Metal Chaos** | No | No | Limited | Yes | No |
| **Built-In Stdio MCP Server** | Yes (`2026-07-28`) | No | No | No | No |

## When Competitors Are Strictly Superior

- **Choose `Chaos Mesh`** when injecting granular low-level faults (kernel syscalls, clock skew, I/O, DNS, HTTP, network partitions) inside **Kubernetes**.
- **Choose `LitmusChaos`** when orchestrating multi-step, multi-cluster **GitOps chaos workflows** with shared `ChaosHub` experiments and Argo Workflows.
- **Choose `Gremlin`** when running enterprise chaos programs across **hybrid infrastructure (VMs + Kubernetes + bare metal)** requiring RBAC, SSO, and managed safety freezes.
- **Choose `ShellCheck` + `shfmt`** for comprehensive POSIX/Bash syntax, quoting, globbing analysis (~300+ rules), and consistent code formatting.

## Recommended Defense-in-Depth Pipeline

1. **`shfmt -w`** — Enforce consistent shell formatting.
2. **`shellcheck`** — Catch syntax, quoting, and globbing bugs (`SCxxxx`).
3. **`kintsugi-chaos lint-bash`** — Block destructive or non-idempotent commands before AI agents run them.
4. **`kintsugi-chaos verify-seams`** & **`neznaiko-chaos`** — Keep post-mortem regression tests intact and harden runbooks against literal misinterpretation.
5. **`Chaos Mesh` / `LitmusChaos` / `Gremlin`** — Validate live runtime resilience in staging/production clusters.

## Frequently Asked Questions

- **Does `kintsugi-chaos` replace `ShellCheck`?** No. `ShellCheck` catches ~300+ syntax/quoting bugs; `bash_negativa.py` catches destructive and non-idempotent commands that `ShellCheck` considers valid.
- **Does `kintsugi-chaos` kill Kubernetes pods or drop packets?** No. It is a zero-dependency static verifier; use `Chaos Mesh`, `LitmusChaos`, or `Gremlin` for live fault injection.
- **Can `kintsugi-chaos-mcp` run in air-gapped agent environments?** Yes. Zero runtime dependencies and zero outbound network calls.

## Primary Sources

- `chaos-mesh/chaos-mesh`: https://github.com/chaos-mesh/chaos-mesh
- `litmuschaos/litmuschaos`: https://github.com/litmuschaos/litmuschaos
- Gremlin Chaos Engineering: https://www.gremlin.com/
- `koalaman/shellcheck`: https://github.com/koalaman/shellcheck
- `mvdan/sh` (`shfmt`): https://github.com/mvdan/sh

## Research Methodology

- Chaos-engineering and shell-linting tool comparisons were verified via targeted web searches.
- All `kintsugi-chaos` modules (`kintsugi.py`, `neznaiko.py`, `bash_negativa.py`, `cli.py`, `mcp_server.py`), symbols (`IncidentRecord`, `verify_golden_seams`, `verify_golden_seams_raw`, `run_neznaiko_chaos`, `lint_bash_script`), and CLI subcommands reflect the repository's `README.md`.
- Zero unverified benchmark figures or synthetic speedups are claimed in this document.

## Layer-by-Layer Positioning

| Layer | `kintsugi-chaos` Role | Complementary Tool |
| :--- | :--- | :--- |
| Post-Mortem Test Traceability | Core strength (`verify-seams`) | CI test runner (`pytest`) |
| Runbook Literalism Stress-Test | Core strength (`neznaiko-chaos`) | Agent workflow docs |
| Shell Syntax & Formatting | Out of scope | `ShellCheck`, `shfmt` |
| Destructive Shell Pre-Screen | Core strength (`lint-bash`) | Container sandbox / Gate-0 |
| Live Infrastructure Faults | Out of scope | `Chaos Mesh`, `LitmusChaos`, `Gremlin` |

## Related Documentation

- [README](../README.md)
- [Architecture](ARCHITECTURE.md)
- [Specification](spec.md)
- [Quickstart Example](../examples/quickstart.py)
- [License](../LICENSE)
- [`chaos-mesh/chaos-mesh`](https://github.com/chaos-mesh/chaos-mesh)
- [`litmuschaos/litmuschaos`](https://github.com/litmuschaos/litmuschaos)
- [`koalaman/shellcheck`](https://github.com/koalaman/shellcheck)
- [`mvdan/sh`](https://github.com/mvdan/sh)
- [Gremlin](https://www.gremlin.com/)
- [License Notes](../LICENSE)

## Glossary of Resilience & Shell-Safety Terms

- **Golden Seam (`kintsugi.py`):** Verified 1:1 link mapping a historical `IncidentRecord` to an active regression test.
- **Literal-Agent Failure (`neznaiko.py`):** Runbook failure caused when an AI agent follows ambiguous instructions verbatim without implicit human context.
- **Bash Negativa (`bash_negativa.py`):** Static screening for destructive or non-idempotent shell constructs that syntax linters pass.
- **CRD (Custom Resource Definition):** Kubernetes extension mechanism used by `Chaos Mesh` and `LitmusChaos` to declare fault experiments.
- **Strict Mode (`set -euo pipefail`):** Defensive Bash header exiting on errors, unset variables, and failed pipeline stages.
- **Defense-in-Depth:** Layering `shfmt`, `ShellCheck`, `kintsugi-chaos`, sandboxing, and live cluster chaos testing.

## Adoption Checklist

1. Record every production incident as an `IncidentRecord` mapped to an active regression test name.
2. Run `kintsugi-chaos lint-bash` alongside `shellcheck` in pre-commit hooks and agent pre-execution gates.
3. Run `kintsugi-chaos neznaiko-chaos` against operational runbooks before granting agents autonomous remediation rights.
4. Pair with `Chaos Mesh`, `LitmusChaos`, or `Gremlin` for live runtime fault injection in Kubernetes/hybrid clusters.

## Maintenance & Re-Audit Cadence

- Review `Chaos Mesh`, `LitmusChaos`, `Gremlin`, `ShellCheck`, and `shfmt` ecosystem status annually.
- Confirm `kintsugi-chaos` remains strictly zero-dependency on Python `3.11+` stdlib.
- Run `python examples/quickstart.py` before tagging any release.
