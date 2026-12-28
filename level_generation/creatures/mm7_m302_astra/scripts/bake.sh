set -eu
S=$(dirname "$0")
B=$(dirname "$S")/review/stop_b
export OMP_NUM_THREADS=5
python3 -B "$S/studies.py" overhead
python3 -B "$S/bake.py" > "$B/bake.txt"
python3 -B "$S/palettes.py" > "$B/palettes.txt"
