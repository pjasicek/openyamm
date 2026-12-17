#!/bin/bash
# Lane L1, 2026-12-11: hole check of every master folder the fix queue touched; restores the water spirit's own gate
# sheets (native xm1046-48, no base fit: its tail is drawn, not the base's).
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
for d in water_spirit water_spirit/tier_b water_spirit/tier_c swordsman/tier_b brute_goblin brute_goblin/tier_b \
         plate_woman/tier_b plate_woman/tier_c recruit recruit/tier_b recruit/tier_c crossbowman corrupted_elf \
         corrupted_elf/tier_b corrupted_elf/tier_c druid druid/tier_b druid/tier_c outlaw outlaw/tier_b outlaw/tier_c \
         gorgon/tier_c dwarf/tier_c prophet troll/tier_c wolf_raider; do
    fam=${d%%/*}
    sub=${d#$fam}
    R=$C/rob_${fam}_claude/references_hd$sub
    echo "== $d: $(python3 $S/alpha_holes.py $R/0*.png | grep -E 'holes>=50px [1-9]' | sed "s#$R/##" | tr '\n' ' ')"
done
for t in . tier_b tier_c; do
    R=$C/rob_water_spirit_claude/references_hd/$t
    set=$(python3 -c "print({'.':'xm1046','tier_b':'xm1047','tier_c':'xm1048'}['$t'])")
    python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/$set/standing_views.png \
        --title "rob_water_spirit $t $set (fixes 2026-12-11)" > /dev/null && echo "sheet $R/gate_sheet.png"
done
