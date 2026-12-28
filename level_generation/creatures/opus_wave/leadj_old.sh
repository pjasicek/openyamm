#!/usr/bin/env bash
# leadj_old.sh: films of the installed attack, walk, hit and death of lead J's five characters, into <P>/review/lead_old/
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; S=/home/pjasicek/github/OpenYAMM/assets_source/worlds
f() { local m=$1 w=$2 c=$3; shift 3; "$C/opus_wave/leadj_film.sh" "$m" "$S/$w/models/$m.glb" "$C/${m}_opus/review/lead_old" "$c" "$@" > "$C/${m}_opus/review/lead_old.log" 2>&1; echo "$m exit $?"; }
f mm8_m488 mm8 Attack,Walking,Jog & f mm6_min1 mm6 Attack,Walking,Run2 "$S/mm6/models/mm6_min1_axe.glb" Axe & f mm7_m286 mm7 Attack,Walking,Running "$S/mm7/models/mm7_m286_axe.glb" Sword &
f mm8_m484 mm8 Attack,Walk2,Jog "$S/mm8/models/mm8_m484_axe.glb" Axe & f mm8_m576 mm8 Attack,Walking,Jog "$S/mm8/models/mm8_m576_trident.glb" Trident &
wait
