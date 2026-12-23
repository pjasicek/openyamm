#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
# srv.sh <blend in work/> "<name in review/> <shot.py args>" ...: clay views on the server, here when it is full
D=$(dirname "$(realpath "$0")"); R=$(realpath "$D/.."); b=$1; shift; a=(); for x in "$@"; do set -- $x; o=$1; shift; a+=("$R/review/$o.png $*"); done
"$D/../../opus_wave/server_blender.sh" mm7_m246_opus -- --python "$D/shots.py" -- "$R/work/$b.blend" "${a[@]}" > "$R/work/logs/srv_$b.log" 2>&1; c=$?
[[ $c == 75 ]] && { "$D/../../opus_wave/heavy3.sh" 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/shots.py" -- "$R/work/$b.blend" "${a[@]}" > "$R/work/logs/srv_$b.log" 2>&1; c=$?; }
grep "SHOT\|Error" "$R/work/logs/srv_$b.log"; exit $c
