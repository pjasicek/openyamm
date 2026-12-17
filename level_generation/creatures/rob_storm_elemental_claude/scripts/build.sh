#!/usr/bin/env bash
# rob_storm_elemental (Rise of Baa storm elementals, T route) from the installed MM6 djinn mm6_djn (base chosen by the
# user 2026-12-10): tiers (skin, gems) -> tail -> the rest (bands, belt, earrings, beard) -> soft glow on the whirl
# tail's light strands (scripts/tail_glow_masks.py, one mask per LOD atlas; claude_shared/emission.py on the tier
# materials only) -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_storm_elemental_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
em=$repo/level_generation/creatures/claude_shared/emission.py
base=$repo/assets_source/worlds/mm6/models/mm6_djn.glb
b=$p/work/build
STRENGTH=${STRENGTH:-0.5}
mkdir -p "$b" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$b/1_tiers.glb" "$p/spec_storm_elemental.json"
python3 "$xt/add_region.py" "$b/1_tiers.glb" "$b/2_tail.glb" "$p/body_storm_tail.json"
python3 "$xt/add_region.py" "$b/2_tail.glb" "$b/3_rest.glb" "$p/body_storm_rest.json"
python3 "$p/scripts/tail_glow_masks.py" "$b/3_rest.glb" "$b/glow" --lo 0.2 --hi 0.5
colours=(--color rob_storm_elemental_a=0.02,0.55,0.70 --color rob_storm_elemental_b=0.15,0.60,0.65
         --color rob_storm_elemental_c=0.40,0.50,0.85)
python3 "$em" "$b/3_rest.glb" "$b/4_glow0.glb" --material Genie_A_rob_storm_elemental \
  --mask "$b/glow/tail_glow_tex0.png" "${colours[@]}" --strength "$STRENGTH" --pulse 0.2,2.5
python3 "$em" "$b/4_glow0.glb" "$b/4_glow2.glb" --material Genie_A_LOD2_rob_storm_elemental \
  --mask "$b/glow/tail_glow_tex4.png" "${colours[@]}" --strength "$STRENGTH" --pulse 0.2,2.5
python3 "$em" "$b/4_glow2.glb" "$p/export/rob_storm_elemental.glb" --material Genie_A_LOD3_rob_storm_elemental \
  --mask "$b/glow/tail_glow_tex8.png" "${colours[@]}" --strength "$STRENGTH" --pulse 0.2,2.5
python3 "$xt/preview_tiers.py" "$p/export/rob_storm_elemental.glb" "$b/preview.png" \
  rob_storm_elemental_a rob_storm_elemental_b rob_storm_elemental_c --mask
