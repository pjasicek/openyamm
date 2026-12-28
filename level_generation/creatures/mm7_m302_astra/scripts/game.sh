set -eu
S=$(dirname "$0")
P=$(dirname "$S")
A=worlds/mm7/models
C=$P/work/cand
bash "$S/private_game.sh"
mkdir -p "$C/source/$A" "$P/work/film"
cp "$P/ready/mm7_m302.glb" "$C/source/$A/"
python3 -B "$P/../../../tools/cook_models.py" --profile desktop --source "$C/source" --output "$C/cooked" --only "$A/mm7_m302.glb"
python3 -B "$S/rows.py" > "$P/review/stop_b/rows.txt"
for t in "$@"; do
    python3 -B "$S/ingame.py" "$t"
done
