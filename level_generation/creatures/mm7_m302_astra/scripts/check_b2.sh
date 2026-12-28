set -eu
S=$(dirname "$0")
P=$(dirname "$S")
bash "$S/final_gates.sh"
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/see_through.py" -- "$P/export/mm7_m302.glb" LOD3 Attack > "$P/review/stop_b/ray.txt"
bash "$S/films.sh"
