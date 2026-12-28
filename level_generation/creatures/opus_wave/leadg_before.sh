#!/usr/bin/env bash
# leadg_before.sh: "before" pictures of lead G's five characters with the installed models (one game at a time)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; L=$C/astra_prompts/lead_ingame.py
r() { python3 $L $C/$1_opus "$2" --world $3 --ids $4 "${@:5}"; }
r mm7_m398 before mm7 397,398,399
r mm7_m398 before_fight mm7 397,398,399 --fight
r mm6_ske before mm6 628,629,630
r mm6_ske before_fight mm6 628,629,630 --fight
r mm8_m628 before mm8 172,173,174 --size 1.3
r mm8_m628 before_fight mm8 172,173,174 --size 1.3 --fight
r mm7_m270 before mm7 289,290,291
r mm7_m270 before_fight mm7 289,290,291 --fight
r mm8_m468 before mm8 52,53,54
r mm8_m468 before_fight mm8 52,53,54 --fight
