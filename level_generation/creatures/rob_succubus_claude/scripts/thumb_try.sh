#!/usr/bin/env bash
# thumb_try.sh <project> <solved mirrored glb (fist + topup)> <prop ref glb> <socket> <export body> <export prop> <node>
#              <viewer model id> <name> [thumb_close args...]
# Quick check of a thumb change without a rebuild: thumb_close.py on the solved fist, its thumb rotations copied into
# the gate's mirrored export copy (gate) and into the viewer GLB (close-ups, review/grip_eye/<name>/).
set -uo pipefail
P=$1; IN=$2; REF=$3; SOCK=$4; BODY=$5; PROP=$6; NODE=$7; MID=$8; name=$9; shift 9
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G=$R/claude_shared/gltf_venv/bin/python; S=$R/rob_succubus_claude/scripts; O=$P/work/probe
TJ='Bip01 R Thumb1,Bip01 R Thumb2,Bip01 R Thumb3'
"$G" $S/thumb_close.py "$IN" "$REF" "$O/thumb_$name.glb" --socket "$SOCK" --radius 0.0073 "$@" 2>&1 | grep -E "BEFORE|AFTER" | cut -c1-400
"$G" $S/mirror_names.py "$BODY" "$O/body_mir_$name.glb" | tail -1
"$G" $S/copy_joint_rot.py "$O/thumb_$name.glb" "$O/body_mir_$name.glb" "$O/body_mir_$name.glb" --joints "$TJ" | tail -1
"$G" $R/rise_of_baa/scripts/grip_audit_gate.py "$O/body_mir_$name.glb" --side R --prop "$PROP" --node "$NODE" 2>&1 \
  | grep -E "^(Standing|AttackMelee|AttackRanged|Death) |GRIPAUDIT" | cut -c1-230
"$G" $S/copy_joint_rot.py "$O/thumb_$name.glb" "$P/review/viewer/$MID.glb" "$O/viewer_$name.glb" --joints "$TJ" \
  --map 'Bip01 R :Bip01 L ' | tail -1
"$G" $S/gripcheck_viewer.py "$P/review/viewer" "$O/viewer_$name.glb" "$P/review/viewer_grip" "${MID}_$name" | tail -1
"$G" $S/hand_shots.py "$P/review/viewer_grip" "${MID}_$name" "$P/review/grip_eye/$name" "$name (free arm hidden)" \
  idle:Standing:0 melee:AttackMelee:0.72 --views palm,back,radial,below --dist 0.30 2>&1 | tail -1
