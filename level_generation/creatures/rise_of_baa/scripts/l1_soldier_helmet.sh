#!/bin/bash
# Lane L1, 2026-12-10: Soldier tier A 03/04 helmet repaint (round-2 reviews: ghost second dome after the conform).
# The base helmet sits further back and is deeper than the drawn one, so texture copy doubles the dome edge. One
# Codex edit per view repaints the helmet and the hood top inside the base outline; Claude composites only the head
# region back (l1_edit_composite.py).
set -u
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
G=$C/mm6_gua_rebuild_claude/references_hd
R=$C/rob_soldier_claude/references_hd
mkdir -p /home/pjasicek/github/OpenYAMM/$R/raw/round3
exec bash $S/l1_codex.sh rob_soldier_claude . run4_helmet "Follow the brief in $R/CODEX_BRIEF.md (tier A, Soldier of Baa). Two views need ONE region repainted each; everything outside the head stays as it is. Inputs: 1 the current $R/03_left.png, 2 the current $R/04_right.png (both already have the base master's exact outline), 3 and 4 the base masters $G/03_left.png and $G/04_right.png (the helmet's true outline and placement: dome, brim band, nasal guard), 5 and 6 the clean pre-conform drawings $R/raw/preconform/03_left.png and 04_right.png (the helmet paint to keep: polished steel dome, one riveted steel brim band, steel nasal; the grey quilted hood/coif under it). In inputs 1 and 2 the dome shows a doubled edge (a second dome rim behind and in front of the first) and a smeared quilted strip at the back of the hood, because the drawn helmet is smaller than the base helmet. EDIT input 1 into 03_left and input 2 into 04_right: repaint the whole helmet as ONE clean polished-steel dome that fills exactly the base helmet outline of input 3 / 4, with one riveted brim band and the nasal guard where the base has them, and the quilted grey hood below it continuous to the neck. Change nothing below the neck (keep the gambeson, sleeves, sash, legs, boots pixel for pixel). 03 faces IMAGE LEFT, 04 faces IMAGE RIGHT. Same canvas 1024x1536, scale and position. Use your built-in image generation, at most one corrective regeneration per view. Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Write the selected results ONLY as raw/round3/03_left_helmet.png and raw/round3/04_right_helmet.png in $R (do not touch the selected masters), raw returns as raw/run4_helmet_*, append to generation_runs.json, and stop." \
    "$R/03_left.png" "$R/04_right.png" "$G/03_left.png" "$G/04_right.png" "$R/raw/preconform/03_left.png" "$R/raw/preconform/04_right.png"
