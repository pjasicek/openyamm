set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
/snap/bin/blender -b --factory-startup --threads 6 --python-exit-code 1 -P "$S/dump_body.py" > "$P/work/tmp/base.log"
python3 "$S/fit.py"
