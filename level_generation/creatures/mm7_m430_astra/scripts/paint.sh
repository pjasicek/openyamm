set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB
python3 -B "$S/palette.py" > "$B/palette.txt"
python3 -B "$S/finish_paint.py" > "$B/materials.txt"
python3 -B "$S/far_paint.py" > "$B/far_paint.txt"
