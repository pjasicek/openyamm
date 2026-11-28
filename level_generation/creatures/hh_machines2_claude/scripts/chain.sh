#!/usr/bin/env bash
# chain.sh <model> <layout> [ao|compose|finish]: AO bake -> compose -> finish.py, from the given step.
set -u
cd "$(dirname "$0")/.."
m=$1; l=$2; from=${3:-ao}
job=hm2_${m}_retex_v1
if [[ $from == ao ]]; then
  TAIL=4 ../../projects/hesper_hive/tools/slot.sh 16 scripts/retry_bl.sh bake_ao.py $m $l > work/ao_$m.log 2>&1 || { echo "AO $m failed"; exit 1; }
  from=compose
fi
if [[ $from == compose ]]; then
  python3 scripts/compose.py $m $l $job > work/compose_$m.log 2>&1 || { echo "compose $m failed"; exit 1; }
  tail -1 work/compose_$m.log
  from=finish
fi
python3 scripts/finish.py $m $l > work/finish_$m.log 2>&1; echo "finish $m rc=$?"
grep -E "far-LOD|wrote /" work/finish_$m.log | tail -2
