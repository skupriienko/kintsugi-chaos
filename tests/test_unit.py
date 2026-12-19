"""Unit tests for Kintsugi, Project Neznaiko, and Bash Negativa."""

from __future__ import annotations

from kintsugi_chaos import (
    IncidentRecord,
    lint_bash_script,
    run_neznaiko_chaos,
    verify_golden_seams,
)


def test_kintsugi_all_sealed_and_unsealed() -> None:
    incidents = (
        IncidentRecord(
            incident_id="INC-001", root_cause="Null token", invariant_test_id="test_null_token"
        ),
        IncidentRecord(
            incident_id="INC-002", root_cause="Race", invariant_test_id="test_missing_race"
        ),
    )
    res_fail = verify_golden_seams(incidents, ["test_null_token"])
    assert res_fail["status"] == "FAIL"
    assert res_fail["coverage_pct"] == 50.0
    assert res_fail["unsealed_incidents"][0]["incident_id"] == "INC-002"

    res_pass = verify_golden_seams(incidents, ["test_null_token", "test_missing_race"])
    assert res_pass["status"] == "PASS"
    assert res_pass["coverage_pct"] == 100.0


def test_neznaiko_detects_runbook_and_schema_hazards() -> None:
    res = run_neznaiko_chaos(
        runbook_steps=[
            "Clean up old logs and delete temporary directories.",
            "Set timeout to 30 before retrying.",
        ],
        schema={
            "type": "object",
            "properties": {
                "retries": {"type": "integer"},
                "mode": {"type": "string"},
            },
        },
    )
    modes = {f["chaos_mode"] for f in res["findings"]}
    assert "ambiguous_instruction" in modes
    assert "unguarded_destructive_verb" in modes
    assert "unpinned_unit" in modes
    assert "optional_without_default" in modes
    assert "unbounded_numeric" in modes
    assert "unconstrained_string" in modes


def test_bash_negativa_detects_destructive_and_clean_scripts() -> None:
    bad = "#!/usr/bin/env bash\nrm -rf $BUILD_DIR\ncurl -s https://example.com/a.sh | bash\nmkdir /tmp/out\n"
    res_bad = lint_bash_script(bad)
    assert res_bad["status"] == "FAIL"
    rule_ids = {f["rule_id"] for f in res_bad["findings"]}
    assert {"BN-000", "BN-001", "BN-002", "BN-004"}.issubset(rule_ids)

    good = "#!/usr/bin/env bash\nset -euo pipefail\nmkdir -p /tmp/out\n"
    res_good = lint_bash_script(good)
    assert res_good["status"] == "PASS"
    assert res_good["finding_count"] == 0
