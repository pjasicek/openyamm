#!/usr/bin/env bash
# far_game.sh: every forced level in the game at the largest size it is shown at (345 / 855 / 2130 units), standing and in frozen poses, tiers A B C side by side; two runs at a time. Needs private_game.sh, candidate.sh and far_pose.py attack=Attack:19 jog=Jog:5 corpse=Dead:0 -> review/ingame/far*_<level>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus; D="--world mm7 --dist 345,855,2130"
r=(); for l in ${LEVELS:-0 1 2 3}; do r+=("far_$l $D --lod $l --mount $P/work/cand/cooked --turn 0,60,180" "farattack_$l $D --lod $l --mount $P/work/cand_attack/cooked --turn 30,330,150" "farjog_$l $D --lod $l --mount $P/work/cand_jog/cooked --turn 90,45,200" "farcorpse_$l $D --lod $l --mount $P/work/cand_corpse/cooked --turn 30,90,200"); done
bash $P/scripts/game_round.sh "${r[@]}"
