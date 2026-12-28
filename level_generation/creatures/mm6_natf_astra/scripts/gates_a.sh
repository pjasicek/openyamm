# STOP A gates on export/, results in review/claude/gates
S="$(dirname "$(realpath "$0")")"
export NATF_REPORT=claude/gates OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
D="$S/../review/claude/gates"
bash "$S/test.sh" > "$D/gates.txt" 2>&1 &
a=$!
python3 "$S/turn.py" > "$D/turn_log.txt" 2>&1; echo "turn $?"
bash "$S/contact_list.sh" > "$D/contact_summary.txt" 2>&1; echo "contact $?"
wait "$a"
bash "$S/test_mesh.sh"; echo "see_through and look_check $?"
