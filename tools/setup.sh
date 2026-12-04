#!/bin/bash
# One-time setup for a fresh clone: installs what git does not store.
# usage: bash tools/setup.sh   (run from the repo root)
set -e
cd "$(dirname "$0")/.."
# 1. Node packages for the map engine (shared: later episodes symlink node_modules to ep03's)
(cd ep03-russian-empire && npm install --no-save --no-package-lock \
  @fontsource/montserrat@5.3.0 @fontsource/oswald@5.3.0 commander@2.20.3 \
  d3-geo@3.1.2 topojson-client@3.1.0 world-atlas@2.0.2)
# Playwright + Chromium are pre-installed in Claude cloud sessions (require('playwright') works anywhere).
# 2. Python packages
pip install -q numpy pillow scipy
# 3. Sound-effect library (CC0, BigSoundBank): re-download every sound listed in sfx_lib/catalog.json
python3 -I - <<'EOF'
import json, os, subprocess
cat = json.load(open("sfx_lib/catalog.json"))
for sid in cat:
    f = f"sfx_lib/{sid}.mp3"
    if not os.path.exists(f):
        subprocess.run(["curl", "-sL", "-m", "60", "-o", f, f"https://bigsoundbank.com/UPLOAD/mp3/{sid}.mp3"])
print("sfx_lib:", len(cat), "sounds")
EOF
# Map tiles (NASA relief, Sentinel-2) download on demand into tiles/ and tiles_s2/ during rendering.
echo "setup done"
