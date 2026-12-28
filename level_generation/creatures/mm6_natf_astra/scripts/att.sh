# clips, clay model and the attack films; att.sh [Clip step views...]
set -eu
S="$(dirname "$(realpath "$0")")"
export OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6
python3 "$S/motion.py" > "$S/../work/tmp/m.log" 2>&1
grep -A14 "arm after" "$S/../work/tmp/m.log" | cut -c1-900
python3 "$S/export_clay.py" > /dev/null
python3 "$S/claude_film.py" export Attack "$S/../work/film/now_attack" > /dev/null
