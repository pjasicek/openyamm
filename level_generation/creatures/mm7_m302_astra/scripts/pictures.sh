set -eu
S=$(dirname "$0")
python3 -B "$S/review.py" hands walk corners live trace strike
python3 -B "$S/draw.py" preview Standing Walking Jog Attack Hit Fidget Death Dead
python3 -B "$S/review.py" wrists
bash "$S/high.sh"
