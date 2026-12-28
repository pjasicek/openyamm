set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/work
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB
python3 -B "$S/guides.py"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$S/freeze.py" > "$D/freeze.log" 2>&1
sha256sum "$W"/frozen/*.npz "$W/body.npz" "$W/club.npz" "$W/bind.npz" > "$D/frozen.sha256"

python3 -B "$S/bake.py" > "$D/bake.txt"
