#!/usr/bin/env bash
# Right-hand close-ups in the review viewer (coordinator, 2026-12-11): idle, walk, attack at contact, death start, each
# from the front, the side and below, at 48 fps frame times. Out: review/grip/closeups/*.png and
# review/grip/closeups_sheet.png. Usage: scripts/hand_closeups.sh [tier] [dist m]
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
t=${1:-dv_a}; dist=${2:-0.55}
specs=$("$G" "$here/scripts/hand_cams.py" "$here/export/rob_devil.glb" "$dist" Standing:0:idle Walking:0.3125:walk \
  AttackMelee:0.4583:attack_contact Death:0.0833:death_start 2>/dev/null)
sha=$(python3 -c "import json;m=json.load(open('$here/review/viewer/manifest.json'));print(next(x['sha256'] for x in m['models'] if x['id']=='$t'))")
hash=$(python3 -c "import json,urllib.parse;print(urllib.parse.quote(json.dumps({'clip':'Standing','model_sha256':'$sha'})))")
out=$here/review/grip/closeups; mkdir -p "$out"
timeout 600 node $repo/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs \
  "http://127.0.0.1:8912/level_generation/creatures/rob_devil_claude/review/viewer/#$hash" "$out" $specs
python3 "$here/scripts/closeup_sheet.py" "$out" "$here/review/grip/closeups_sheet.png"
