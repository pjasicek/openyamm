# M362 · Stage 5 · Repair the wax and clay finish (textures only)

The user, after the install: "doesn't he look a bit wax/clay like?". I agree. The face in
`review/wax/m362_new_head_basecolor.png` is one airbrushed orange: no creases at the eyelids, nose sides, mouth corners,
jaw or neck, no pores, no warm/cool variation. Hands and the chest opening are the same. In the game
(`review/ingame/after_look/look_02.png`, `after_b/01-close.png`) he reads as smooth plastic; the grey trousers and white
sleeves are flat too. The lead probe (`review/inputs/wax_probe.py`, output `review/wax/wax_probe_before.txt`) passed him
only because its colour mask counts his hair as skin (head "fine detail" 9.70 is mostly hair strands); body normal is
0.8 against 1.5+.

The same complaint was fixed on three siblings today with no Meshy credits, and the user accepted those passes. Read
their briefs, reports, scripts and before/after sheets first and reuse their code rather than rewriting it:

- `../mm7_m342_astra/lead_briefs/LEAD_REVIEW_S5_WAX.md`, `review/STAGE5_REPORT.md`, `review/s5/` (AO + cavity bake,
  warm/cool skin, pore and weave normals).
- `../mm7_m332_astra/lead_briefs/LEAD_REVIEW_S4_PAINT.md`, `review/STAGE5_REPORT.md`, `scripts/` (`ao.py`,
  `complexion5.py`, `relief5.py`, `light5.py`, `metrics5.py`; the most complete pass: skin colour variation taken from the
  saved 4K return, local specular and roughness with `openyamm_specular=1` and a specular mask, per-patch measurements).
- `../mm7_m322_astra/scripts/complexion.py` and its `review/s6/`.

Aim for the m332 result or better, visible at gameplay sizes (the 450 / 180 / 72 px heights), not only close up.

## Keep

Every mesh, UV, rig, clip, LOD geometry, shadow level, binding, region mask and all nine colour ramps. Only texture
content (base colour, normal, ORM/specular) and the material properties the specular mask needs may change. Prove that
the other buffers are byte-equal. Back up the installed source first: `assets_source/worlds/mm7/models/mm7_m362.glb`
equals `export/mm7_m362_astra.glb` (sha256 03ba3699…); copy it to `work/before_s5/`. Keep `work/painted.blend`, the stage 4
export and its review intact. Write the candidate to `export/mm7_m362_s5.glb`.

The binding decisions still hold: calm adult face, level brow, **no beard, stubble, moustache or grey chin on any skin**,
one skin tone from face through neck to hands with no ring at the neck, off-white undershirt in the chest opening.

## Do

1. **Occlusion and cavity**: rest-pose Cycles bake of both sets together (m342/m332 used 70 mm AO, 9 mm cavity plus
   pointiness). Skin about 50 % AO / 35 % cavity, hair 60 %, cloth 40 %, applied before the ramps so all nine looks keep
   it (check the ramp maths keeps the shading on dyed vest and hair, as m342 did in `s5/dyes.json`). Creases that must
   read: eyelid folds and inner eye corners, nose sides and nostrils, mouth corners and under the lower lip, under the
   jaw and down the neck sides, ear folds, the throat notch and collarbone edges in the shirt opening, between the
   fingers and at the knuckles, under the cuffs, collar, vest edges, belt and where the hair meets the scalp and nape.
2. **Skin colour**: take well-aligned variation from the saved 4K return and the HD masters where it is clean (reject
   shifted features, cuffs, straps, any beard shadow). Warmer, slightly redder cheeks, nose tip, ears, knuckles; cooler
   and a little darker under the jaw and neck sides; lighter forehead, nose bridge, cheekbones. Bring the overall skin
   off the uniform orange toward the man m352 (`../mm7_m352_astra`), keeping the in-game cheek targets
   (luma 110-135, saturation 0.40-0.46).
3. **Fine relief**: filtered pore-scale height on the face and a lighter one on hands and neck, into colour (gently),
   normal and roughness; linen weave on the shirt and sleeves, wool on the vest, twill on the trousers, leather grain on
   the belt and boots, in the normal maps. Folds on the sleeves and trousers must stay soft, not noisy. Nothing that
   shimmers at 2K/1K or on the LODs. Hair keeps its strands but gets root shade and lock separation.
4. **Specular**: restrained local specular as on m332 (skin moderate, lips and eyes higher, cloth near zero, metal of
   buckle and hilt as before), red specular mask plus the runtime flag. Check `fs_model.sc` and the loader conventions.
   No broad plastic glare.
5. **Measure** with a skin mask from the region mask, not the colour heuristic, at fixed patches as in m332's table
   (cheek, forehead, throat, chest opening, hand, lip, eye, vest, sleeve, trousers, belt): normal XY deviation, mean
   luma and SD, specular, roughness, before and after. Also run `review/inputs/wax_probe.py` as is. Targets at least the
   m342 floor: head skin luma SD ≥ 20 on true skin, head fine detail ≥ 4.5 on true skin, normals ≥ 1.8 head and ≥ 1.5
   body. Numbers alone do not pass.
6. Rebuild the LOD textures from the new maps (area means within 3 % across levels), re-export, rerun
   `texture_quality.py`, `check_viewer.mjs` on a fresh `review/s5/viewer/`, the winding check, and the in-game candidate
   test as in stage 4 against `review/inputs/luma_before.txt` (vest and hair within 10 %, cheek, sleeve, grain targets),
   with nine-look close shots, three close heads and the head turn.
7. Sheets in `review/s5/`: `wax_before_after.png` (installed vs candidate, heads at full size, same game light),
   `skin.png` (face, throat, hand at matched scale, base colour / lit clay / lit colour, with m352 beside), `cloth.png`
   (sleeve, vest, trousers), `looks.png` (all nine), `distance.png` (450 / 180 / 72 px).
8. Write `review/STAGE5_REPORT.md` with the checks, trade-offs and exact replay (`scripts/stage5.sh`), then stop before
   install: the lead installs.

All work stays in this project: no shared edits, no git, heavy jobs through `tools/heavy.sh`, helpers closed on every exit.
