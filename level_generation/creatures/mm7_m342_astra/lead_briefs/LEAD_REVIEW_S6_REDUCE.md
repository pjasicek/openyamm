# Lead brief, stage 6 (m342), 2026-12-19: reduce LOD0 without changing her look

The user accepted the installed model (stage 5 textures) and asked for a lighter close level ("ok try", using our texture-aware reduction workflows).
LOD0 is 11,996 triangles (body 7,442 + head 4,554). Clothed humanoids usually sit at 5-8k. **Aim for 8,000-9,000 LOD0** (the old model had 8,898), lower only if nothing
visible changes. No repaint, no new UVs, no Meshy.

Source: `work/before_reduce/mm7_m342.glb` (the installed stage 5 GLB, SHA-256 `2f4d3c67...`; also the rollback copy). Read first:
`../RETOPOLOGY_PLAYBOOK.md` "Default route" and the later sections that apply, and `devdocs/mm9_rework/overnight/REDUCTION_BRIEF_20261104.md` from
"Prio-1 monsters" to "Review and install". Those sections cover the keep set, the cloth route, the chart audit gate and the stop rule.

## Route

- **Reducer:** pose-aware half-edge collapse, `../mm9_highwayman_reduce_claude/scripts/mpqem.py`. It is the starting point for clothed humanoids: scored over poses from
  every clip, texture guard over every tier, linings rebuilt from the cut outer cloth, whole-belt keeps. Add the chart guard from `../mm9_imp_reduce_claude/scripts/mpqem.py`.
  Every output corner is an existing source vertex, so positions, UVs, normals, joints and weights stay exact. Copy the scripts into this project's `scripts/` and adapt them
  (node `M342`, two texture sets, nine `KHR_materials_variants`).
- **Keep exact:** the face skin (eyes, lids, brows, nose, mouth, lips, ears, jaw, chin), the neck seam between the sets, the hairline weld, fingers and the grip area, the lacing
  cords and eyelets, the buckle, the dagger, the slit edges and the hem returns.
- **May be cut:** hair shells 0.6-0.8, with no holes or hard steps at party distance or in the front close-up, and the look-turn stretch gate still at 1.000×. Also the dress
  and skirt (pose-aware), the sleeves (keep the cuff and band edges), the chemise and the shoes. Hands 0.6-0.75 with every finger kept.
- **Rigid small pieces** such as the hoop earrings: rebuild them low-poly from measurements and bake from the installed piece if that saves clearly more than decimating.
  Otherwise leave them.
- Try two or three ladder steps and pick by the stop rule (silhouette IoU, textured SSIM, deviation over every clip).

## Gates (hard)

- `../claude_shared/reduction_uv_audit.py <candidate> work/before_reduce/mm7_m342.glb --json review/s6/uv_audit.json` must give **0 LOD0 faces leaving the painted charts**.
  Read the close-up texture sheets (`../claude_shared/reduction_uv_closeups.py`), not only full-body sheets.
- Every stage 2-5 gate re-run on the candidate: contact over all eight clips, wrists, feet and floor, jumps, the look gate at 45 / 20 with the hair stretch measure, winding
  (`level_generation/decorations/mm8_3d/animated/scripts/check_winding.py` = 0), `texture_quality.py`, `wax_probe.py` (numbers unchanged within noise), and `check_viewer.mjs`.
- LOD1-3: refit if the new LOD0 makes LOD1 pointless (LOD1 about half of LOD0), with the same switch tests as stage 4.
- Side-by-side sheets, installed against candidate, for all nine looks. Add the face at full size (pixel-identical apart from neighbour lighting), a 3/4 at party distance,
  the hair from 35° above, and the skirt in Walk2, Jog and Death. Also run the in-game candidate (`scripts/test_candidate.sh`): close shots and three close heads, before and
  after side by side, in `review/s6/`.
- If no step saves at least about 15 % of LOD0 without a visible change, say so and stop.

Write `review/STAGE6_REPORT.md` and stop before install (the lead installs).
