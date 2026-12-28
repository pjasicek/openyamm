set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$S/sculpt.py" -- --levels
python3 -B "$S/export.py"
python3 -B "$S/gripcheck.py"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$S/corners.py"
cat /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB/corner_overlap.txt
bash "$S/final.sh"
