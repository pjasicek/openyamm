#!/usr/bin/env bash
# final_check.sh <name> <cutlass.glb> : every check on cand/<name>/mm8_m412.glb against the installed model -> work/reduce/logs/final_<name>.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; S=$P/scripts/reduce; L=$P/../mm6_lch_opus/scripts/reduce; W=$P/work/reduce; N=$W/cand/$1/mm8_m412.glb; O=$W/before/source_mm8_m412.glb; V=$P/../lod_repair_claude/venv/bin/python; export OPENBLAS_NUM_THREADS=2
{ python3 -B $L/bench.py $P $N $1 --levels 3,2,1 --up --weapon mm8_m412_cutlass.glb=$2
python3 -B $L/compare.py $P old $1 --levels 3,2,1 --sheet $1; python3 -B $L/compare.py $P old $1 --pop --levels 3,2,1
python3 -B $P/../opus_wave/check_glb.py $N | grep "RESULT\|FAIL"; python3 -B $P/../opus_wave/check_glb.py $2 | grep "RESULT\|FAIL"
$V -B $L/mesh_gate.py $O $N | cut -c1-280; $V -B $P/../claude_shared/reduction_uv_audit.py $N $O 2>&1 | grep "LOD[0-3]" | cut -c1-130; python3 -B $L/same.py $O $N
bash $S/close.sh $O oldclose $W/before/source_mm8_m412_cutlass.glb; bash $S/close.sh $N $1 $2; $V -B $S/shad.py $O $N
for l in 3 2 1; do bash $S/see_seq.sh $N $1$l LOD$l; done; echo ALLDONE; } > $W/logs/final_$1.log 2>&1
