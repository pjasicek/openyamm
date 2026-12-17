#!/bin/bash
# Lane L1, 2026-12-11 (item 17): conform and gate the five families' head masters, then one stacked sheet.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
for f in servant devotee prophet recruit crossbowman; do
    python3 $S/l1_head15_finish.py $f
done
python3 $S/l1_stack_sheets.py $C/rise_of_baa/work_l1/fix/item17_sheet.png 1536 \
    $C/rob_servant_claude/references_hd/head/gate_sheet_tiers.png $C/rob_devotee_claude/references_hd/head/gate_sheet_tiers.png \
    $C/rob_prophet_claude/references_hd/head/gate_sheet_tiers.png $C/rob_recruit_claude/references_hd/head/gate_sheet_tiers.png \
    $C/rob_crossbowman_claude/references_hd/head/gate_sheet_tiers.png
