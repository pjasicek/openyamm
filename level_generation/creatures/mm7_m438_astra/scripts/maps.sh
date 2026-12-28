set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
python3 -uB "$S/project.py" > /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB2/projection.txt
bash "$S/grade.sh"
python3 -uB "$S/levels.py" --paint-only > /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/stopB2/levels.txt
