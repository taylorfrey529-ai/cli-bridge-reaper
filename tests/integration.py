#!/usr/bin/env python3
"""Live REAPER 7.79 integration proof for the persistent bridge."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "bin" / "reaper-cli"
BOOTSTRAP = ROOT / "bin" / "reaper-cli-bootstrap"
PROOF = ROOT / "proof" / "REAPER-CLI-BRIDGE-PROOF.json"


def run_json(*args: str) -> dict:
    cp = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if not cp.stdout.strip():
        raise RuntimeError(cp.stderr.strip() or f"no JSON from {' '.join(args)}")
    data = json.loads(cp.stdout)
    if not data.get("ok"):
        raise RuntimeError(json.dumps(data, sort_keys=True))
    return data


def main() -> int:
    bootstrap = run_json(str(BOOTSTRAP))
    status_a = run_json(str(CLI), "--compact", "status")
    status_b = run_json(str(CLI), "--compact", "status")

    session_ids = {bootstrap["resident_session_id"], status_a["session_id"], status_b["session_id"]}
    reaper_pids = {bootstrap["resident_reaper_pid"], status_a["reaper_pid"], status_b["reaper_pid"]}
    if len(session_ids) != 1:
        raise RuntimeError("session identity changed across repeated CLI calls")
    if len(reaper_pids) != 1:
        raise RuntimeError("REAPER process identity changed across repeated CLI calls")

    original_cursor = float(status_a["cursor"])
    target = 1.234
    try:
        run_json(str(CLI), "--compact", "cursor", "set", f"{target:.3f}")
        get_result = run_json(str(CLI), "--compact", "cursor", "get")
        observed = float(get_result["cursor"])
        if abs(observed - target) > 1e-6:
            raise RuntimeError(f"cursor mismatch: expected {target}, got {observed}")
    finally:
        run_json(str(CLI), "--compact", "cursor", "set", repr(original_cursor))

    expected_root = str(ROOT.resolve())
    if status_a.get("bridge_root") != expected_root or status_b.get("bridge_root") != expected_root:
        raise RuntimeError("bridge root moved away from repository checkout")
    expected_runtime = str((ROOT / ".runtime").resolve())
    if status_a.get("runtime_root") != expected_runtime or status_b.get("runtime_root") != expected_runtime:
        raise RuntimeError("runtime root moved away from repository checkout")

    proof = {
        "ok": True,
        "tested_at_unix": time.time(),
        "app_version": status_a["app_version"],
        "project": status_a["project"],
        "resident_session_id": status_a["session_id"],
        "resident_reaper_pid": status_a["reaper_pid"],
        "repeat_status_same_session": True,
        "repeat_status_same_reaper_pid": True,
        "cursor_test_seconds": target,
        "cursor_test_observed": observed,
        "cursor_restored_to": original_cursor,
        "track_count": status_a["track_count"],
        "bootstrap_mode": bootstrap["bootstrap"],
        "launch_transport": bootstrap["launch_transport"],
        "loader_script": bootstrap["loader_script"],
        "bridge_root": status_a["bridge_root"],
        "runtime_root": status_a["runtime_root"],
    }
    PROOF.write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(proof, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
