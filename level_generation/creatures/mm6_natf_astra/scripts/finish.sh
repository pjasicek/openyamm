set -eu
S="$(dirname "$(realpath "$0")")"
bash "$S/shape.sh" > "$S/../work/shape.txt"
bash "$S/verify.sh"
