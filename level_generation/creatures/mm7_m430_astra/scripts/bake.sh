set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/work
python3 -B "$S/far_uv.py" > "$B/far_uv.txt"
sha256sum "$W"/frozen/*.npz "$W"/surface*.npz "$W"/s4/*guide.png > "$B/frozen.sha256"
python3 -B "$S/bake.py" > "$B/bake.txt"
