set -eu
S=$(dirname "$0")
P=$(dirname "$S")
R=$P/review/stop_a
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/mpfb.py" > "$R/mpfb.txt"
