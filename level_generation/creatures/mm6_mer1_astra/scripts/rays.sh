set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
A="$P/review/stopB2"
G="$P/ready/mm6_mer1.glb"
/snap/bin/blender -b --factory-startup --threads 6 --python-exit-code 1 -P "$S/look_check.py" -- "$G" "$A/look.png" --turns '25,12;25,-12;-25,12;-25,-12' --size 404 > "$A/look.log"
/snap/bin/blender -b --factory-startup --threads 6 --python-exit-code 1 -P "$S/see_through.py" -- "$G" > "$A/see_through.txt"
