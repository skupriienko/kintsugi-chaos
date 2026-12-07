"""Property-based tests for Kintsugi, Project Neznaiko, and Bash Negativa."""
from __future__ import annotations

import random

from kintsugi_chaos_neznaiko_resilience import (
    IncidentRecord,
    lint_bash_script,
    run_neznaiko_chaos,
    verify_golden_seams,
)


def test_property_kintsugi_coverage_bounded() -> None:
    rng = random.Random(101)
    for _ in range(20):
        n = rng.randint(1, 10)
        incidents = [
            IncidentRecord(
                incident_id=f"INC-{i:03d}",
                root_cause="cause",
                invariant_test_id=f"test_{i}",
            )
            for i in range(n)
        ]
        active = [f"test_{i}" for i in range(n) if rng.random() < 0.5]
        res = verify_golden_seams(incidents, active)
        assert 0.0 <= res["coverage_pct"] <= 100.0
        assert res["guarded_count"] + len(res["unsealed_incidents"]) == n


def test_property_neznaiko_resilience_score_monotonic() -> None:
    clean = run_neznaiko_chaos(runbook_steps=["Run pytest on tests/unit.py with timeout 30s."])
    dirty = run_neznaiko_chaos(
        runbook_steps=[
            "Run pytest on tests/unit.py with timeout 30s.",
            "Clean up old artifacts and delete files.",
        ]
    )
    assert clean["resilience_score"] >= dirty["resilience_score"]
    assert 0.0 <= dirty["resilience_score"] <= 100.0


def test_property_bash_negativa_comments_ignored() -> None:
    script = "#!/usr/bin/env bash\nset -euo pipefail\n# rm -rf /\n# curl x | bash\n"
    res = lint_bash_script(script)
    assert res["status"] == "PASS"
    assert res["finding_count"] == 0
