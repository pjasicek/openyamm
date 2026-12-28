#!/usr/bin/env bash
# leadi_before.sh: "before" pictures of lead I's five characters with the installed models (up to three games at a time)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; W=$C/opus_wave/wave_heavy.sh
r() { LOCAL=1 WAVE_HEAVY= $W i 6 python3 $C/astra_prompts/lead_ingame.py $C/$1_opus "$2" --world $3 --ids $4 ${5:-}  ${6:-} ${7:-}; echo "$1 $2 exit $?"; }
a() { r mm6_ogr before mm6 592,593,594 --size 1.4; r mm6_ogr before_fight mm6 592,593,594 --size 1.4 --fight; r mm8_m540 before mm8 106,107,108 --size 1.6; r mm8_m540 before_fight mm8 106,107,108 --size 1.6 --fight; }
b() { r mm8_m436 before mm8 28,29,30 --size 1.4; r mm8_m480 before mm8 61,62,63 --size 1.4; r mm8_m480 before_fight mm8 61,62,63 --size 1.4 --fight; }
c() { r mm8_m476 before mm8 58,59,60 --size 1.6; r mm8_m476 before_fight mm8 58,59,60 --size 1.6 --fight; r mm8_m480 before_mm7 mm7 448,449,450 --size 2; }
a & b & c & wait
echo finished
