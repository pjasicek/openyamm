#!/usr/bin/env bash
# Crossbowman (lane L6b): xb_build.sh from the finger fixes on (work/l6b/build/clips_f1.glb already made), with its
# gates. Usage: xb_build_tail.sh <out glb>
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_crossbowman_claude
S=$R/level_generation/creatures/rise_of_baa/scripts
G=$R/level_generation/creatures/claude_shared/gltf_venv/bin/python
OUT=$1
W=$P/work/l6b/build
python3 "$P/scripts/xb_indexfix.py" "$W/clips_f1.glb" "$W/clips_f4.glb" --finger 4 \
  --frames Attack:0.3,Hit:0.333,Standing:2.0,Walking:0.533 | tail -7
python3 "$P/scripts/xb_indexfix.py" "$W/clips_f4.glb" "$OUT" --finger 3 \
  --frames Standing:1.233,Walking:0.6,Attack:0.0,Hit:0.5 | tail -7
set +e
"$G" "$S/grip_audit_gate.py" "$OUT" --side R --prop "$P/work/l6b/grip_proxy.glb" --node Bow \
  --axis-hint 0,1,0 --json "$W/grip_R.json" > "$W/grip_R.txt"
tail -1 "$W/grip_R.txt"
"$G" "$S/grip_audit_gate.py" "$OUT" --side L --prop "$P/work/l6b/tiller_proxy.glb" --node Bow \
  --clips Standing,Walking,Running,Attack,Hit --json "$W/grip_L.json" > "$W/grip_L.txt"
tail -6 "$W/grip_L.txt" | cut -c1-200
python3 "$P/scripts/xb_handclear.py" "$OUT" | tee "$W/handclear.txt" | tail -1
python3 "$P/scripts/xb_flips.py" "$OUT" | tail -1 | tee "$W/flips.txt"
echo "XB_BUILD_TAIL done $OUT"
