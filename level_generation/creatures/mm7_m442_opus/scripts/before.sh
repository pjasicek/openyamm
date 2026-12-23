#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
# The installed model in the game, before any change: nine looks, three at a time, and a fight.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m442_opus
for s in "before_a 430,431,432" "before_b 433,434,435" "before_c 436,437,438"; do set -- $s; python3 $C/astra_prompts/lead_ingame.py $P $1 --world mm7 --ids $2; done
python3 $C/astra_prompts/lead_ingame.py $P before_fight --world mm7 --ids 430,431,432 --fight
