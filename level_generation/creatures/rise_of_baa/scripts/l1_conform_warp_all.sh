#!/bin/bash
# Lane L1, 2026-12-10: re-conform every conformed R view with the elastic warp (conform_to_base.py default since the
# round-2 reviews): Soldier A 01/03/04 and B 01/02/04 (their round-3 sources), Brute A 04, B 03/04, Prophet 02.
# The Codex region repaints of these views are not used: the warp leaves no gap that needs one (the run proved that
# Codex does not extend a shape into a magenta border band; it paints it as background).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
G=$C/mm6_gua_rebuild_claude/references_hd
R=$C/rob_soldier_claude/references_hd
python3 $S/conform_to_base.py --masters $R --base $G --views 01_front.png 03_left.png 04_right.png \
    --note 01_front.png="round-3 edit (review round 2: sleeves to the wrist, tall boots), conformed" \
    --note 03_left.png="helmet and hood top from the round-3 Codex repaint (review round 2: ghost dome), conformed" \
    --note 04_right.png="helmet and hood top from the round-3 Codex repaint (review round 2: ghost dome), conformed"
python3 $S/conform_to_base.py --masters $R/tier_b --base $G --views 01_front.png 02_back.png 04_right.png \
    --note 01_front.png="round-3 edit (review round 2: fists, plain skirt, clean edges), fitted, conformed" \
    --note 02_back.png="round-3 edit (review round 2: tall boots, plain sash band), fitted, conformed" \
    --note 04_right.png="round-3 edit (review round 2: griffin edge-on, front buttons), conformed"
B=$C/rob_brute_goblin_claude/references_hd
python3 $S/conform_to_base.py --masters $B --base $C/mm7_m246_claude/references_hd --views 04_right.png \
    --note 04_right.png="FEATURE dropped: the front rim and spikes of the shoulder pad over the chest, and loose hair strands behind the neck"
python3 $S/conform_to_base.py --masters $B/tier_b --base $C/mm7_m246_claude/references_hd --views 03_left.png 04_right.png \
    --note 03_left.png="FEATURE dropped: the long hair hanging behind the back (head band piece) and the pauldron's front rim" \
    --note 04_right.png="FEATURE dropped: the pauldron's front spikes over the chest"
P=$C/rob_prophet_claude/references_hd
python3 $S/conform_to_base.py --masters $P --base $C/mm7_m174_claude/references_hd --views 02_back.png --keep-above 0.188 \
    --note 02_back.png="FEATURE dropped: the outer feather tips of the mantle at the arms; robe hem edge trimmed; head band kept down to the collar top (halo attachment; the base crown rays are cut from the mesh)"
