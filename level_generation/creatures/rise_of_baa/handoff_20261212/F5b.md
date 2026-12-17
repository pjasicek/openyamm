# F5b (F5 helper): dwarf paint, region masks and ramps (stopped 2026-12-12)

Family `rob_dwarf_claude`. Lease released; no heavy job left queued; nothing installed; no Meshy credits spent.

- Built, not accepted: `level_generation/creatures/rob_dwarf_claude/export/rob_dwarf.glb`, sha256
  `8b03ab9370f91dda5b679a05dc1271674da29c4eacdc552e00d8f829d6bb0ef3`. Installed is still `46129376000d...` (F4);
  every pre-F5 texture, script, export and gate log is in `rob_dwarf_claude/work/before_f5/`.
- Fixes audit `dwarf/REVIEW.md` rows 2-6 (rows not marked yet):
  - Row 4: C cloth region (copied from A; C has bare legs) caught 39 % of hand texels and knee skin, so the red
    ramp bled onto skin.
  - Row 5: B kilt/leather caught hand texels; the pale web was 37,201 unmasked chart-border texels plus eye whites
    pulling the skin ramp pale.
  - Row 6: A bead band was flat paint in the skin region; repainted as red beads from `references_hd/01_front.png`.
  - Rows 2/3: C brim front (skin) and socket plates (olive) repainted from the dome hair.
- Changed scripts: `scripts/tier_regions.py` (`exclude_bones`, `exclude_masks`, masks padded into the gutter ring),
  `scripts/tier_regions.json`, `scripts/finalize_maps.py` (uses `*_fixed` maps); new `scripts/f5_paint.py`. Rebuild
  chain `work/f5_rebuild.sh`, log `work/f5_rebuild.log`.
- Checked: `glb_diff.py` against pre-F5 differs only in the region ramps' colours and range. `lod_check.py` is
  equal (LOD3 p95 42.2 both). Proof sheets `audit_20261212/dwarf/fix_F5/` (64 + 24 shots, 0 failed); they come from
  the candidate before the far-LOD and hide steps, so C still shows horns there.
- Half done: final gates never ran on 8b03ab93. Next command (claim a lease first):
  `bash level_generation/creatures/rise_of_baa/scripts/heavyslot.sh 16 bash <P>/scripts/final_gates.sh <P> <token> <P>/base/mm7_m190.glb dwarf`
  Compare with `work/before_f5/review/gates/final`: texq atlas 72.0 %, stretch p90 1.2, fragments 0.6 %; winding 0;
  shared FAIL 1622. Then mark REVIEW rows 2-6 and re-capture C from the final export.
- Looked wrong:
  - The README says `helmet_fix.py` and `decal_masters.py` were applied to the dwarf. They look like soldier copies
    (they reference `rob_soldier.glb`) and were not run here.
  - A body rebuild must run `f5_paint.py` after `grade_steel.py`, or rows 2-6 come back.
  - `review/viewer` now holds the candidate ids, not the installed ones.
  - Rows 7-10 untouched (not assigned).
