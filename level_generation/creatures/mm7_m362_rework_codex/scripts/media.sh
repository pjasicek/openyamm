#!/usr/bin/env bash
set -eu
sha256sum -c review/gates/dense-source.sha256
python3 scripts/dense.py >review/gates/dense.log
python3 scripts/timing.py
# Keep Chrome's Unix socket path below sun_path's 108-byte limit, in the project.
export TMPDIR="/proc/$$/cwd/work/tmp"
export XDG_CACHE_HOME="$PWD/work/tmp/cache" CHROME_CONFIG_HOME="$PWD/work/tmp/config"
u=http://127.0.0.1:8912/level_generation/creatures/mm7_m362_rework_codex/review/viewer/
node ../claude_shared/check_viewer.mjs "${u}?t=0&role=walking#mm7_m362" 90 >review/gates/viewer.json
node scripts/capture.mjs stills
for mode in cycle-walk cycle-jog cycle-donor-walk cycle-donor-jog; do
    node scripts/capture.mjs "$mode"
done
