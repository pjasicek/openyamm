#!/usr/bin/env bash
# Lane L10 install of rob_plate_woman (orchestrator: "install rob_plate_woman", 2026-12-11): the three tier GLBs and
# their swords through tools/install_model.py --engine (engine sources compared byte for byte with the exports), the
# normal-map cook sidecars (rob_normal_sidecars_install.sh, filter rob_plate_woman*), the binding block and composite
# rows (install_rows_pw.py), the family viewer rebuilt from the engine copies (rob_review_viewer.py plate_woman_n) and
# checked, check_composite.mjs, then the all-worlds actor-model validation (validate_after_build.sh).
# Usage: install_pw.sh "<numbers>" "<summary>"
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
P=$repo/level_generation/creatures/rob_plate_woman_n_claude
ROB=$repo/level_generation/creatures/rise_of_baa
I=$P/work/install; mkdir -p $I/stage $I/cook_logs
names="rob_plate_woman rob_plate_woman_b rob_plate_woman_c rob_plate_woman_sword rob_plate_woman_b_sword rob_plate_woman_c_sword"
: > $I/sha256.txt
for n in $names; do
  echo "== install $n"
  python3 $repo/tools/install_model.py $P/export/$n.glb --engine 2>&1 | tail -3
  e=$(sha256sum $P/export/$n.glb | cut -c1-64); s=$(sha256sum $repo/assets_source/engine/models/$n.glb | cut -c1-64)
  echo "$e  $n.glb export / source $s" | tee -a $I/sha256.txt
  [[ "$e" == "$s" ]] || { echo "SOURCE DIFFERS $n"; exit 1; }
done
echo "== cook sidecars"
bash $ROB/scripts/rob_normal_sidecars_install.sh $I/stage 'rob_plate_woman*'
echo "== rows"
python3 $P/scripts/install_rows_pw.py "$1" "$2"
echo "== family viewer"
python3 $ROB/scripts/rob_review_viewer.py plate_woman_n 2>&1 | tail -3
timeout 600 node $repo/level_generation/creatures/claude_shared/check_viewer.mjs \
  "http://127.0.0.1:8912/level_generation/creatures/rob_plate_woman_n_claude/review/viewer/" 300 > $I/check_viewer.log 2>&1
echo "check_viewer exit $?"; tail -3 $I/check_viewer.log
echo "== composite"
timeout 900 node $ROB/scripts/check_composite.mjs "http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/" 40 \
  > $I/check_composite.json 2> $I/check_composite.err
echo "check_composite exit $?"
echo "== validation"
bash $ROB/scripts/validate_after_build.sh $I/validate.log
tail -5 $I/validate.log
echo INSTALLDONE
