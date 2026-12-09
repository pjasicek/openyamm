#!/usr/bin/env bash
# Smart Topology (5 credits) for each named design whose Meshy master exists, four jobs at a time; each job is
# logged in hesper_hive/SPENDING.md by meshy_job.sh. Usage: scripts/meshy_batch.sh <design> [...]
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$here"
run() {
    d=$1
    [ -f meshy/$d/references_hd/00_three_quarter.png ] || { echo "$d: no master"; return; }
    python3 -I scripts/hhitem.py st-request $d > /dev/null
    bash scripts/meshy_job.sh ${d}_st_v1 image-to-3d 5 "Smart Topology untextured, ground item $d" > work/meshy_$d.log 2>&1 \
        && echo "$d OK" || echo "$d FAILED"
}
export -f run
printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'run {}'
