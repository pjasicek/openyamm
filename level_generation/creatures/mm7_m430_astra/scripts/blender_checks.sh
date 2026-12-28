set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
D="$P/work/probes"
B="$P/review/stopB"
G="$P/export/mm7_m430.glb"
export PYTHONDONTWRITEBYTECODE=1
python3 "$S/tools.py"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$S/scene.py" > "$P/work/scene.log"
echo "Scene"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$D/see_through.py" -- "$G" > "$B/rays.txt"
echo "Rays"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$D/look_check.py" -- "$G" "$B/look.png" --turns '0,0;-45,-25;-45,25;45,-25;45,25;0,25;0,-25;45,0;-45,0' --cols 3 --size 360 > "$P/work/look.log"
echo "Look"
