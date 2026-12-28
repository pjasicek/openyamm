#!/usr/bin/env bash
# leadi_old.sh: films of the installed attack, walk, hit and death of lead I's characters, into <P>/review/lead_old/
O="$(cd "$(dirname "$0")" && pwd)"; C="$(dirname "$O")"; S="$C/../../assets_source/worlds"
f() { "$O/leadi_film.sh" "$1" "$S/$2/models/$3.glb" "$C/$1_opus/review/$4" "$5" > "$C/$1_opus/review/$4.log" 2>&1; echo "$1 $3 exit $?"; }
f mm6_ogr mm6 mm6_ogr lead_old Attack,Walking & f mm8_m540 mm8 mm8_m540 lead_old Attack,Cast & f mm8_m476 mm8 mm8_m476 lead_old Attack,Walk2 & f mm8_m480 mm8 mm8_m480 lead_old Attack,Walk2 &
wait
