#!/usr/bin/env bash
# build.sh <tag> <budgets as JSON> [levels to take from another folder: from=<folder> LOD1 S0 ...]: lods.py with other budgets -> work/reduce/build_<tag>/ and work/reduce/cand/<tag>/mm7_m218.glb. The export stays.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; t=$1; export LODSET=$2 LODW=work/reduce/build_$t LODOUT=$P/work/reduce/cand/$t/mm7_m218.glb; mkdir -p "$P/$LODW" "$P/work/reduce/cand/$t"
if [[ ${3:-} == from=* ]]; then f=$P/${3#from=}; cp "$f/near.glb" "$f/one.glb" "$P/$LODW/"; for k in "${@:4}"; do cp "$f/$k.npz" "$P/$LODW/$k.npz"; done; fi
bash "$P/scripts/lods.sh" ${LODNAMES:-} > "$P/work/reduce/build_$t.log" 2>&1; echo "build $t exit $?"; grep "triangles\|Error" "$P/work/reduce/build_$t.log"
