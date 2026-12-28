#!/usr/bin/env bash
# leadh_old.sh: films of the installed attack, walk, hit and death of lead H's five characters, into <P>/review/lead_old/
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; O=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave; S=/home/pjasicek/github/OpenYAMM/assets_source/worlds
f() { "$O/leadh_film.sh" "$1" "$S/$2/models/$1.glb" "$C/$1_opus/review/lead_old" "$3" > "$C/$1_opus/review/lead_old.log" 2>&1; echo "$1 exit $?"; }
f mm8_ratman mm8 Attack,Walking & f mm8_m604 mm8 Attack,Walk2 & f mm7_m254 mm7 Attack,Walk2 & f mm8_m612 mm8 Attack,Cast,Walking & f mm8_m520 mm8 Attack,Walking &
wait
