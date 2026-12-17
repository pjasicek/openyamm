#!/bin/bash
# The advanced classes' calibration run (RESULTS.md): cases for every solo build plus the Barbarian, Jarl and Marksman
# (adv_builds.py) and the party variants, the harness on every shard, the fights (advfight.py), the tables
# (adv_tables.py). Needs the work directory of setup_workdir.sh and the harness of ../harness/build.sh in it. A harness
# process takes under 0.1 GB; run the whole script under tools/heavy.sh 6.
#   STAGES (default 10,50,200,500,9999), DIFFS (default all eight), JOBS (default 6), BUILDS (SOLO_BUILDS of
#   gen_pool.py), VARIANTS (PARTY_VARIANTS, default base,barb,jarl,mk), SKIP_HARNESS=1 (fights and tables only).
set -e
D="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$D/../../../../.." && pwd)"
S="${SOLO_SIM_DIR:-$REPO/output/maw_solo_sim_advanced}"
export SOLO_SIM_DIR="$S"
SHARED="$D/../../scripts"
DIFFS="${DIFFS:-normal maw hard hell nightmare doom insanity madness}"
if [ "${SKIP_HARNESS:-0}" = "0" ]; then
    cd "$S"
    EXTRA_BUILDS=../advanced_classes/scripts/adv_builds.py SOLO_STAGES="${STAGES:-10,50,200,500,9999}" \
        SOLO_BUILDS="${BUILDS:-}" PARTY_VARIANTS="${VARIANTS:-base,barb,jarl,mk}" python3 "$SHARED"/gen_pool.py
    specs=""
    for dk in $DIFFS; do
        specs="$specs $(ls pool_${dk}_s[0-9].yml pool_${dk}_party_s[0-9].yml 2>/dev/null | sed 's/^pool_//; s/\.yml$//')"
    done
    echo $specs | tr ' ' '\n' | grep . | xargs -P "${JOBS:-6}" -I{} sh -c \
        'SOLO_SPEC=$PWD/pool_{}.yml SOLO_OUT=$PWD/pool_out_{}.jsonl ./solo_harness --test-case="solo harness" > pool_run_{}.log 2>&1'
    grep -h Status pool_run_*.log | sort | uniq -c
fi
cd "$S"
for dk in $DIFFS; do
    cat pool_out_${dk}_s[0-9].jsonl > pool_out_$dk.jsonl
    JOBS="${JOBS:-6}" python3 -I "$D"/advfight.py "$S" pool_out_$dk.jsonl
    if ls pool_out_${dk}_party_s[0-9].jsonl > /dev/null 2>&1; then
        cat pool_out_${dk}_party_s[0-9].jsonl > pool_out_${dk}_party.jsonl
        JOBS="${JOBS:-6}" python3 -I "$D"/advfight.py "$S" pool_out_${dk}_party.jsonl
    fi
done
python3 -I "$D"/adv_tables.py "$S" > "$S/adv_tables.md"
echo "tables in $S/adv_tables.md"
