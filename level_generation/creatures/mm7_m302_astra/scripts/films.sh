set -eu
S=$(dirname "$0")
python3 -B "$S/draw.py" Standing Walking Jog Attack Hit Fidget Death Dead
python3 -B "$S/review.py" hands corners strike wrists trace
python3 -B "$S/inspection.py" > "$(dirname "$S")/review/stop_b/angles.txt"
