"""#296 Project Neznaiko: naive-agent literal-misinterpretation chaos tester."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

_AMBIGUOUS_VERBS = (
    "appropriate",
    "clean up",
    "cleanup",
    "handle",
    "ensure",
    "properly",
    "quickly",
    "recent",
    "old",
    "some",
    "etc",
    "as needed",
)
_DESTRUCTIVE_VERBS = ("delete", "drop", "purge", "wipe", "truncate", "reset", "destroy", "kill")
_UNIT_RE = re.compile(r"\b(timeout|delay|interval|limit|size|budget|ttl)\b", re.IGNORECASE)
_EXPLICIT_UNIT_RE = re.compile(
    r"\b(\d+\s*(ms|s|sec|seconds|min|minutes|mb|mib|gb|gib|bytes))\b", re.IGNORECASE
)


def _test_runbook_steps(steps: Sequence[str]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for idx, step in enumerate(steps, start=1):
        lower = step.lower()
        for phrase in _AMBIGUOUS_VERBS:
            if re.search(rf"\b{re.escape(phrase)}\b", lower):
                findings.append(
                    {
                        "target": f"step_{idx}",
                        "chaos_mode": "ambiguous_instruction",
                        "trigger": phrase,
                        "naive_agent_failure": f"Literal agent guesses arbitrary interpretation of '{phrase}'.",
                        "hardening": "Replace with deterministic predicate, exact path, or explicit threshold.",
                    }
                )
        if any(re.search(rf"\b{v}\b", lower) for v in _DESTRUCTIVE_VERBS) and (
            "dry-run" not in lower and "confirm" not in lower and "backup" not in lower
        ):
            findings.append(
                {
                    "target": f"step_{idx}",
                    "chaos_mode": "unguarded_destructive_verb",
                    "trigger": step.strip()[:80],
                    "naive_agent_failure": "Literal agent executes irreversible action without dry-run or scope guard.",
                    "hardening": "Add explicit --dry-run precheck, target allowlist, and rollback precondition.",
                }
            )
        if _UNIT_RE.search(step) and not _EXPLICIT_UNIT_RE.search(step):
            findings.append(
                {
                    "target": f"step_{idx}",
                    "chaos_mode": "unpinned_unit",
                    "trigger": step.strip()[:80],
                    "naive_agent_failure": "Literal agent confuses seconds vs milliseconds or MB vs MiB.",
                    "hardening": "Pin explicit SI/IEC unit suffix (e.g., 30s, 4MiB).",
                }
            )
    return findings


def _test_schema_fields(schema: Mapping[str, Any]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    props = schema.get("properties")
    if not isinstance(props, Mapping):
        return findings

    required = {str(r) for r in (schema.get("required") or ())}
    for field_name, raw_spec in sorted(props.items()):
        if not isinstance(raw_spec, Mapping):
            continue
        ftype = str(raw_spec.get("type", ""))
        if field_name not in required and "default" not in raw_spec:
            findings.append(
                {
                    "target": f"schema.properties.{field_name}",
                    "chaos_mode": "optional_without_default",
                    "trigger": field_name,
                    "naive_agent_failure": "Naive agent omits optional field or supplies null, causing KeyError/None.",
                    "hardening": "Add explicit 'default' or mark field as required.",
                }
            )
        if (
            ftype in {"integer", "number"}
            and "minimum" not in raw_spec
            and "maximum" not in raw_spec
        ):
            findings.append(
                {
                    "target": f"schema.properties.{field_name}",
                    "chaos_mode": "unbounded_numeric",
                    "trigger": field_name,
                    "naive_agent_failure": "Naive agent passes negative, zero, or 1e9 values.",
                    "hardening": "Specify explicit 'minimum' and 'maximum' bounds.",
                }
            )
        if (
            ftype == "string"
            and "enum" not in raw_spec
            and "pattern" not in raw_spec
            and "maxLength" not in raw_spec
        ):
            findings.append(
                {
                    "target": f"schema.properties.{field_name}",
                    "chaos_mode": "unconstrained_string",
                    "trigger": field_name,
                    "naive_agent_failure": "Naive agent passes free-form prose or oversized payload.",
                    "hardening": "Add 'enum', 'pattern', or 'maxLength' constraint.",
                }
            )
    return findings


def run_neznaiko_chaos(
    *,
    runbook_steps: Sequence[str] = (),
    schema: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Stress-test runbook steps and JSON schemas against naive literal-agent failures."""
    findings = _test_runbook_steps(runbook_steps)
    if schema:
        findings.extend(_test_schema_fields(schema))

    resilience_score = round(max(0.0, 100.0 - len(findings) * 12.5), 2)
    return {
        "status": "PASS" if not findings else "WARN",
        "finding_count": len(findings),
        "resilience_score": resilience_score,
        "findings": findings,
    }
