#!/bin/bash
# Lane L1, 2026-12-10: composite the Codex region repaints (raw/region_edit/<view>) back into the conformed views,
# inside each view's Codex mask only (conform_to_base.py --from-edit, same arguments as the conform that wrote the
# mask), then a crop sheet per family for Claude's read.
#     l1_apply_region_edits.sh soldier_a | soldier_b | brute | prophet | winged | zombie
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
G=$C/mm6_gua_rebuild_claude/references_hd
case "$1" in
soldier_a)
    R=$C/rob_soldier_claude/references_hd
    python3 $S/conform_to_base.py --masters $R --base $G --views 03_left.png 04_right.png \
        --note 03_left.png="helmet and hood top from the round-3 Codex repaint (review round 2: ghost dome); dropped: the gambeson's back edge below the belt" \
        --note 04_right.png="helmet and hood top from the round-3 Codex repaint (review round 2: ghost dome); dropped: the gambeson's back edge at the waist" \
        --from-edit 03_left.png=$R/raw/region_edit/03_left.png --from-edit 04_right.png=$R/raw/region_edit/04_right.png
    ;;
soldier_b)
    R=$C/rob_soldier_claude/references_hd/tier_b
    python3 $S/conform_to_base.py --masters $R --base $G --views 01_front.png 02_back.png 04_right.png \
        --note 01_front.png="round-3 edit (review round 2), fitted, conformed" \
        --note 02_back.png="round-3 edit (review round 2), fitted, conformed" \
        --note 04_right.png="round-3 edit (review round 2), conformed" \
        --from-edit 01_front.png=$R/raw/region_edit/01_front.png --from-edit 02_back.png=$R/raw/region_edit/02_back.png \
        --from-edit 04_right.png=$R/raw/region_edit/04_right.png
    ;;
brute)
    B=$C/rob_brute_goblin_claude/references_hd
    python3 $S/conform_to_base.py --masters $B --base $C/mm7_m246_claude/references_hd --views 04_right.png \
        --note 04_right.png="FEATURE dropped: the front rim and spikes of the shoulder pad over the chest, and loose hair strands behind the neck" \
        --from-edit 04_right.png=$B/raw/region_edit/04_right.png
    python3 $S/conform_to_base.py --masters $B/tier_b --base $C/mm7_m246_claude/references_hd --views 03_left.png 04_right.png \
        --note 03_left.png="FEATURE dropped: the long hair hanging behind the back (head band piece) and the pauldron's front rim" \
        --note 04_right.png="FEATURE dropped: the pauldron's front spikes over the chest" \
        --from-edit 03_left.png=$B/tier_b/raw/region_edit/03_left.png --from-edit 04_right.png=$B/tier_b/raw/region_edit/04_right.png
    ;;
prophet)
    P=$C/rob_prophet_claude/references_hd
    python3 $S/conform_to_base.py --masters $P --base $C/mm7_m174_claude/references_hd --views 02_back.png --keep-above 0.188 \
        --note 02_back.png="FEATURE dropped: the outer feather tips of the mantle at the arms; robe hem edge trimmed; head band kept down to the collar top (halo attachment; the base crown rays are cut from the mesh)" \
        --from-edit 02_back.png=$P/raw/region_edit/02_back.png
    ;;
winged)
    W=$C/rob_winged_priest_claude/references_hd
    WB=$C/mm6_cle_claude/references_hd
    python3 $S/conform_to_base.py --masters $W --base $WB --views 02_back.png --v --part-box 190,80,830,470,lowsatfill \
        --part-poly "500,197;515,198;528,203;540,212;550,222;555,235;557,255;564,260;566,280;560,298;552,305;552,325;468,325;468,305;460,298;455,280;457,260;464,255;465,235;469,220;477,208;488,200:not" --keep-poly "420,120;590,120;590,328;420,328" \
        --note 02_back.png="head kept as drawn (bald; the production lane replaces the base hair with a bald skull); the cape behind the crescents is the round-1 Codex region repaint, used below y 285 and only where it drew cloth" \
        --from-edit "02_back.png=$W/raw/region_edit/round1/02_back.png@190,285;830,285;830,485;190,485!lowsat"
    python3 $S/conform_to_base.py --masters $W --base $WB --views 04_right.png --v --part-poly "405,118;468,118;468,545;405,545" \
        --keep-poly "430,100;640,100;640,348;484,348;484,300;430,300" \
        --note 04_right.png="head kept as drawn (bald; the production lane replaces the base hair with a bald skull); the cape strip behind the crescent is the Codex region repaint where it drew cloth, texture copy where it drew the crescent back" \
        --from-edit "04_right.png=$W/raw/region_edit/04_right.png@370,100;485,100;485,640;370,640!lowsat"
    ;;
esac
