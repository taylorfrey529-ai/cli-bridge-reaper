#!/usr/bin/env python3
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
data = json.loads((root / "authority" / "SOURCE-MANIFEST.json").read_text())
assert data["schema"] == 1
assert data["product"]["version"] == "12.0.70"
assert data["components"]["asio_driver"]["version"] == "1.0.30"
assert data["runtime_status"] == "staged-not-installed"
assert len(data["drive_authority"]) >= 3
assert "taylorfrey529-ai/reaper-is-free" in data["github_precedent"]
print("manifest: PASS")
