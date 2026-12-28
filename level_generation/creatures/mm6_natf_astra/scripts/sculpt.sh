set -eu
S="$(dirname "$(realpath "$0")")"
python3 "$S/detail.py"
python3 "$S/palm.py"
python3 "$S/sculpt_views.py"
python3 "$S/face_section.py"
