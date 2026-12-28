# contact test of the clips named, listed
S="$(dirname "$(realpath "$0")")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NATF_REPORT=claude/gates
python3 "$S/contact.py" "$@" 2>&1 | grep floor | cut -c1-400
python3 "$S/hits.py" "$S/../review/claude/gates/contact.csv" | grep -v "{'panel_x': [0-9]*}"
