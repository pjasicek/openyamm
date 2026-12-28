set -eu
S="$(dirname "$(realpath "$0")")"
export OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6
[ "${1:-}" = low ] || python3 "$S/head.py"
python3 "$S/skin_low.py"
python3 "$S/form.py"
python3 "$S/face_look.py" "$S/../work/low.npz" "$S/../work/tmp/face.png"
python3 "$S/body_look.py" "$S/../work/low.npz" "$S/../work/tmp/b"
