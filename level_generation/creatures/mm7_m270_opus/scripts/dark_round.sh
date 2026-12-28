#!/usr/bin/env bash
# dark_round.sh: the game round after the dark paint, one run at a time: installed (i_), before (b_, work/before_dark/cand), after (q_) with the same cameras, then the full round and every forced level. Needs private_game.sh, candidate.sh (also CAND=work/before_dark/cand SRC=work/before_dark) and far_pose.py.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus; export PAR=1; C="--world mm7 --cand"; B="--mount $P/work/before_dark/cand/cooked"
bash $P/scripts/game_round.sh "i_day --world mm7 --colour" "i_face --world mm7 --face 90" "b_day --world mm7 $B --colour" "b_face --world mm7 $B --face 90" "q_day $C --colour" "q_face $C --face 90"; echo COMPARE $(date +%T)
bash $P/scripts/game_round.sh "q_dark --world mm6 --spot dark --cand" "b_dark --world mm6 --spot dark $B" "q_corpse $C --corpse" "b_corpse --world mm7 $B --corpse" "q_look $C --look" "q_dead $C --dead" "q_fight $C --fight" "q_eyes $C --eyes 95" "q_shadow $C --dist 345,855 --shadows --turn 30,330,150"; echo ROUND $(date +%T)
bash $P/scripts/far_game.sh; echo FAR $(date +%T)
bash $P/scripts/game_round.sh "q_walk $C --gait walk" "q_chase $C --gait chase" "q_cast $C --cast 520 --side 60" "q_steps $C --steps" "q_dark1 --world mm6 --spot dark --cand --lod 1" "q_dark2 --world mm6 --spot dark --cand --lod 2" "q_dark3 --world mm6 --spot dark --cand --lod 3" "q_shadow1 $C --dist 345,855 --shadows --lod 1 --turn 30,330,150" "q_shadow2 $C --dist 345,855 --shadows --lod 2 --turn 30,330,150" "q_shadow3 $C --dist 855,2130 --shadows --lod 3 --turn 30,330,150"
echo "GAME fin $(date +%T)"
