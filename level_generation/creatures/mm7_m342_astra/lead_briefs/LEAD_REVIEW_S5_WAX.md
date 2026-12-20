# Lead review after install (m342), 2026-12-19: she reads as wax or clay

The user: "quality is fine, but isn't it looking like a lot of clay/wax?" This is also the complaint the old model was replaced for. Geometry, rig, clips, UVs, region mask,
ramps, bindings: all stay. This round is **textures only**, no Meshy (no credits).

## What the lead measured (`review/inputs/wax_probe.py`, output in `review/wax/`)

Skin pixels of the installed base colours, against the MM7 man (`mm7_m352`, accepted by the user) and the MM7 man 2 (`mm7_m362`):

| | body skin luma sd | head skin luma sd | head fine detail (luma minus 3 px blur) | normal map mean abs(xy-128) |
|---|---:|---:|---:|---:|
| m342 now | **5.3** (148-163) | 16.4 | **2.68** | 0.9 body, 1.2 head |
| m352 | 38.2 | 19.0 | 5.60 | 1.3 / 1.2 |
| m362 | 47.1 | 20.0 | 9.70 | 0.8 / 1.7 |

Her arms, shoulders, chest and neck are one flat colour; the face is airbrushed, with no darker creases around the brows, nose, mouth corners, jaw or neck and no pore-scale grain.
`review/wax/heads_compare.png` shows the three head maps side by side. In the game (`review/final/after_heads.png`, `review/s4/nine_candidate.png`) she looks smooth, even and
waxy, especially the bare shoulders and arms.

## Do

1. **Bake occlusion and cavity** in Blender (Cycles) from the frozen mesh in its rest pose, for both sets: ambient occlusion (distance 6-8 cm, enough samples to be noise-free)
   and a cavity/curvature map. Multiply them into the base colour, region by region: skin AO strength about 0.5 and cavity about 0.35; hair AO 0.6; cloth AO 0.4. Creases that must
   darken: inner eye corners and eyelid folds, sides of the nose and nostrils, mouth corners and under the lower lip, under the jaw and down the neck sides, ear folds, collarbone
   hollows, armpits, inside of the elbows, between the fingers and at the knuckles, under the bodice and sleeve edges where they meet the skin, under the hair at the scalp and nape.
   The occlusion goes into the **unchanged** (skin, chemise, metal) and the dyed regions alike, so the nine looks keep it (check that the ramp shader multiplies over a shaded base
   and does not flatten it again; if the ramps re-map luma, put the occlusion where it survives).
2. **Skin tone variation**, painted softly: warmer and slightly redder on the cheeks, nose tip, ears, knuckles, elbows and the tops of the shoulders; a little cooler and darker under
   the jaw, at the neck sides and in the armpits; slightly lighter on the forehead, nose bridge, cheekbones and collarbones. Keep the in-game cheek targets (luma 110-125,
   saturation 0.38-0.46, hue 18-23°) and one tone across face, neck and hands.
3. **Fine detail**: low-amplitude pore-scale grain on the face and a lighter one on the body skin (not noise that shimmers: it must survive the 2K/1K downsample and the LODs),
   and the same detail in the normal maps (skin pores, chemise weave, dress weave). Hair strands stay as they are.
4. **Targets** on the exported maps with `wax_probe.py` (run it as is): body skin luma sd 14 or more, head skin luma sd 20 or more, head fine detail 4.5 or more, head normal 1.8
   or more, body normal 1.5 or more, and no blotches: show a full-size crop of the face, the shoulders and a hand, in base colour and lit clay plus colour, beside m352's.
5. Rebuild the LOD textures from the new maps, re-export `export/mm7_m342.glb` (same contract, same skins), re-run `texture_quality.py`, `check_viewer.mjs`, and the candidate in game
   (`scripts/test_candidate.sh`): nine-look close shots and the three close heads, with `luma.py` against `luma_before.txt`. Put the old and new close shots side by side in
   `review/s5/wax_before_after.png` (heads at full size, not a sheet).
6. Write `review/STAGE5_REPORT.md` and stop before install (the lead installs).
