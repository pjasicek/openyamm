# all.sh [low]: shape, rig, clips and clay model in one go
set -eu
S="$(dirname "$(realpath "$0")")"
export OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6
[ "${1:-}" = low ] && { python3 "$S/skin_low.py" > /dev/null; python3 "$S/form.py"; }
python3 "$S/rig_mesh.py"
[ -f "$S/../work/donor_OLD.npz" ] || python3 "$S/old_donor.py"
python3 "$S/motion.py"
python3 "$S/export_clay.py" | tail -4
