# Lead review of stage 4: colours in the real game (Claude, 2026-12-19)

Installed and checked in the game: shape, stern face, wings, folds, Attack with power at hand and staff head, death, far levels, heights, gait, validation and the sorcerer's regression cases are good. The head turn is bound as ±40° yaw, −8° to +18° pitch (I looked at it: the beard settles into the collar).
**Clips, weights, UVs, names, sockets, robe shape and the LOD chain are frozen.** Only texture values change, and the one small mesh point 5. Pictures: `review/ingame/before/01-close.png` (old) and `review/ingame/after/01-close.png` (yours), enlarged `after/zoom_A|B|C.png`, `after_look/zoom_C.png`. Numbers: `review/ingame/after/luma.txt` from `review/inputs/luma_new.py after` (boxes fit your body).

## What the game shows

The game's morning light is cool and takes saturation out of everything warm. Saturation below is (max−min)/max of the measured crop.

1. **Gold is pale straw, and the staff's claw looks like carved wood.** Bracer A [188,153,93] 0.50, belt [177,149,97] 0.45, claw B [104,85,52] 0.50. Target for bracers, rosettes, necklace, wing rims, brocade leaves and claw: saturation **0.62–0.72**, hue 36–42°, luma A and B 125–150 for bracer and belt, claw A 120–145. Warm antique gold: deeper amber in the
   recesses, light edges, painted soft highlights. The claw must read as **metal**: smoother than wood, fewer fine lengthwise lines, a clear light edge on each prong, dark gap between them. Metallic stays 0, not lemon, not orange.
2. **Skin is grey.** Cheek A [177,139,121] 0.32, C [142,113,99] 0.30. Target **0.40–0.46**, hue 18–23°, luma A 138–150, C 112–124. Neck, ears and hands with it; the hands stay within 10 % of the face in the same light. No red cheeks, no orange.
3. **Hair and beard are ash brown.** Dark warm brown as 06, saturation 0.38–0.48, hue 22–30°, luma B 45–55; strands stay. Brows darker than the hair.
4. **Shaft** 0.50: golden brown, saturation 0.58–0.66, clearly darker and browner than the gold claw. Shoes and belt strap a little warmer in the same way.
5. **Collar corners:** at both front corners a thin dark needle sticks out over the robe beside the necklace (`s4/head_06.png`, `after_look/zoom_C.png`). It is the corner you stretched when you refitted the collar's foot. Let the corner end on the necklace, folded under; no spike, in every level and in all ten clips.
6. **Robe:** C is very good, slightly too blue in the light: hue 3–5° towards red. A and B stay exactly as they are.

Far levels get the same changes: mean colour per region within 3 % of LOD0.

## How

For this round you may **reinstall exactly two files yourself** and look at them in the game: `mm6_sor1.glb` and `mm6_sor1_staff_astra.glb`. Nothing else outside the project folder: no `actors.yml`, no other model, never the old `mm6_sor1_staff.glb` (Xeen and Rise of Baa use it).

    tools/heavy.sh 8 python3 tools/install_model.py <P>/export/mm6_sor1_astra.glb --world mm6 --name mm6_sor1.glb
    tools/heavy.sh 8 python3 tools/install_model.py <P>/export/mm6_sor1_staff_astra.glb --world mm6 --name mm6_sor1_staff_astra.glb
    python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_sor1_astra after2 --world mm6 --ids 631,632,633     (also: after2_look --look, lod2b --lod 2, lod3b --lod 3)

Iterate until the numbers are met in the game picture, then judge by eye: head, hand with bracer, belt and staff head of all three tiers, cropped and enlarged 4× beside the old model. Same boxes each time (`luma_new.py <run>`); move a box only if it lies on an edge, and say so.
Stop after at most five installs and tell me what is left. No Meshy. Leave the last accepted export installed and give the sha256 of both exports and both `assets_source` files.

Deliver `review/s4b/`: before / after / after2 crops per tier; heads at 1254 px; far levels; re-run pose, hem, LOD and winding gates for point 5; `review/STAGE4B_REPORT.md` with targets and measured values. Stop.
