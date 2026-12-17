#!/bin/bash
# Lane L1, batch 1: record the gated masters in each project's creature_3d_progress.json.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
R="python3 $C/rise_of_baa/scripts/l1_record_masters.py"
$R $C/rob_devil_claude tier_a=. \
    --note "maestro_sets=xm1023" --note "base=none (N1)" --note "l1_gate=pass 2026-12-10" \
    --note "gate_sheet=references_hd/gate_sheet.png"
$R $C/rob_horned_demon_claude tier_a=. \
    --note "maestro_sets=xm1022" --note "base=none (N2)" --note "l1_gate=pass 2026-12-10 (00 corrected once: digitigrade legs)" \
    --note "gate_sheet=references_hd/gate_sheet.png"
$R $C/rob_archpriest_claude tier_a=. \
    --note "maestro_sets=xm1003" --note "base=none (N3)" \
    --note "l1_gate=pass 2026-12-10 (00 corrected once: haze, crop; L1 selected the raw return over Codex's holed alpha)" \
    --note "gate_sheet=references_hd/gate_sheet.png"
$R $C/rob_soldier_claude tier_a=. tier_b=tier_b tier_c=tier_c \
    --note "maestro_sets=A xm1205, B xm1206, C xm1207" \
    --note "base=assets_source/worlds/mm6/models/mm6_gua.glb sha256 658c2531a6fdaaa1958cbbd65a33fdab74debf7e3706a1a43458d27986aed1b5 = lod_repair_claude/export/mm6_gua.glb (LOD repair of mm6_gua_rebuild_claude); base masters mm6_gua_rebuild_claude/references_hd (= mm6_gua_claude/references_hd)" \
    --note "l1_gate=pass 2026-12-10 (tier C 00 and tier B 01/02/04: L1 selected raw returns, see scripts/)" \
    --note "gate_sheet=references_hd/gate_sheet.png, tier_b/gate_sheet.png, tier_c/gate_sheet.png"
$R $C/rob_winged_priest_claude tier_a=. tier_b=tier_b tier_c=tier_c prop_wings=prop_wings \
    --note "maestro_sets=A Apostle xm1016, B Harbinger xm1017, C Ritualist xm1018" \
    --note "base=assets_source/worlds/mm6/models/mm6_cle.glb sha256 7a88cc44f60b3234e0f9e071b8c54d851a953a7612c9e5cba3d35566f677983d = mm6_cle_rework_codex/work/before_rework/mm6_cle.glb (made by mm6_cle_claude); base masters mm6_cle_claude/references_hd" \
    --note "l1_gate=pass 2026-12-10" \
    --note "gate_sheet=references_hd/gate_sheet.png, tier_b/gate_sheet.png, tier_c/gate_sheet.png, prop_wings/gate_sheet.png"
