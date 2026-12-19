"""Quickstart example for kintsugi-chaos."""

from kintsugi_chaos import (
    IncidentRecord,
    lint_bash_script,
    run_neznaiko_chaos,
    verify_golden_seams,
)

seams = verify_golden_seams(
    incidents=[IncidentRecord("INC-001", "missing null check", "test_null_guard")],
    active_tests=["test_null_guard"],
)
assert seams["status"] == "PASS"

chaos = run_neznaiko_chaos(runbook_steps=["Check health endpoint", "Restart service if unhealthy"])
assert isinstance(chaos, dict)

bash_res = lint_bash_script("#!/usr/bin/env bash\nset -euo pipefail\necho ok\n")
assert bash_res["status"] == "PASS"
print("kintsugi-chaos quickstart OK:", seams["status"])
