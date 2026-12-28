set -eu
S=$(dirname "$0")
R=$(dirname "$S")/review/stop_a
bash "$S/round3.sh"
bash "$S/high.sh"
python3 -B "$S/revisions.py"
python3 -B "$S/review.py" hands corners strike
python3 -B "$S/draw.py" Death Hit Fidget Attack
bash "$S/gates.sh"
python3 -B "$S/studies.py"
