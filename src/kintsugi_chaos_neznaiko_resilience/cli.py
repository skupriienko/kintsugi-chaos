"""Zero-dependency CLI for kintsugi-chaos-neznaiko-resilience."""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .bash_negativa import lint_bash_script
from .kintsugi import verify_golden_seams_raw
from .neznaiko import run_neznaiko_chaos


def _read_text(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    return Path(source).read_text(encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kintsugi-chaos-neznaiko-resilience",
        description="Kintsugi Golden Seams, Project Neznaiko chaos tester, and Bash Negativa linter.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_k = sub.add_parser("verify-seams", help="Verify Kintsugi post-mortem Golden Seams.")
    p_k.add_argument("input", help="JSON file or '-' for stdin.")

    p_n = sub.add_parser("neznaiko-chaos", help="Run Project Neznaiko naive-agent chaos checks.")
    p_n.add_argument("input", help="JSON file or '-' for stdin.")

    p_b = sub.add_parser("lint-bash", help="Lint a shell script with Bash Negativa.")
    p_b.add_argument("input", help="Shell script file or '-' for stdin.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    raw = _read_text(str(args.input))

    if args.command == "lint-bash":
        res = lint_bash_script(raw)
        print(json.dumps(res, indent=2))
        return 0 if res["status"] == "PASS" else 2

    data: Any = json.loads(raw)
    if not isinstance(data, dict):
        raise TypeError("JSON input must be an object.")

    if args.command == "verify-seams":
        res = verify_golden_seams_raw(data.get("incidents", ()), data.get("active_tests", ()))
        print(json.dumps(res, indent=2))
        return 0 if res["status"] == "PASS" else 2

    if args.command == "neznaiko-chaos":
        res = run_neznaiko_chaos(
            runbook_steps=data.get("runbook_steps", ()),
            schema=data.get("schema"),
        )
        print(json.dumps(res, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
