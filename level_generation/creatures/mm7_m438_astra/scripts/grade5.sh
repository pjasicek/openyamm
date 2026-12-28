set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB3
export M438_REVIEW=stopB3
python3 -uB "$S/skin_grade.py" > "$D/selection.txt"
python3 -uB "$S/levels.py" --base-only > "$D/levels.txt"
python3 -B "$S/export.py" --final
python3 -B "$S/boards.py" preview > "$D/shape.txt"
python3 -uB "$S/skin_check.py" > "$D/colour.txt"
