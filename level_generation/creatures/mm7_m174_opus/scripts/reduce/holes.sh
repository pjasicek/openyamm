#!/usr/bin/env bash
# holes.sh <LOD0..3> <tag>...: see-through rays of one level on every frame of every clip (see_all.py); tag old = work/before_reduce. One line per model, the logs in work/reduce/holes/. One heavy job, six processes inside.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m174_opus; W=$P/work/reduce
if [[ ${1:-} != inside ]]; then exec bash $C/opus_wave/heavy3.sh 6 bash $P/scripts/reduce/holes.sh inside "$@"; fi
shift; l=$1; shift; mkdir -p $W/holes; export TMPDIR=$W/tmp OPENBLAS_NUM_THREADS=1
for t in "$@"; do for c in "Attack Hit" Cast "Dead Death" Fidget Standing "Running Walking"; do echo "$t|$l|$c"; done; done | xargs -d '\n' -P 6 -I{} bash -c 'IFS="|" read -r t l c <<< "{}"; G='$W'/$t/mm7_m174.glb; [[ $t == old ]] && G='$P'/work/before_reduce/mm7_m174.glb; /snap/bin/blender --background --factory-startup --threads 1 --python '$P'/scripts/reduce/see_all.py -- $G $l $c > "'$W'/holes/${t}_${l}_${c// /_}.log" 2>&1'
for t in "$@"; do printf "$l $t: "; for c in Attack_Hit Cast Dead_Death Fidget Standing Running_Walking; do grep -h "rays" $W/holes/${t}_${l}_$c.log | awk -v c=$c '{printf "%s %s  ", c, $6}'; done; cat $W/holes/${t}_${l}_{Attack_Hit,Cast,Dead_Death,Fidget,Standing,Running_Walking}.log | grep "rays" | awk '{s+=$6; r+=$4} END {print " all", s, "of", r}'; done
