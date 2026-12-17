#!/bin/bash
# Lane L1, 2026-12-10: gate sheets after the V conform, and the coordinator's decision 3 notes in TIERS.md.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
python3 $S/gate_sheet.py --masters $C/rob_winged_priest_claude/references_hd --native $C/rise_of_baa/native/xm1016/standing_views.png \
    --base $C/mm6_cle_claude/references_hd --fit --title "tier A Apostle (02/04 body conformed; crescents in unconformed/)" > /dev/null
python3 $S/gate_sheet.py --masters $C/rob_zombie_claude/references_hd --native $C/rise_of_baa/native/xm1231/standing_views.png \
    --base $C/mm7_m438_claude/references_hd --fit --title "Plague Zombie body (01-04 conformed; parts in unconformed/)" > /dev/null
NOTE="

## Open for lane L7 (coordinator, 2026-12-10)

Left as they are until L7 starts after the R pilot:"
B=$C/rob_brute_goblin_claude/references_hd/TIERS.md
R=$C/rob_recruit_claude/references_hd/TIERS.md
if ! grep -q "Open for lane L7" $B; then
    printf '%s\n- Tier B feet disagree: 01/02 paint bare feet on the boot geometry, 03/04 (the corrective run) paint boots and spikes.\n- The 00 views of tiers A and B no longer match their 01-04: 00 has bare feet and no spikes (the first mapping), 01-04 boots and spikes (the corrective mapping that keeps the base geometry).\n- Conformed views (alpha = base alpha, conform_to_base.py, outline_fit.json): A 04 (the pauldron front rim and spikes dropped), B 03/04 (hair behind the back, pauldron front spikes dropped).\n' "$NOTE" >> $B
fi
if ! grep -q "Open for lane L7" $R; then
    printf '%s\n- The 00 view of tier A no longer matches its 01-04: 00 has studs and a bare neck (the first mapping), 01-04 the base spikes and a leather neck wrap (the corrective mapping that keeps the base geometry).\n' "$NOTE" >> $R
fi
echo done
