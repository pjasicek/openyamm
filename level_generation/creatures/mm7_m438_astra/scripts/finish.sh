set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB2
bash "$S/publish.sh"
python3 -uB "$S/finish_checks.py" > "$D/light.txt"
