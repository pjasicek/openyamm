set -eu
S="$(dirname "$(realpath "$0")")"
export OMP_NUM_THREADS=1
bash "$S/sculpt.sh"
bash "$S/final.sh"
