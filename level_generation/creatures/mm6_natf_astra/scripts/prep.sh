set -eu
S="$(dirname "$(realpath "$0")")"
C="$(dirname "$(dirname "$S")")"
python3 "$S/body.py"
python3 "$S/cage.py"
"$C/claude_shared/meshlab_venv/bin/python" "$S/reduce.py" "$S/../work/q.npz"
"$C/claude_shared/gltf_venv/bin/python" "$S/donor.py" lomm/SOLDIER mm9/GUARD mm9/CLANSOLDIER
