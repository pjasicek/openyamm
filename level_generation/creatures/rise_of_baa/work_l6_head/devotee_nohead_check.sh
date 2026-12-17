#!/usr/bin/env bash
# Devotee no-head build into work/ (no head maps under rob_head yet), against the current export (806be5e5...):
# glb_diff.py and a per-mesh comparison. The export also went through the far-LOD repair; the build does not.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_devotee_claude
W=$C/rise_of_baa/work_l6_head
sha256sum "$P/export/rob_devotee.glb"
L6_TAG=_nhchk L6_OUT=$P/work/rob_devotee_nohead_check.glb L6_CUT_REPORT=$P/work/cut_report_nhchk.json \
    $S/heavyslot.sh 16 bash $S/l6_build.sh devotee a a a a 2>&1 | tail -3
echo "== glb_diff export vs check"
python3 $P/scripts/glb_diff.py "$P/export/rob_devotee.glb" "$P/work/rob_devotee_nohead_check.glb"
echo "glb_diff exit $?"
echo "== meshcmp export vs check"
python3 $W/meshcmp.py "$P/export/rob_devotee.glb" "$P/work/rob_devotee_nohead_check.glb" "$P/scripts"
echo "== meshcmp pre-lodrepair vs check"
python3 $W/meshcmp.py "$P/work/before/rob_devotee_pre_lodrepair.glb" "$P/work/rob_devotee_nohead_check.glb" "$P/scripts"
diff -q "$P/review/cut_pieces_report.json" "$P/work/cut_report_nhchk.json" && echo "cut report same"
