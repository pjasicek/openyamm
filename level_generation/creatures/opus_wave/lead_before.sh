#!/usr/bin/env bash
# lead_before.sh: "before" pictures of lead E's five characters with the installed models (one game at a time)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; L=$C/astra_prompts/lead_ingame.py
r() { python3 $L $C/$1_astra "$2" --world $3 --ids $4 $5; }
r mm6_natf before mm6 604,605,606
r mm6_natf before_fight mm6 604,605,606 --fight
r mm8_m632 before mm8 175,176,177
r mm8_m632 before_fight mm8 175,176,177 --fight
r mm7_m214 before mm7 247,248,249
r mm7_m214 before_fight mm7 247,248,249 --fight
r mm7_7m452 before_a mm7 439,440,441
r mm7_7m452 before_b mm7 442,443,444
r mm7_7m452 before_c mm7 445,446,447
r mm7_7m452 before_fight mm7 439,443,446 --fight
r mm7_m302 before_a mm7 322,323,324
r mm7_m302 before_b mm7 325,326,327
r mm7_m302 before_c mm7 328,329,330
r mm7_m302 before_fight mm7 322,326,330 --fight
