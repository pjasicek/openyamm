set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB2
export WIGHT_FINAL=1
python3 -B "$S/review_hits.py" > "$B/visibility.txt"
python3 -B "$S/game_boards.py" > "$B/game.txt"
