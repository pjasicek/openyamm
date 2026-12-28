set -eu
P=$(dirname "$(dirname "$0")")
python3 -B "$P/scripts/check_glb.py" "$P/export/mm7_m302.glb"
python3 -B "$P/scripts/draw.py" "$@"
