"""Integration tests for CLI and MCP 2026-07-28 server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from kintsugi_chaos.cli import main as cli_main
from kintsugi_chaos.mcp_server import PROTOCOL_VERSION, run_stdio_server


def test_integration_cli_subcommands(tmp_path: Path) -> None:
    seams_file = tmp_path / "seams.json"
    seams_file.write_text(
        json.dumps(
            {
                "incidents": [
                    {
                        "incident_id": "INC-1",
                        "root_cause": "Timeout",
                        "invariant_test_id": "test_timeout",
                    }
                ],
                "active_tests": ["test_timeout"],
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["verify-seams", str(seams_file)]) == 0

    script_file = tmp_path / "ok.sh"
    script_file.write_text(
        "#!/usr/bin/env bash\nset -euo pipefail\nmkdir -p /tmp/demo\n", encoding="utf-8"
    )
    assert cli_main(["lint-bash", str(script_file)]) == 0


def test_integration_mcp_protocol_and_tools() -> None:
    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "resilience_full_audit",
                "arguments": {
                    "incidents": [
                        {
                            "incident_id": "INC-1",
                            "root_cause": "Bug",
                            "invariant_test_id": "test_bug",
                        }
                    ],
                    "active_tests": ["test_bug"],
                    "runbook_steps": ["Check health with timeout 15s."],
                    "script": "set -euo pipefail\necho ok\n",
                },
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "check_license_status", "arguments": {}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)
    resps = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(resps) == 4
    assert resps[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(resps[1]["result"]["tools"]) == 5
    full_out = json.loads(resps[2]["result"]["content"][0]["text"])
    assert full_out["overall_status"] == "PASS"
