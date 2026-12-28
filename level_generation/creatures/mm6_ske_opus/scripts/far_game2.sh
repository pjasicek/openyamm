#!/usr/bin/env bash
# far_game2.sh: after far_game.sh: the bodies' shadows on (day, forced levels), the corpse at its own switch sizes (825 / 330 / 132 px: 230 / 570 / 1420 units; needs far_pose.py corpse=Dead:0), a fight and a chase with the levels the game chooses -> review/ingame/farshadow_*, farcorpse_*, farfight, farchase
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; g() { n=$1; shift; python3 $P/scripts/ingame.py $P $n --cand --world mm6 --ids 628,629,630 "$@" > $P/work/tmp/g_$n.log 2>&1; echo "$n: $(tail -n 1 $P/work/tmp/g_$n.log)"; }
[[ -n ${ONLY_CORPSE:-} ]] || (for l in 0 1 2 3; do g farshadow_$l --lod $l --turn 0,60,180 --dist 345,855,2130 --shadows; done) &
(for l in 0 1 2 3; do g farcorpse_$l --lod $l --turn 0,60,180 --dist 230,570,1420 --cand-dir cand_corpse; done; [[ -n ${ONLY_CORPSE:-} ]] || g farfight --fight --shadows; g farchase --gait chase) & wait; echo "all done"
