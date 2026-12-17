#!/usr/bin/env bash
# grip_review.sh <project dir> <tag> <model id> <export body glb> <export prop glb> <prop node> <label>
# After a build (Witch, Succubus; 2026-12-11 coordinator: close-ups by eye plus the validated grip gate):
# 1. the grip gate on the exported body with the attachment placed on its joint (names mirrored: the gate reads the
#    holding hand as R; MM9's raw Bip01 L is her right), JSON into review/grip_audit/<tag>.json;
# 2. a grip viewer (free arm hidden, no frustum culling) from review/viewer/<model id>.glb, then textured close-ups:
#    palm, back, side (radial) and below at idle, walk, melee contact and cast, sheet in review/grip_eye/<tag>/.
set -uo pipefail
P=$1; tag=$2; mid=$3; body=$4; prop=$5; node=$6; label=$7
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G=$R/claude_shared/gltf_venv/bin/python; S=$R/rob_succubus_claude/scripts
mkdir -p "$P/review/grip_audit" "$P/review/grip_eye/$tag"
"$G" "$S/mirror_names.py" "$body" "$P/review/grip_audit/${tag}_mirrored.glb" | tail -1
"$G" "$R/rise_of_baa/scripts/grip_audit_gate.py" "$P/review/grip_audit/${tag}_mirrored.glb" --side R --prop "$prop" \
  --node "$node" --json "$P/review/grip_audit/$tag.json" > "$P/review/grip_audit/$tag.log" 2>&1
echo "GATE exit $? ($P/review/grip_audit/$tag.log)"; grep -E "^[A-Z][A-Za-z]+ +(PASS|FAIL)|GRIPAUDIT" "$P/review/grip_audit/$tag.log" | cut -c1-230
"$G" "$S/gripcheck_viewer.py" "$P/review/viewer" "$P/review/viewer/$mid.glb" "$P/review/viewer_grip" "${mid}g" | tail -1
"$G" "$S/hand_shots.py" "$P/review/viewer_grip" "${mid}g" "$P/review/grip_eye/$tag" "$label (free arm hidden)" \
  idle:Standing:0 walk:Walking:0.3 melee:AttackMelee:0.72 cast:AttackRanged:0.83 --views palm,back,radial,below \
  --dist 0.30 2>&1 | tail -2
