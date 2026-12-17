#!/bin/bash
# The Marksman calibration (proposals/MARKSMAN_BLASTER_RESULTS.md): cases for every solo build plus the Marksman builds
# (marksman_builds.py) at the stages 10, 50, 200, 500 and the end of the run, the harness on every shard, the fights,
# the tables and the knob sweep.
# Needs a work directory with inv/, caps.txt, caps2.txt (with the Marksman line's CAPS lines from the harness's
# "solo caps"), monsters.json, route/route_<dk>.json and route/out_<dk>.jsonl (the curve run's output/maw_solo_sim_v2,
# solo routes only) and the harness built into it (harness/build.sh with SOLO_SIM_DIR set). Party routes are left out,
# so no party cases are made. A harness process takes under 0.1 GB, so the whole run fits a 6 GB cap:
#   SOLO_SIM_DIR=$PWD/output/maw_solo_sim_marksman2 tools/heavy.sh 6 devdocs/maw/solo_sim/scripts/run_marksman.sh
set -e
D="$(cd "$(dirname "$0")" && pwd)"
S="${SOLO_SIM_DIR:-$(cd "$D/../../../.." && pwd)/output/maw_solo_sim_marksman2}"
export SOLO_SIM_DIR="$S"
cd "$S"
EXTRA_BUILDS=marksman_builds.py SOLO_STAGES="${STAGES:-10,50,200,500,9999}" python3 "$D"/gen_pool.py
ls pool_*_s[0-9].yml | sed 's/^pool_//; s/\.yml$//' | xargs -P "${JOBS:-6}" -I{} sh -c \
  'SOLO_SPEC=$PWD/pool_{}.yml SOLO_OUT=$PWD/pool_out_{}.jsonl ./solo_harness --test-case="solo harness" > pool_run_{}.log 2>&1'
grep -h Status pool_run_*_s[0-9].log | sort | uniq -c
for dk in ${DIFFS:-normal maw hard hell nightmare doom insanity madness}; do
  cat pool_out_${dk}_s[0-9].jsonl > pool_out_$dk.jsonl
  JOBS="${JOBS:-6}" python3 "$D"/marksmanfight.py "$S" pool_out_$dk.jsonl
done
python3 "$D"/marksman_tables.py "$S" > marksman_tables.md
python3 "$D"/marksman_sweep.py "$S" > marksman_sweep.md
echo "tables in $S/marksman_tables.md and marksman_sweep.md"
