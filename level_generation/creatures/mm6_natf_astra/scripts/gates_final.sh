# All gates of the last round on one folder with the final files (default work/cand/ready, the bytes that go into ready/): results in review/claude/final/gates
S="$(dirname "$(realpath "$0")")"; P="$(dirname "$S")"
export NATF_DIR="${1:-work/cand/ready}" NATF_REPORT=claude/final/gates OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
D="$P/review/claude/final/gates"; mkdir -p "$D"; M="$P/$NATF_DIR"
bash "$S/test.sh" > "$D/gates.txt" 2>&1 &
a=$!
python3 "$S/turn.py" > "$D/turn_log.txt" 2>&1; echo "turn $?"
python3 "$S/contact.py" > "$D/contact_log.txt" 2>&1; echo "contact $?"
python3 "$S/hits.py" "$D/contact.csv" > "$D/contact_summary.txt" 2>&1; echo "hits $?"
python3 "$S/limbs.py" "$NATF_DIR" > "$D/limbs.txt" 2>&1; echo "limbs $?"
python3 "$S/face_free.py" "$M/mm6_natf.glb" > "$D/face_free.txt" 2>&1; echo "face_free $?"
NATF_BEFORE=work/stop_b2_keep/export NATF_DIR=export python3 "$S/bare.py" > "$D/bare_skin.txt" 2>&1; echo "bare $?"
NATF_DIR=export python3 "$S/cover.py" "$P/work/tmp/exp_oldshape/mm6_natf.glb" "$P/export/mm6_natf.glb" --noarm > "$D/cover.txt" 2>&1; echo "cover $?"
NATF_DIR=export python3 "$S/cover_lods.py" "$P/work/tmp/exp_oldshape/mm6_natf.glb" "$P/export/mm6_natf.glb" "$M/mm6_natf.glb" > "$D/cover_lods.txt" 2>&1; echo "cover_lods $?"
python3 "$P/../opus_wave/work/forearm_turn.py" "$M/mm6_natf.glb" > "$D/forearm_turn.txt" 2>&1; echo "forearm_turn $?"
python3 "$S/texture_quality.py" "$M"/*.glb --json "$D/texture_quality.json" > "$D/texture_quality.txt" 2>&1; echo "texture_quality $?"
wait "$a"; cat "$D/gates.txt"
