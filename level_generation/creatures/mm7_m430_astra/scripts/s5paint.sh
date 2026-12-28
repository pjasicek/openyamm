set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra
S=$P/scripts
B=$P/review/stopB2
export WIGHT_FINAL=0
if [ "${1:-}" != far ]; then
    python3 -B "$S/finish_paint.py" "$@" > "$B/materials.txt"
fi
python3 -B "$S/far_paint.py" > "$B/far.txt"
python3 -B "$S/pack.py" > "$B/pack.txt"
WIGHT_FINAL=1 python3 -B "$S/confirm.py" > "$B/identity.txt"
