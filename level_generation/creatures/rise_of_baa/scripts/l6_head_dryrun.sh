#!/usr/bin/env bash
# Lane L6: end-to-end side build of a family's 1K head set into work/ only (export/ untouched), two modes:
#   L6_HEAD_MODE=standin (default, no credits): stand-in head paints (the body's Meshy paint carried onto the head
#     layout, l6_head_standin.py) composed under the prefix standin_head; output under work/head_dryrun/;
#   L6_HEAD_MODE=meshy: the real head retextures meshy/retexture_head_<t>_v1 composed under the prefix review_head (not
#     rob_head, so the normal build's head switch stays off until the coordinator promotes them with
#     l6_head_paint.sh <f> <t>); output under work/head_review/.
# Then the head build (l6_build.sh with L6_HEAD_PREFIX, L6_TAG, L6_OUT, L6_CUT_REPORT), the normal build's 2K body
# finals checked unchanged by sha256 (the head build writes rob_<p>_final1k_*), a scratch viewer
# (l6_head_dryrun_viewer.py: <dir>/review/viewer/, not review/viewer/), check_viewer.mjs, head shots, neck close-ups
# (l6_neck_shots.py) and a sheet review/head_<mode>_sheet.png. The seam's skin Lab per tier is printed (SEAM lines).
# Run through heavyslot.sh 16.
# Usage: [L6_HEAD_MODE=meshy] l6_head_dryrun.sh <family> "<paints>" <a> <b> <c> "<head tiers>"
set -euo pipefail
f=$1; PAINTS=$2; PA=$3; PB=$4; PC=$5; HT=$6
MODE=${L6_HEAD_MODE:-standin}
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
if [ "$MODE" = meshy ]; then SUB=head_review; PFX=review_head; TAG=_hr; else SUB=head_dryrun; PFX=standin_head; TAG=_hd; fi
D=$P/work/$SUB
mkdir -p "$D/export" "$D/shots"
T=$P/textures
before=$(for p in $PAINTS; do sha256sum $T/rob_${p}_final_*.png; done)
for t in $HT; do
    if [ "$MODE" = meshy ]; then
        job=meshy/retexture_head_${t}_v1
    else
        python3 "$S/l6_head_standin.py" "$f" "$t" | tail -1
        job=work/head_standin_$t
    fi
    bash "$S/l6_head_paint.sh" "$f" "$t" "$job" "$PFX"
    python3 -c "import json; s = json.load(open('$T/${PFX}_${t}_compose.json'))['seam']; print('SEAM $f $t', s.get('mode'), s.get('reference'), 'pairs', s.get('skin_pairs'), 'shift/gain', s.get('lab_shift', s.get('gain')), 'face before', s.get('face_lab_before'), 'face after', s.get('face_lab_after'), 'neck before', s.get('neck_seam_lab_before'), 'neck after', s.get('neck_seam_lab_after'))"
done
L6_HEAD_PREFIX=$PFX L6_TAG=$TAG L6_OUT=$D/export/rob_$f.glb L6_CUT_REPORT=$D/cut_pieces_report.json \
    bash "$S/l6_build.sh" "$f" "$PAINTS" "$PA" "$PB" "$PC" > "$D/build.log" 2>&1 || { tail -30 "$D/build.log"; exit 1; }
grep -E "HEAD SET|projected|transferred|head paint|WROTE|^[0-9a-f]{64}" "$D/build.log" | cut -c1-200 || true
# the head build writes its 1K body finals as rob_<p>_final1k_*: the 2K rob_<p>_final_* must be unchanged
after=$(for p in $PAINTS; do sha256sum $T/rob_${p}_final_*.png; done)
[ "$before" = "$after" ] && echo "2K body finals untouched (sha256 equal)" || echo "WARNING 2K body finals changed"
python3 "$C/rise_of_baa/work_l6_head/probe_structure.py" "$f" "$D/export/rob_$f.glb" | grep -E "^mesh|Head" | cut -c1-220 || true
bash "$S/l6_head_review_shots.sh" "$f" "$SUB"
