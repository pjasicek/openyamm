#!/usr/bin/env bash
# Lane L6 head-set promotion of one family into export/rob_<f>.glb (coordinator, 2026-12-11): pre-heads export kept,
# head paints composed (rob_head prefix), build with the head set, far-LOD repair (grip_fix.sh re-applied), grip gate,
# reshoot + values, install gates, vs base, vs Maestro, facts, row. Heavy steps through heavyslot one at a time.
# Usage: promote_one.sh <family> <token> "<paints>" <a> <b> <c> "<head tiers>" <letters> <grip tag or -> <t>=<maestro> ...
set -uo pipefail
f=$1; T=$2; PAINTS=$3; PA=$4; PB=$5; PC=$6; HT=$7; LET=$8; GRIP=$9
shift 9
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
G=$P/review/gates/final
echo "== $f start $(date +%T)"
[ -f "$P/work/before/rob_${f}_pre_heads.glb" ] || cp -p "$P/export/rob_$f.glb" "$P/work/before/rob_${f}_pre_heads.glb"
sha256sum "$P/work/before/rob_${f}_pre_heads.glb"
for t in $HT; do
    bash "$S/l6_head_paint.sh" "$f" "$t" 2>&1 | grep -E "FINAL HEAD|Error|Traceback" | cut -c1-300
    python3 -c "import json; s = json.load(open('$P/textures/rob_head_${t}_compose.json'))['seam']; print('SEAM $f $t', s.get('mode'), s.get('lab_shift', s.get('gain')), 'face after', s.get('face_lab_after'))"
done
echo "== $f build $(date +%T)"
$S/heavyslot.sh 16 bash "$S/l6_build.sh" "$f" "$PAINTS" "$PA" "$PB" "$PC" 2>&1 | grep -E "HEAD SET|grip|Error|Traceback|^[0-9a-f]{64}" | cut -c1-300
echo "== $f lod $(date +%T)"
$S/heavyslot.sh 16 bash "$S/l6_lod.sh" "$f" 2>&1 | tail -5
if [ "$GRIP" != "-" ]; then
    echo "== $f grip gate $(date +%T)"
    R=$C/rise_of_baa/grip_audit/runs
    [ -f "$P/work/before/grip_${GRIP}_pre_heads.txt" ] || cp -p "$R/$GRIP.txt" "$P/work/before/grip_${GRIP}_pre_heads.txt"
    echo "before: $(tail -1 "$P/work/before/grip_${GRIP}_pre_heads.txt")"
    bash $C/rise_of_baa/grip_audit/work/run_one.sh "$GRIP"
fi
echo "== $f reshoot $(date +%T)"
NOBUILD=1 bash "$S/l6_reshoot.sh" "$f" "$T" "$PAINTS" "$PA" "$PB" "$PC" "$LET" 2>&1 | tail -2
for spec in "$@"; do python3 "$S/l6_value.py" "$f" "${spec%%=*}" "${spec#*=}" | tail -1 | cut -c1-200; done
echo "== $f gates $(date +%T)"
$S/heavyslot.sh 16 bash "$S/l6_gates.sh" "$f" "$T"
python3 "$S/l6_gate_vs_base.py" "$G/shared/gates.json" "$G/shared_base/gates.json" > "$G/vs_base.txt" 2>&1
head -1 "$G/vs_base.txt"
bash "$S/l6_vs_maestro.sh" "$f" "$@"
python3 "$S/l6_facts.py" "$f" > /dev/null
python3 "$S/l6_row_fill.py" "$f"
tail -1 "$G/check_viewer.log"
grep -E "Head_[A-C] |^rob_$f.glb [A-Za-z0-9]+_[A-C] " "$G/texq.log" | cut -c1-220
sha256sum "$P/export/rob_$f.glb"
echo "== $f done $(date +%T)"
