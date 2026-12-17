#!/bin/bash
# Lane L1, 2026-12-11: redo the plate woman B conform of 00/01/03/04 (crest round) keeping the head and plume as
# drawn: the base (m230) wears a great helm with a visor slot, so a full conform cut her nose and the helmet rim along
# the base's helm outline. A keep polygon per view covers the crest, open helmet, face and the plume down to its tip
# (a row cut left a step in the plume).
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_plate_woman_claude/references_hd
B=$C/mm7_m230_claude/references_hd
N="conformed 2026-12-11 outside the head polygon (eagle crest, open helmet, face and plume kept as drawn: they differ from the base's great helm by design)"
while IFS='|' read -r v poly; do
    python3 $S/conform_to_base.py --masters $R/tier_b --base $B --views $v --keep-poly "$poly" --note "$v=$N" | cut -c1-260
done <<'EOF'
00_three_quarter.png|250,0;720,0;720,320;470,330;330,375;250,375
01_front.png|320,0;720,0;720,320;600,330;420,330;330,370;320,370
03_left.png|370,0;710,0;710,410;600,380;560,320;370,330
04_right.png|300,0;700,0;700,325;560,325;470,340;420,370;400,490;300,490
EOF
python3 $S/l1_crop.py $C/rise_of_baa/work_l1/fix/pw_head_keep.png 250 0 724 520 0.6 \
    $R/tier_b/00_three_quarter.png $R/tier_b/01_front.png $R/tier_b/03_left.png $R/tier_b/04_right.png
