# Lead review of stage 3 (Claude, 2026-12-18)

Accepted: geometry, UVs, tunic in all three tiers with trims and slits, weave, stitches, leather, buckle, hands, set border.
He fits beside the woman and the guard. No new Meshy job. Fix the paint points in part A, then do stage 4 (part B) in this run.

## A. Paint fixes

1. **Hair is too orange and too bright** (`head_pairs`, `native`, `company`). Master and sprite are copper-auburn brown; yours is
   ginger. Same crown crop as in your report: mean Y' within 5 % of the master in all five views, hue and saturation within 5 %
   of the master's. Keep the strands and the darker roots.
2. **Skin is too pale and pink.** The sprite and the masters show a tanned farm worker. Move face, ears, neck, V opening, forearms and
   hands together about halfway from today's tone to the masters' warm tan. No orange. He must still sit between the woman
   (lighter) and the guard (darker). Repeat the border and hand gates.
3. **Jaw** (`head_pairs` rows 3 and 4, `head_2m` at -90 and 90 degrees): the stubble gathers into a dark smear under the jaw line and
   ends in a visible edge on the neck. Make it even, lighter, fading out below the jaw.
4. **Brows** are short and slightly raised at the inner ends, which looks worried. Extend the outer ends to the master's length and level
   the inner ends. Same thickness, soft edges.
5. **Trousers** are almost one flat tone. Add soft, broad shading for the existing folds behind the knee and over the shoe, and faint
   side seams. No light bands, no shine.

Re-render `head_pairs`, `head_2m`, `head_4m`, `native`, `company` and the three fronts; keep the old ones in `review/s3/before_fix/`.

## B. Stage 4 of `BRIEF.md`: runtime GLB and review

- `export/mm6_pman_astra.glb` after the engine contract in `BRIEF.md`: mesh node `Peasant`, variants `pman_a/b/c`, clips `Standing`,
  `Walking`, `Jog`, `Fidget`, `Hit`, `Death`, `Dead` with the accepted lengths, three LODs plus shadow LODs.
- **Brightness in the game.** Use your stage 3 targets (69.8 / 64.7 / 54.7 at the fixed crops). The guard lost a third to a half of his
  brightness between Blender and the game, so prepare the tier ramps from what you learnt there. The lead measures in the game after
  installing and sends numbers if a correction is needed.
- **LOD2 and LOD3:** area-averaged colour, normal and ORM. Weave, stitches and hair strands fade out; mean colour per region within 3 %
  of LOD0. Head, hair outline and hands must still read. Pictures of every LOD at the distance where it is used.
- Re-import the GLB and prove parity with the master in every clip. Run winding, floor, weights, variants, clip names and lengths,
  and the gait gate with `--candidate` and the new binding values (`upper_body_root` `B_Spine2`, strides from planted feet) for
  Standard and MAW.
- Review viewer as for the guard, checked with `claude_shared/check_viewer.mjs`.
- A proposed binding for `actors.yml` in `review/STAGE4_REPORT.md` (scale, strides, bone names, look nodes, clip roles). Do not edit
  the file itself.

**No install.** Nothing outside this project folder. Write `review/STAGE4_REPORT.md` with the fixes, the gates and the pictures. Look at
everything at full size first. Stop.
