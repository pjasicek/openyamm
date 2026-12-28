set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/work
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB
python3 -B "$S/surface.py" > "$D/surface.txt"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$S/freeze.py" > "$D/freeze.log" 2>&1
sha256sum "$W"/frozen/*.npz "$W"/surface*.npz > "$D/frozen.sha256"
