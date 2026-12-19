"""Zero-dependency Kintsugi + Project Neznaiko + Bash Negativa resilience suite."""

from __future__ import annotations

from .bash_negativa import lint_bash_script
from .kintsugi import IncidentRecord, verify_golden_seams, verify_golden_seams_raw
from .neznaiko import run_neznaiko_chaos

__all__ = [
    "IncidentRecord",
    "lint_bash_script",
    "run_neznaiko_chaos",
    "verify_golden_seams",
    "verify_golden_seams_raw",
]
__version__ = "1.0.2"
