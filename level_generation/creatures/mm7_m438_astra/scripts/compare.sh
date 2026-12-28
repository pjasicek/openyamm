set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB2
test -s "/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/work/s4/before/mm7_m438.glb"
test -s "/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/work/s4/before/mm7_m438_forearm_astra.glb"
python3 -uB "$S/changes.py" > "$D/changes.txt"
python3 -uB "$S/colour.py" > "$D/colour.txt"
python3 -B "$S/axilla.py" --compare
