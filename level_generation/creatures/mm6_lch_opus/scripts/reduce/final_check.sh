#!/usr/bin/env bash
# final_check.sh <name> : every check on cand/<name>/mm6_lch.glb against the installed model of before the reduction -> work/logs/final_<name>.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; S=$P/scripts/reduce; N=$P/work/reduce/cand/$1/mm6_lch.glb; O=$P/work/reduce/before/source_mm6_lch.glb; V=$P/../lod_repair_claude/venv/bin/python; export OPENBLAS_NUM_THREADS=2
{ python3 -B $S/bench.py $P $N $1 --levels 3,2,1,0 --up
python3 -B $S/boots.py old2 $1 $P/work/reduce/sheets/boots_$1.png
python3 -B $S/compare.py $P old2 $1 --levels 3,2,1,0 --sheet $1
python3 -B $S/compare.py $P old2 $1 --pop --levels 3,2,1
python3 -B $P/../opus_wave/check_glb.py $N | grep "RESULT\|FAIL"
$V -B $S/mesh_gate.py $O $N | cut -c1-250
$V -B $P/../claude_shared/reduction_uv_audit.py $N $O 2>&1 | grep "LOD[0-3]" | cut -c1-110
python3 -B $S/same.py $O $N
for L in 3 2 1; do bash $S/see_seq.sh $N f$1_$L LOD$L > /dev/null; python3 $S/see_sum.py f$1_$L | cut -c1-500; done
echo ALLDONE; } > $P/work/logs/final_$1.log 2>&1
