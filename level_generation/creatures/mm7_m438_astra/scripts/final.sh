set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB
bash "$S/measure.sh"
bash "$S/gates.sh"
python3 -uB "$S/audit.py" > "$D/audit.txt"
python3 -B "$S/landmarks.py" > "$D/landmarks.txt"
python3 -B "$S/attack.py"
python3 -B "$S/view.py"
python3 -uB "$S/boards.py" > "$D/shape.txt"
python3 -B "$S/compare.py"
python3 -B "$S/detail.py" > "$D/sculpt.txt"
python3 -B "$S/density.py" > "$D/density.txt"
