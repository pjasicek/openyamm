#!/usr/bin/env bash
# what is left for this PC after the lead's "go on": the eight texture points of the lead (hem, bake, mail, colour maps), LOD1 to LOD3 with more weight on brim and mouth, candidate, game pictures, switch film, sheets
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus; T=$P/work/tmp; L=$P/work/logs; export TMPDIR=$T/runs
# the lead's eight points: hem of the arm band (always from the accepted files), its raster and bake, rings from one picture each, then both colour maps by rules.py
set -e; unset M222_PAINT M222_MAPS M222_MESH BVH_SO
if [ -z "$PAINT_ONLY" ]; then      # PAINT_ONLY=1: mesh, bake and painted pictures stay as they are, only the colour rules changed
[ -d $P/work/frozen_before_hem ] || cp -r $P/work/frozen $P/work/frozen_before_hem; cp $P/work/frozen_before_hem/* $P/work/frozen/; bash $T/v.sh $P/scripts/hem.py $P/work/frozen
unset M222_PAINT M222_MAPS M222_MESH BVH_SO; for x in raster.py bake.py; do bash $P/../opus_wave/heavy3.sh 10 bash $T/v.sh $P/scripts/$x Body > $L/b_$x.log 2>&1; done; bash $T/v.sh $P/scripts/project.py trunk > $L/project_trunk.txt; bash $T/v.sh $P/scripts/project.py hips > $L/project_hips.txt; bash $T/v.sh $P/scripts/merge.py Body > $L/merge_Body.txt
fi
bash $P/../opus_wave/heavy3.sh 10 bash $T/v.sh $P/scripts/compose.py Body Head > $L/b_compose.log 2>&1; set +e; grep -v luma $L/b_compose.log
bash $T/v.sh $P/scripts/export.py | tail -1
[ -n "$PAINT_ONLY" ] && V= || V="LOD1 LOD2 LOD3"; bash $P/scripts/lods.sh $V > $L/b_lods.log 2>&1; echo "lods $?"; bash $P/scripts/candidate.sh > $L/b_cand.log 2>&1; echo "cand $?"
bash $P/scripts/stop_b_game.sh sb > $L/b_game.log 2>&1; grep -c "exit 0" $L/b_game.log; grep "FAILED\|load failed" $L/b_game.log
python3 -B $P/scripts/switch_film.py $P/work/switch mm7_m222 --mount=$P/work/cand/cooked 2>&1 | tail -6
python3 $P/scripts/stop_b_sheets.py sb | tail -1; bash $T/v.sh $P/scripts/gv.py all; TAIL=6 bash $P/scripts/final_gates.sh > $L/gates.log 2>&1
python3 $P/scripts/beside_sprite.py | tail -1; cp $P/work/switch/sheet.png $P/review/stop_b/game_switch_distance.png; sha256sum $P/export/mm7_m222.glb $P/export/mm7_m222_sword_opus.glb > $L/export_sums.txt; python3 -B $P/scripts/install_list.py; echo END
