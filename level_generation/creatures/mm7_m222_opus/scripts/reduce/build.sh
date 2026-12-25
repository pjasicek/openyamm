#!/usr/bin/env bash
# build.sh <tag> <budgets as JSON> <folder with the collapses>: lods.py with these budgets -> work/reduce/cand/<tag>/mm7_m222.glb. The export stays.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus; t=$1; W=$P/work/reduce/build_$t; mkdir -p "$W/maps" "$P/work/reduce/cand/$t"; cp "$3"/*.npz "$3"/near.glb "$3"/one.glb "$W/"
LODSET=$2 LODW=work/reduce/build_$t LODOUT=$P/work/reduce/cand/$t/mm7_m222.glb bash "$P/scripts/reduce/l.sh" lods.py > "$P/work/reduce/build_$t.log" 2>&1; echo "build $t exit $?"; grep "triangles\|Error\|painted\|charts" "$P/work/reduce/build_$t.log"
