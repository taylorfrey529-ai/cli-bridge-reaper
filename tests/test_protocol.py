#!/usr/bin/env python3
"""Small offline protocol checks; no REAPER process required."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "bin" / "reaper-cli"


def main() -> int:
    encoded = urllib.parse.quote("a b/c?d=e", safe="-._~")
    assert encoded == "a%20b%2Fc%3Fd%3De"

    help_run = subprocess.run([str(CLI), "--help"], text=True, stdout=subprocess.PIPE, check=False)
    assert help_run.returncode == 0
    assert "transport" in help_run.stdout
    assert "cursor" in help_run.stdout
    assert "project" in help_run.stdout

    print(json.dumps({"ok": True, "checks": ["percent-encoding", "cli-help"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
