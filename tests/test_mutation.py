"""Mutation-style sensitivity tests for Kintsugi, Neznaiko, and Bash Negativa."""
from __future__ import annotations

from kintsugi_chaos_neznaiko_resilience import (
    IncidentRecord,
    lint_bash_script,
    run_neznaiko_chaos,
    verify_golden_seams,
)


def test_mutation_removing_active_test_unseals_seam() -> None:
    inc = (IncidentRecord(incident_id="INC-9", root_cause="OOM", invariant_test_id="test_oom"),)
    assert verify_golden_seams(inc, ["test_oom"])["status"] == "PASS"
    assert verify_golden_seams(inc, [])["status"] == "FAIL"


def test_mutation_removing_strict_header_triggers_bn000() -> None:
    with_strict = "set -euo pipefail\necho ok\n"
    without_strict = "echo ok\n"
    assert lint_bash_script(with_strict)["status"] == "PASS"
    assert lint_bash_script(without_strict)["status"] == "FAIL"


def test_mutation_adding_unit_suffix_clears_unpinned_unit() -> None:
    unpinned = run_neznaiko_chaos(runbook_steps=["Set timeout to 10."])
    pinned = run_neznaiko_chaos(runbook_steps=["Set timeout to 10s."])
    assert any(f["chaos_mode"] == "unpinned_unit" for f in unpinned["findings"])
    assert not any(f["chaos_mode"] == "unpinned_unit" for f in pinned["findings"])
