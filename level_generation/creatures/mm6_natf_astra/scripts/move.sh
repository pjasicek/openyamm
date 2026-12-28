set -eu
S="$(dirname "$(realpath "$0")")"
python3 "$S/motion.py"
python3 "$S/export_clay.py"
