"""#263 Bash Negativa: Via-Negativa destructive shell pattern & non-idempotent script linter."""

from __future__ import annotations

import re
from typing import Any

_RULES: tuple[tuple[str, str, re.Pattern[str], str], ...] = (
    (
        "BN-001",
        "CRITICAL",
        re.compile(r"\brm\s+-[^\n]*r[^\n]*f[^\n]*\s+(/|\*|\$\{?[A-Za-z_][A-Za-z0-9_]*\}?/?\b)"),
        "Destructive 'rm -rf' with root, glob, or unguarded variable expansion (use ${VAR:?} or explicit path).",
    ),
    (
        "BN-002",
        "CRITICAL",
        re.compile(r"\b(curl|wget)\b[^\n|]*\|\s*(ba)?sh\b"),
        "Piping remote download directly into shell interpreter.",
    ),
    (
        "BN-003",
        "HIGH",
        re.compile(r"\bchmod\s+(-R\s+)?777\b"),
        "Over-permissive 'chmod 777' breaks least-privilege.",
    ),
    (
        "BN-004",
        "MEDIUM",
        re.compile(r"(?<!#)\bmkdir\s+(?!-p\b)[^\n]+"),
        "Non-idempotent 'mkdir' without '-p' fails on re-run.",
    ),
    (
        "BN-005",
        "MEDIUM",
        re.compile(r"\bln\s+-s\s+"),
        "Non-idempotent 'ln -s' without '-f'/'-n' fails if symlink already exists.",
    ),
    (
        "BN-006",
        "HIGH",
        re.compile(r"\beval\s+"),
        "Dynamic 'eval' enables command injection and unpredictable expansion.",
    ),
)


def lint_bash_script(script: str) -> dict[str, Any]:
    """Lint a shell script for destructive Via-Negativa and non-idempotent patterns."""
    lines = script.splitlines()
    findings: list[dict[str, Any]] = []

    has_strict_mode = any(
        "set -e" in line or "set -euo pipefail" in line
        for line in lines[:25]
        if not line.lstrip().startswith("#")
    )
    if lines and not has_strict_mode:
        findings.append(
            {
                "rule_id": "BN-000",
                "severity": "HIGH",
                "line": 1,
                "message": "Missing 'set -euo pipefail' strict-mode header.",
            }
        )

    for idx, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            continue
        for rule_id, severity, pattern, msg in _RULES:
            if pattern.search(line):
                findings.append(
                    {
                        "rule_id": rule_id,
                        "severity": severity,
                        "line": idx,
                        "message": msg,
                    }
                )

    critical_or_high = sum(1 for f in findings if f["severity"] in {"CRITICAL", "HIGH"})
    return {
        "status": "PASS" if critical_or_high == 0 else "FAIL",
        "finding_count": len(findings),
        "critical_or_high": critical_or_high,
        "findings": findings,
    }
