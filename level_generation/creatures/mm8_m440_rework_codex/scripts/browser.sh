#!/usr/bin/env bash
# Run in the same heavy slot as the validation, one browser at a time.
set -eu
project="$(cd "$(dirname "$0")/.." && pwd)"
python3 - "$project/review/metrics/texture.json" <<'PYTHON'
import sys,json
assert json.load(open(sys.argv[1]))[0]['materials'][0]['atlas_pct']>=55, 'Near atlas below the review target'
from pathlib import Path
g=Path(sys.argv[1]).parents[1]/'gates/gates.json'
assert json.loads(g.read_text())['status']=='PASS', 'See the shared gate findings before re-rendering movies'
PYTHON
cd "$project/work"
export TMPDIR="/proc/$$/cwd/tmp"
node "$project/../claude_shared/check_viewer.mjs" 'http://127.0.0.1:8912/level_generation/creatures/mm8_m440_rework_codex/review/viewer/' 80 > "$project/review/metrics/viewer-check.json"
node "$project/scripts/captures.mjs" > "$project/work/captures.log"
node "$project/scripts/captures.mjs" movie > "$project/work/movies.log"
