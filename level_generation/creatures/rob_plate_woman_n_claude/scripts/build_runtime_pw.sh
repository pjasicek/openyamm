#!/usr/bin/env bash
# Plate woman runtime GLB of one tier (after rob_witch_claude/scripts/build_runtime.sh): textured tier export ->
# MM9 EBORA clips + the retargeted sword attack (roles_pw.json) -> death legs -> neck softening in Death -> the swing's
# trunk twist soft-limited -> tassets
# copying the body under them (B, C: tasset_follow.py) -> skirt settle (A's tasset skirt) -> sword seat, carry and fist
# (sword_seat.py, sword_carry.py, fist_solve_rob.py on grip names, the sword placed in the palm channel) -> the corpse's
# sword laid on the floor (sword_carry.py --mode lay) -> hand rests
# (hand_rest_pw.txt) -> jitter gate -> prepare -> build_tail_pw.sh: LOD1 keeping the chart borders -> shadow fix -> far
# LODs by the ladder -> floor -> tiny shadow parts -> the sword split into its attachment -> winding.
# The LOD ladder (the heavy step) runs through rise_of_baa/scripts/heavyslot.sh 16; the rest is light. Never installs.
# Usage: TOKEN=<lease> scripts/build_runtime_pw.sh <uv/master blend> <tier a|b|c> <tag>
# Env: LADDER=<repair.py --ladder spec> (default c0.2499/0.0999,c0.2499/0.1249); SPAN=<s0,s1> (required, see below);
#      TILT (deg, 0), GRIP=<s0,s1> about the handle centre (-0.075,0.075), GRIPAT (0.7), RADIUS=<m> (0.0165),
#      WRAP (deg, 120), CLAMP=<m> [CLAMPY=<m>] (handle knobs pulled in), ELEV/INWARD (the carry, deg),
#      STOP_AFTER=fist (a quick review build), TASSET (tasset_follow.py args). Tier values: scripts/tiers_pw.env
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; S="$repo/level_generation/creatures/claude_shared"
blend="$1"; t="$2"; tag="$3"; W="$here/work"; X="$here/export"; mkdir -p "$X"
T=$(echo "$t" | tr a-z A-Z)
name=rob_plate_woman; [[ "$t" != a ]] && name=rob_plate_woman_$t
p="pw${t}"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
cfg="$here/scripts/tex_pw_$t.json"; [[ -f "$cfg" ]] || cfg=""
flock "$W/lod1_loop.lock" "$here/scripts/B.sh" export_pw.py "$blend" "$W/${p}_tex_$tag.glb" "$T" $cfg | grep -E "EXPORTED|TIER|HEADMAT" | cut -c1-200
# the body charts repacked without the head set's empty places (repack_pw.py plan/textures, once; apply here)
if [[ -f "$W/repack_$t.npz" ]]; then
  python3 "$here/scripts/repack_pw.py" apply "$t" "$W/${p}_tex_$tag.glb" "$W/${p}_tex_$tag.glb" 2>&1 | grep -E "REPACK|Error"
fi
# tier C: A's body neck top (ragged where A's head was split off) tucked inside the closed helm's own neck column
# (neck_tuck_c.py; v7's "torn pieces" at the back of the neck)
if [[ "$t" == c ]]; then
  python3 "$here/scripts/neck_tuck_c.py" "$W/${p}_tex_$tag.glb" "$W/${p}_tex_$tag.glb" --zlo 0.73 --zhi 0.775 \
    --report "$W/necktuck_c_$tag.json" 2>&1 | grep -E "NECKTUCK|Error" | cut -c1-200
fi
Q "$G" "$here/scripts/clips_mm9.py" "$W/${p}_tex_$tag.glb" "$W/${p}_clips_$tag.glb" "$here/scripts/roles_pw.json" "$W/clips_${t}_$tag.json" | tail -1 | cut -c1-200
Q "$G" "$here/scripts/death_legs.py" "$W/${p}_clips_$tag.glb" "$W/${p}_legs0_$tag.glb" 0.95 0.06 0.30 | tail -1
Q "$G" "$here/scripts/soften_joint.py" "$W/${p}_legs0_$tag.glb" "$W/${p}_legs_$tag.glb" --clip Death --joint "Bip01 Neck" \
  --window 0.5 0.85 --keep 0.45 | tail -1
cur="$W/${p}_legs_$tag.glb"
# the swing's trunk twist soft-limited (playbook ~45 deg; spine_twist_limit.py: 61 -> 44 deg, C's spine region in the
# attack 14.4 -> 12.1 % bad)
python3 "$here/scripts/spine_twist_limit.py" "$cur" "$W/${p}_twist_$tag.glb" --free 25 --max 45 | grep -E "TWIST|Error"
cur="$W/${p}_twist_$tag.glb"
# tassets that copy the hips and thighs under them (tasset_follow.py; TASSET = its args per tier, unset: kept as rigged)
if [[ -n "${TASSET:-}" ]]; then
  eval "python3 $here/scripts/tasset_follow.py $cur $W/${p}_tasset_$tag.glb $t $TASSET" 2>&1 | grep -E "TASSETS|Error"
  cur="$W/${p}_tasset_$tag.glb"
fi
if [[ "$t" == a ]]; then
  Q "$G" "$here/scripts/skirt_settle.py" "$cur" "$W/${p}_skirt_$tag.glb" | tail -1; cur="$W/${p}_skirt_$tag.glb"
fi
# the sword seated as a sword is held (sword_seat.py: handle along the knuckle line, blade width along the fingers,
# the Sword joint re-origined at the handle centre), then the fist (fist_solve_rob.py on grip names: grip_names.py
# mirrors L/R and hides EBORA's empty Finger joints), tuned on tier A by scripts/fist_try_pw.sh to pass
# rise_of_baa/scripts/grip_audit_gate.py (trials t5, b1, c7 in work/fist/). SPAN = the handle along the
# sword's axis from its old socket (read on sword_plot.py's sheet, written by this script when SPAN is unset).
if [[ -z "${SPAN:-}" ]]; then
  python3 "$here/scripts/sword_ref.py" "$cur" Sword "$W/${p}_swordref0_$tag.glb" | head -1
  python3 "$here/scripts/sword_plot.py" "$W/${p}_swordref0_$tag.glb" "$here/review/sword_${t}_profile.png"
  echo "SPAN unset: read review/sword_${t}_profile.png, rerun with SPAN=s0,s1"; exit 3
fi
python3 "$here/scripts/sword_seat.py" "$cur" "$W/${p}_seat_$tag.glb" --span="$SPAN" --tilt-h "${TILT:-0}" \
  ${CLAMP:+--clamp "$CLAMP" --clamp-y "${CLAMPY:-0.062}"} | grep -E "SEAT|ROLL|CLAMP"
cur="$W/${p}_seat_$tag.glb"
# how she carries it outside the swing (sword_carry.py --mode carry: blade forward and up from the hip, as Maestro's
# stand; the corpse's lay follows after the fist)
python3 "$here/scripts/sword_carry.py" "$cur" "$W/${p}_carry_$tag.glb" --mode carry --elev "${ELEV:-40}" \
  --inward "${INWARD:-20}" | grep -E "CARRY|WROTE|Error"
cur="$W/${p}_carry_$tag.glb"
python3 "$here/scripts/sword_ref.py" "$cur" Sword "$W/${p}_swordref_$tag.glb" | head -1
python3 "$here/scripts/grip_names.py" "$cur" "$W/${p}_fistin_$tag.glb" --to-grip | tail -1
Q "$G" "$repo/level_generation/creatures/rise_of_baa/scripts/fist_solve_rob.py" "$W/${p}_fistin_$tag.glb" \
  "$W/${p}_swordref_$tag.glb" "$W/${p}_fistb_$tag.glb" --socket Sword --side R --radius "${RADIUS:-0.0165}" \
  --grip="${GRIP:--0.075,0.075}" --grip-at "${GRIPAT:-0.7}" --near 0.08 --place --centre --wrap --wrap-target "${WRAP:-120}" \
  | grep -E "PLACE|skin clearance|WROTE|Error|error" | cut -c1-200
python3 "$here/scripts/grip_names.py" "$W/${p}_fistb_$tag.glb" "$W/${p}_fist_$tag.glb" --back | tail -1
cur="$W/${p}_fist_$tag.glb"
# the corpse lays the seated sword on the floor (sword_carry.py --mode lay; Death goes from the carry to it)
python3 "$here/scripts/sword_carry.py" "$cur" "$W/${p}_lay_$tag.glb" --mode lay | grep -E "LAY|Error"
cur="$W/${p}_lay_$tag.glb"
# hands kept outside the hips, skirt and trunk (hand_rest_pw.txt lines: a push out from the trunk axis, the hand's world
# rotation kept, so the carried sword keeps its direction; after the fist, which only sets the fingers)
k=0
for list in hand_rest_pw.txt:hand_rest.py arm_separate_pw.txt:arm_separate.py; do
  f="${list%%:*}"; tool="${list##*:}"
  [[ -f "$here/scripts/$f" ]] || continue
  while IFS= read -r line; do
    [[ -z "$line" || "$line" == \#* ]] && continue
    k=$((k + 1)); nxt="$W/${p}_rest${k}_$tag.glb"
    eval "$G $here/scripts/$tool $cur $nxt $line" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" | tail -1 | cut -c1-200
    cur="$nxt"
  done < "$here/scripts/$f"
done
[[ "${STOP_AFTER:-}" == fist ]] && { echo "STOP after the fist: $cur"; exit 0; }
"$G" "$here/scripts/jitter_compare.py" "$W/${p}_legs_$tag.glb" "$cur" Fidget,AttackMelee,Death,Dead \
  "Bip01 L Hand,Bip01 R Hand,Bip01 L Forearm,Bip01 R Forearm" 2>&1 | grep -E "SPIKE|JITTER (PASS|FAIL)" || true
Q "$G" "$repo/tools/prepare_actor_glb.py" "$cur" "$X/${name}_lod0.glb" | tail -1
# LOD1, shadow fix, ladder, floor, tiny shadow parts, sword split, winding (build_tail_pw.sh; also run alone to resume)
bash "$here/scripts/build_tail_pw.sh" "$t" "$tag"
