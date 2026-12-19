"""#180 Kintsugi: incident post-mortem Golden Seam invariant verifier."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class IncidentRecord:
    """Historical incident post-mortem record."""

    incident_id: str
    root_cause: str
    invariant_test_id: str
    severity: str = "HIGH"


def verify_golden_seams(
    incidents: Sequence[IncidentRecord],
    active_tests: Sequence[str],
) -> dict[str, Any]:
    """Verify every historical incident maps to an active invariant test."""
    active_set = {t.strip() for t in active_tests if t.strip()}
    if not incidents:
        return {
            "status": "PASS",
            "total_incidents": 0,
            "guarded_count": 0,
            "coverage_pct": 100.0,
            "unsealed_incidents": [],
            "golden_seams": [],
        }

    unsealed: list[dict[str, str]] = []
    seams: list[dict[str, str]] = []
    for inc in sorted(incidents, key=lambda x: x.incident_id):
        test_id = inc.invariant_test_id.strip()
        if test_id and test_id in active_set:
            seams.append(
                {
                    "incident_id": inc.incident_id,
                    "invariant_test_id": test_id,
                    "severity": inc.severity,
                    "status": "SEALED",
                }
            )
        else:
            unsealed.append(
                {
                    "incident_id": inc.incident_id,
                    "root_cause": inc.root_cause,
                    "expected_test_id": test_id or "<missing>",
                    "severity": inc.severity,
                }
            )

    total = len(incidents)
    guarded = len(seams)
    coverage = round((guarded / total) * 100.0, 2)
    return {
        "status": "PASS" if not unsealed else "FAIL",
        "total_incidents": total,
        "guarded_count": guarded,
        "coverage_pct": coverage,
        "unsealed_incidents": unsealed,
        "golden_seams": seams,
    }


def verify_golden_seams_raw(
    raw_incidents: Sequence[Mapping[str, Any]],
    active_tests: Sequence[str],
) -> dict[str, Any]:
    """Parse raw dict payloads and verify Kintsugi Golden Seams."""
    records = [
        IncidentRecord(
            incident_id=str(item["incident_id"]).strip(),
            root_cause=str(item.get("root_cause", "")),
            invariant_test_id=str(item.get("invariant_test_id", "")),
            severity=str(item.get("severity", "HIGH")),
        )
        for item in raw_incidents
    ]
    return verify_golden_seams(records, active_tests)
