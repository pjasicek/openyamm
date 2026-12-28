set -eu
sha256sum -c /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB/frozen.sha256
sha256sum /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/work/s4/*_paint.png /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/work/s4/prompts.json > /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB/paint.sha256
python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts/project.py > /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB/project.txt
