"""Fuzz tests for empty/malformed inputs and MCP 4 MiB guard."""
from __future__ import annotations

import io

from kintsugi_chaos_neznaiko_resilience import (
    lint_bash_script,
    run_neznaiko_chaos,
    verify_golden_seams,
)
from kintsugi_chaos_neznaiko_resilience.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_kintsugi_empty_inputs() -> None:
    res = verify_golden_seams((), ())
    assert res["status"] == "PASS"
    assert res["coverage_pct"] == 100.0


def test_fuzz_neznaiko_empty_and_non_object_schema() -> None:
    res = run_neznaiko_chaos(runbook_steps=(), schema={"properties": {"x": "not-a-dict"}})
    assert res["status"] == "PASS"


def test_fuzz_bash_negativa_empty_script() -> None:
    res = lint_bash_script("")
    assert res["status"] == "PASS"
    assert res["finding_count"] == 0


def test_fuzz_mcp_4mib_guard_and_bad_json() -> None:
    oversized = "{" + ("z" * (MAX_STDIN_LINE_BYTES + 10)) + "}\n"
    stdin = io.StringIO(oversized + "{broken-json\n")
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)
    lines = stdout.getvalue().strip().splitlines()
    assert len(lines) == 2
    assert "4 MiB guard" in lines[0]
    assert "-32700" in lines[1]
