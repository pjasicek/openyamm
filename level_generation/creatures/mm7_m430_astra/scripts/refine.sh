set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/review/stopB/final
python3 -B "$S/far_paint.py" > "$B/../far_paint.txt"
python3 -B "$S/pack.py"
export WIGHT_FINAL=1
python3 -B "$S/confirm.py" > "$B/identity.txt"
python3 -B "$S/compare4.py" > "$B/diff.txt"
