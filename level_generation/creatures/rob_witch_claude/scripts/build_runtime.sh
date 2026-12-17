#!/usr/bin/env bash
# Witch runtime GLB (copy of rob_archpriest_claude/scripts/build_runtime.sh without the wing keys): textured export ->
# MM9 EBORA clips with EVILSORCERER attacks (roles_wi.json; her right fist keeps the rest grip) -> death legs -> hand rests (hand_rest_wi.txt) ->
# arm separations (arm_separate_wi.txt) -> jitter gate -> prepare -> LOD1 keeping the atlas's chart borders
# (lod1_seam_loop.sh) -> shadow fix -> tier variants (baked_variants.py: tier B's own base colour) -> far LODs by the
# LOD playbook ladder (lod_repair_claude) -> floor -> tiny shadow parts -> the wand split into its attachment
# (tools/split_attachment.py, joint Wand) -> the wand's crystal glow (emission.py) -> winding. Never installs.
# Usage: TOKEN=<lease> scripts/build_runtime.sh <master blend> <tag>
# Env: LADDER=<repair.py --ladder spec> (default c0.2499/0.0999,c0.2499/0.1249)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; S="$repo/level_generation/creatures/claude_shared"
blend="$1"; tag="$2"; W="$here/work"; X="$here/export"; mkdir -p "$X"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
"$here/scripts/B.sh" export_wi.py "$blend" "$W/wi_tex_$tag.glb" "$here/scripts/tex_wi.json" | tail -1
Q "$G" "$here/scripts/clips_mm9.py" "$W/wi_tex_$tag.glb" "$W/wi_clips_$tag.glb" "$here/scripts/roles_wi.json" "$W/clips_$tag.json" | tail -1 | cut -c1-200
# die2 throws the legs up from 0.25 s: eased to straight from u 0.06 (v4: 0.22, legs still raised mid-fall)
Q "$G" "$here/scripts/death_legs.py" "$W/wi_clips_$tag.glb" "$W/wi_legs0_$tag.glb" 0.95 0.06 0.30 | tail -1
# die2's neck whips 19 -> 66 -> 24 deg as she lands: 13.1 % of the head surface bad in v3, 10.4 % softened
Q "$G" "$here/scripts/soften_joint.py" "$W/wi_legs0_$tag.glb" "$W/wi_legs_$tag.glb" --clip Death --joint "Bip01 Neck" \
  --window 0.5 0.85 --keep 0.45 | tail -1
# the corpse's skirt panels kept their standing cone round the boots: a Skirt joint flattens them in Death/Dead
# the panels follow the nearer thigh part of the way (0 at the top, 0.5 from mid-thigh to the knee, 0.4 at the hem; no
# calf): v5 had 26.5 % of the 272 pelvis-led panel triangles bad in the attacks (squash across the knee line)
Q "$G" "$here/scripts/panel_thigh.py" "$W/wi_legs_$tag.glb" "$W/wi_panel_$tag.glb" --peak 0.5 --hem 0.4 | tail -1
Q "$G" "$here/scripts/skirt_settle.py" "$W/wi_panel_$tag.glb" "$W/wi_skirt_$tag.glb" | tail -1
cur="$W/wi_skirt_$tag.glb"; k=0
for list in hand_rest_wi.txt:hand_rest.py arm_separate_wi.txt:arm_separate.py; do
  f="${list%%:*}"; tool="${list##*:}"
  [[ -f "$here/scripts/$f" ]] || continue
  while IFS= read -r line; do
    [[ -z "$line" || "$line" == \#* ]] && continue
    k=$((k + 1)); nxt="$W/wi_rest${k}_$tag.glb"
    eval "$G $here/scripts/$tool $cur $nxt $line" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" | tail -1 | cut -c1-200
    cur="$nxt"
  done < "$here/scripts/$f"
done
# wand fist (coordinator 2026-12-11: the handle deep in the palm, every finger curled round it; the validated gate
# rise_of_baa/scripts/grip_audit_gate.py): names mirrored so the wand hand (MM9's raw Bip01 L) is the right hand that
# fist_solve_rob.py and the gate read; the handle 3 cm behind the knuckles (v5: 1.5, index wrap 74 deg), fingers packed,
# then finger_topup.py curls a finger still under 112 deg further at its middle and tip joints (sink at most 0.35 cm).
# 2026-12-12 (v9, the user's "what is the finger"): the grafted hand is bound as a closed fist, so --place's palm
# clearance put the handle on the palm pads in front of the curled fingers and only the long middle finger looped round
# it, its tip standing up through the shaft. Now the handle goes 1.7 cm back into the fist's curl (--palm-shift=-1.7,
# the fingers' own curl centres sit there: scripts/fix_curl_centres.py), 2.2 cm behind the knuckles, and the fingers may
# open up to 30 deg from the bound fist (--open 30) to close round it
Q "$G" "$here/scripts/mirror_names.py" "$cur" "$W/wi_fistin_$tag.glb" | tail -1
Q "$G" "$repo/level_generation/creatures/rise_of_baa/scripts/fist_solve_rob.py" "$W/wi_fistin_$tag.glb" \
  "$W/wand_prop_ref.glb" "$W/wi_fistb_$tag.glb" --socket Wand --side R --radius 0.0073 --grip=-0.046,0.07 --place --centre \
  --wrap --pack --channel-back 2.2 --open 30 --palm-shift=-1.7 | grep -E "PLACE|skin clearance|WROTE" | cut -c1-200
Q "$G" "$here/scripts/finger_topup.py" "$W/wi_fistb_$tag.glb" "$W/wand_prop_ref.glb" "$W/wi_fistt_$tag.glb" --socket Wand \
  --radius 0.0073 --max-sink 0.35 --share=0,0.55,0.45 | grep "TOPUP WROTE" | cut -c1-300
# the thumb closed over the handle (v6 close-ups: fist_solve_rob.py rested the thumb's base on the index knuckle and left
# it straight out, 3-6 cm off the handle axis, while the gate's contact test passed): its distal lies on the fingers'
# backs or the handle, the tip over the index's middle phalanx
Q "$G" "$here/scripts/thumb_close.py" "$W/wi_fistt_$tag.glb" "$W/wand_prop_ref.glb" "$W/wi_fistc_$tag.glb" --socket Wand \
  --radius 0.0073 | grep -E "AFTER|WROTE" | cut -c1-300
Q "$G" "$here/scripts/mirror_names.py" "$W/wi_fistc_$tag.glb" "$W/wi_fist_$tag.glb" | tail -1
# the thumb web's weights smoothed (a web vertex 0.40 Thumb2 + 0.38 Thumb1 beside vertices 0.75 on the hand made a skin
# spike from the thenar in the palm close-ups; its worst triangle stretched 3.6x at the fist, 2.3x after)
Q "$G" "$here/scripts/web_smooth.py" "$W/wi_fist_$tag.glb" "$W/wi_fistw_$tag.glb" --side L | tail -1
mv "$W/wi_fistw_$tag.glb" "$W/wi_fist_$tag.glb"
Q "$G" "$here/scripts/palm_sockets.py" "$W/wi_fist_$tag.glb" "$W/wi_sock_$tag.glb" | tail -1
cur="$W/wi_sock_$tag.glb"
"$G" "$here/scripts/jitter_compare.py" "$W/wi_legs_$tag.glb" "$cur" Fidget,AttackRanged,AttackMelee,Death,Dead \
  "Bip01 L Hand,Bip01 R Hand,Bip01 L Forearm,Bip01 R Forearm" 2>&1 | grep -E "SPIKE|JITTER (PASS|FAIL)" || true
Q "$G" "$repo/tools/prepare_actor_glb.py" "$cur" "$X/rob_witch_lod0.glb" | tail -1
bash "$here/scripts/lod1_seam_loop.sh" "$X/rob_witch_lod0.glb" "$X/rob_witch_lods.glb" | grep -E "ROUND" || true
# a failed LOD1 build leaves the previous build's file: stop rather than ship stale LODs
[[ "$X/rob_witch_lods.glb" -nt "$X/rob_witch_lod0.glb" ]] || { echo "LOD1 FAILED: rob_witch_lods.glb not rebuilt"; exit 1; }
Q "$G" "$here/scripts/shrink_shadow_lods.py" "$X/rob_witch_lods.glb" "$X/rob_witch_lods_shadowfix.glb" Witch | tail -1
Q "$G" "$here/scripts/baked_variants.py" "$X/rob_witch_lods_shadowfix.glb" "$W/tiers_$tag.glb" "$here/scripts/variants_wi.json" | tail -1
run="rob_witch_${tag}_$(date +%Y%m%d_%H%M%S)"; lr="$repo/level_generation/creatures/lod_repair_claude"
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  python3 "$lr/scripts/repair.py" --source "$W/tiers_$tag.glb" --ladder "${LADDER:-c0.2499/0.0999,c0.2499/0.1249}" \
  rob_witch 2>&1 | grep -E "RESULT|rob_witch c|rob_witch r")
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/rob_witch/result.json")
echo "LADDER $run $step"
cp "$lr/work/$run/rob_witch/$step.glb" "$W/ladder_$tag.glb"
Q "$G" "$S/floor/floor_fix.py" "$W/ladder_$tag.glb" "$W/floor_$tag.glb" $(cat "$here/scripts/floor_ops.txt") --ground-death Death Dead | tail -2 | cut -c1-200
# Death's first 0.2 s: she sits back faster than the thighs fold and the panels' hem went 13.9 cm under the floor (v7):
# the Skirt joint swings them forward about the pelvis just enough (31 deg at most) to keep them at -0.5 cm
Q "$G" "$here/scripts/skirt_floor.py" "$W/floor_$tag.glb" "$W/floorsk_$tag.glb" --clips Death | tail -1
mv "$W/floorsk_$tag.glb" "$W/floor_$tag.glb"
Q "$G" "$here/scripts/shadow_tiny_parts.py" "$W/floor_$tag.glb" "$W/floor_$tag.glb" | tail -1
Q "$G" "$repo/tools/split_attachment.py" "$W/floor_$tag.glb" --joint Wand --body "$X/rob_witch.glb" --attachment "$W/wand_$tag.glb" | tail -1
Q "$G" "$S/emission.py" "$W/wand_$tag.glb" "$X/rob_witch_wand.glb" --material WitchWand --mask "$here/textures/wand_glow.png" \
  --color "1.0,0.82,0.55" --strength 2.0 --pulse 0.25,0.9 | tail -1
for f in rob_witch.glb rob_witch_wand.glb; do
  Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$X/$f" | tail -1
done
ls -la "$X/rob_witch.glb" "$X/rob_witch_wand.glb"
