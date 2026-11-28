#!/usr/bin/env bash
# V-C2b-court: solve (optional) and apply the court motion fixes onto work/pre_motionfix/hh_noble.glb.
#   court_build.sh <out glb> [solve groups,comma] [apply groups,comma]
# Solves run in one heavy slot (tools/vc2_heavy.sh 16). Holster_L offset (court/holster.json) last.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_nobles_claude
R=/home/pjasicek/github/OpenYAMM
OUT=$1; SOLVE=${2:-}; APPLY=${3:-noble,ssekh,mraal,xith,gk,corpse}
if [ -n "$SOLVE" ]; then
  $R/level_generation/projects/hesper_hive/tools/vc2_heavy.sh 16 bash -c "
    for g in ${SOLVE//,/ }; do python3 $P/scripts/motion_fix_court.py solve $P/motion_fix_court_\$g.json || exit 1; done"
fi
cur=$P/work/pre_motionfix/hh_noble.glb; i=0
for g in ${APPLY//,/ }; do
  [ -f $P/court/motion_fix_$g.npz ] || { echo "skip $g (no npz)"; continue; }
  i=$((i+1)); nxt=$P/court/tmp_apply_$i.glb
  python3 $P/scripts/motion_fix_court.py apply $cur $nxt $P/court/motion_fix_$g.npz
  cur=$nxt
done
python3 $P/scripts/clip_edit.py $cur $OUT $P/court/holster.json
echo BUILT $OUT
