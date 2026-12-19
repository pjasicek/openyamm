# Lead review of stage 3b (Claude, 2026-12-18): paint fixes, then stage 4 in the same run

Accepted: likeness, hair and beard colour and strands, jerkin, rope, pouches, staff, hands, hem and lining, no seam at the throat, no tier
colour leaking. He fits beside the woman, the guard and the man. **No new Meshy job.** UVs, topology, weights and clips stay frozen.

## A. Paint fixes (first)

1. **Mantle and trousers look soot-stained** (`tier_a`, `tier_b`, `mantle` rear): blurred near-black clouds on the shoulders, the back and
   round the knees, like crushed velvet. **My gate caused this**: the sprite's 10th percentile holds its directional light and shadow,
   which must not be baked. The p10/p90 gate is cancelled. New: wool in one clear colour with gentle folds that follow the drape
   (from the shoulder to the V and the back point, gathers at knee and pouch neck), darkest fold ≥ 0.70 of the region's median luma,
   lightest ≤ 1.20, no isolated clouds, trousers without black edges along the leg. Mean hue and saturation gates stay. For mean luma
   use the sprite's **lit** cloth: its median over changed pixels above the 40th percentile. Red highlights go to crimson, never
   to pink or salmon (`mantle.png`).
2. **Skin one step deeper:** base from 183/126/94 to about 174/114/80 on head, neck, arms and hands together; the sprite is a deeper
   tan and your renders look peach-pale. Keep the 3 and 8 level gates.
3. **The face is flat** beside the masters (`head_pairs` rows 1–3). Add soft painted form: below the cheekbones, sides and wings of the
   nose, temples, a little depth round the eyes. At most 12 % luma, smooth, no lines, no frown, no dark sockets.
4. **Mouth:** too red and too wide, and it still hints at a smile (`head_2m` 0°). Lips close to the skin, muted brown-rose, upper lip darker,
   the moustache hangs over the upper lip and covers both corners.
5. **Eyes in profile** (`head_2m` 90°, `head_pairs` rows 3 and 5) are blank white. The iris must show from the side as in masters 08 and 10: widen its
   painted disc toward the outer corner, sclera warmer and darker.
6. **Beard edge on the cheek** is a ruler-straight, solid dark border. Let it thin out over 8–12 mm into single hairs, slightly curved as
   in 07 and 08. **Remove the dirty smudges** below the ear, both sides (`head_2m` 35°, 90°, 225°).
7. **Brows** are solid black bars: 15 % lighter, single hairs at both ends, outer end thinner.
8. **Boots and bracers** are flat matte charcoal. Near-black leather with a soft broad sheen (roughness about 0.45–0.55, worn patches rougher),
   lighter wear on toe, heel and upper edge, as the sprite. Not varnished.

Keep the old pictures in `review/s3b_before/`, render the same set again and look at all of it at full size before stage 4.

## B. Stage 4 of `BRIEF.md`: runtime GLBs and review

- `export/mm6_pmn2_astra.glb`: mesh node `Mage` with three `lodMeshes` and shadow LODs; variants `pmn2_a/b/c/d`; exactly four recoloured materials
  `Mage_A..D` sharing one image and mask with different ramps, head material without ramps; ten clips `Standing`, `Walking`, `Jog`, `Running`,
  `Attack`, `Cast`, `Hit`, `Death`, `Dead`, `Fidget`; nodes `mixamorig:Spine`, `mixamorig:Neck`, `mixamorig:Head`, `Staff`,
  `Socket_Staff_Head`, `Socket_Palm_Left`, `Socket_Palm_Right`, `StaffTip`.
- `export/mm6_pmn2_staff_astra.glb`: the staff on node `Staff`, with its own LODs if the installed staff has them (look, do not edit it).
- Read `game/outdoor/HeadlessOutdoorDiagnostics.cpp`, cases `mm6_pmn2_actor_models_bind_free_haven_mages` and
  `mm6_pmn2_actor_spell_charge_glows_at_staff_head`, and tell me every expected value that the new files do not meet. Do not edit it.
- **LOD2 and LOD3** through `lod_repair_claude`: area-averaged colour, normal and ORM; weave and strands fade out; mean colour per region
  and tier within 3 % of LOD0. Face, beard and hair outline, hands and staff must still read. Pictures of every LOD at its distance.
- **Brightness:** set the first levels from the guard's and the man's factors. I measure in the game and send numbers.
- Re-import both GLBs and prove parity with the master in all clips. Winding, floor, weights, variants, clip names and lengths; gait gate with
  `--candidate` in Standard and MAW.
- Review viewer with the staff, all clips, tiers and LODs, checked with `claude_shared/check_viewer.mjs`; leave no Chrome running.
- Proposed binding in `review/STAGE4_REPORT.md`: scale, yaw, strides (walk and run), look nodes, sockets, impacts, glow, clip roles with
  `fidget: Fidget`. The same values must serve the three MM6 and the three Xeen rows. Do not edit any `actors.yml`.

**No install.** Nothing outside the project folder. Reports: "Lead review fixes" section in `review/STAGE3B_REPORT.md`, and `review/STAGE4_REPORT.md`
with gates and pictures. Look at everything at full size first. Stop.
