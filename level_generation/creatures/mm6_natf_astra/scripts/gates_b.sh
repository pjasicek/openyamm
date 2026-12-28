# STOP B gates on ready/, results in review/claude/stop_b2/gates: movement, contact, head turns, holes, coverage, limbs, texture
S="$(dirname "$(realpath "$0")")"
export NATF_DIR=ready NATF_REPORT=claude/stop_b2/gates OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
D="$S/../review/claude/stop_b2/gates"; mkdir -p "$D"
bash "$S/test.sh" > "$D/gates.txt" 2>&1 &
a=$!
python3 "$S/turn.py" > "$D/turn_log.txt" 2>&1; echo "turn $?"
python3 "$S/contact.py" > "$D/contact_log.txt" 2>&1; echo "contact $?"
python3 "$S/hits.py" "$D/contact.csv" > "$D/contact_summary.txt" 2>&1; echo "hits $?"
python3 "$S/limbs.py" ready > "$D/limbs.txt" 2>&1; echo "limbs $?"
python3 "$S/face_free.py" "$S/../ready/mm6_natf.glb" > "$D/face_free.txt" 2>&1; echo "face_free $?"
NATF_BEFORE=work/stop_b_keep/export NATF_DIR=export python3 "$S/bare.py" > "$D/bare_skin.txt" 2>&1; echo "bare $?"
python3 "$S/texture_quality.py" "$S"/../ready/*.glb --json "$D/texture_quality.json" > "$D/texture_quality.txt" 2>&1; echo "texture_quality $?"
wait "$a"; cat "$D/gates.txt"
bash "$S/test_mesh.sh"; echo "see_through and look_check $?"
