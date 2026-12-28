set -eu
S=$(dirname "$0")
P=$(dirname "$S")
R=$P/review/stop_b
export OMP_NUM_THREADS=5
python3 -B "$S/plates.py" heads profiles looks_sheet corners levels > "$R/diameters.txt"
bash "$S/final_gates.sh"
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/see_through.py" -- "$P/export/mm7_m302.glb" LOD3 Attack > "$R/ray.txt"
