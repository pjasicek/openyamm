set -eu
S="$(dirname "$(realpath "$0")")"
python3 "$S/form.py"
python3 "$S/rig_mesh.py"
python3 "$S/old_donor.py"
