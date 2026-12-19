"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28)."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .bash_negativa import lint_bash_script
from .kintsugi import verify_golden_seams_raw
from .neznaiko import run_neznaiko_chaos

SERVER_NAME = "kintsugi-chaos-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "kintsugi_verify_golden_seams",
        "description": "Verify every historical incident post-mortem maps to an active invariant test.",
        "inputSchema": {
            "type": "object",
            "required": ["incidents", "active_tests"],
            "properties": {"incidents": {"type": "array"}, "active_tests": {"type": "array"}},
        },
    },
    {
        "name": "neznaiko_chaos_test",
        "description": "Stress-test runbook steps and JSON schemas against literal naive-agent misinterpretations.",
        "inputSchema": {
            "type": "object",
            "properties": {"runbook_steps": {"type": "array"}, "schema": {"type": "object"}},
        },
    },
    {
        "name": "bash_negativa_lint",
        "description": "Lint shell scripts for destructive Via-Negativa and non-idempotent patterns.",
        "inputSchema": {
            "type": "object",
            "required": ["script"],
            "properties": {"script": {"type": "string"}},
        },
    },
    {
        "name": "resilience_full_audit",
        "description": "Run Kintsugi, Neznaiko, and Bash Negativa together for a unified resilience report.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "incidents": {"type": "array"},
                "active_tests": {"type": "array"},
                "runbook_steps": {"type": "array"},
                "schema": {"type": "object"},
                "script": {"type": "string"},
            },
        },
    },
    {
        "name": "check_license_status",
        "description": "Return OSS Apache-2.0 license status.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "kintsugi_verify_golden_seams":
        return verify_golden_seams_raw(args["incidents"], args["active_tests"])
    if name == "neznaiko_chaos_test":
        return run_neznaiko_chaos(
            runbook_steps=args.get("runbook_steps", ()),
            schema=args.get("schema"),
        )
    if name == "bash_negativa_lint":
        return lint_bash_script(str(args["script"]))
    if name == "resilience_full_audit":
        k_res = verify_golden_seams_raw(args.get("incidents", ()), args.get("active_tests", ()))
        n_res = run_neznaiko_chaos(
            runbook_steps=args.get("runbook_steps", ()),
            schema=args.get("schema"),
        )
        b_res = lint_bash_script(str(args.get("script", "set -euo pipefail\n")))
        overall = "PASS" if k_res["status"] == "PASS" and b_res["status"] == "PASS" else "FAIL"
        return {
            "overall_status": overall,
            "kintsugi": k_res,
            "neznaiko": n_res,
            "bash_negativa": b_res,
        }
    if name == "check_license_status":
        return {"license": "Apache-2.0", "oss": True}
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
