#!/usr/bin/env bash
# Hand close-ups in the review viewer at 48 fps frame times, front / side / top. Out: review/hands/<set>/*.png and
# review/hands/<set>_sheet.png. Usage: scripts/hand_shots.sh <set name> <dist m> <clip:t:tag:side> ...
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
set_=$1; dist=$2; shift 2
glb=$(python3 -c "import json;m=json.load(open('$here/review/viewer/manifest.json'));print(m['models'][0]['url'] if 'url' in m['models'][0] else '')")
specs=$("$G" "$here/scripts/hand_cams.py" "$here/export/rob_executioner.glb" "$dist" "$@" 2>/dev/null)
sha=$(python3 -c "import json;m=json.load(open('$here/review/viewer/manifest.json'));print(m['models'][0]['sha256'])")
hash=$(python3 -c "import json,urllib.parse;print(urllib.parse.quote(json.dumps({'clip':'Standing','model_sha256':'$sha'})))")
out=$here/review/hands/$set_; mkdir -p "$out"
timeout 600 node $repo/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs \
  "http://127.0.0.1:8912/level_generation/creatures/rob_executioner_claude/review/viewer/#$hash" "$out" $specs
python3 "$here/scripts/closeup_sheet.py" "$out" "$here/review/hands/${set_}_sheet.png"
