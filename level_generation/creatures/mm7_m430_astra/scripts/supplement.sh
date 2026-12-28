set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB2
grep -q "samples 414" "$B/measures.txt"
export WIGHT_FINAL=1
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$S/scene.py" -- ready > "$B/scene.log"
python3 -B "$S/film4.py" handAttack handHit handDeath paths &
arm=$!
python3 -B "$S/film4.py" Standing Walking Jog Sprint Running &
hair=$!
python3 -B "$S/film4.py" Attack Hit Fidget Death Dead &
motion=$!
wait "$arm"
wait "$hair"
wait "$motion"
python3 -B "$S/skin_check.py" > "$B/skin.txt"
python3 -B "$S/paint5_check.py" > "$B/paint_checks.txt"
python3 -B "$S/strands.py" > "$B/strands.txt"
