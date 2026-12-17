#!/usr/bin/env bash
# L7 grip gate (grip_sheet_bip.py) on the viewer GLBs from grip_viewer_glbs.sh: installed and v2 body, spear (a) and
# glaive (b; c is the same body, clips and glaive). Output review/grip_audit/l7_<tag>_<tier>.{json,png,log}.
set -uo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude
O=$P/review/grip_audit
pids=()
for tag in installed v2; do
    for t in a b; do
        python3 "$P/scripts/grip_sheet_bip.py" "$O/viewer_glb/${tag}_${t}.glb" "$O/l7_${tag}_${t}" \
            --hand 'Bip01 R Hand' --finger 'Bip01 R ' --prop Xbase > "$O/l7_${tag}_${t}.log" 2>&1 &
        pids+=($!)
    done
done
rc=0
for p in "${pids[@]}"; do wait "$p" || rc=1; done
for tag in installed v2; do
    for t in a b; do
        echo "== $tag $t"
        cat "$O/l7_${tag}_${t}.log"
    done
done
exit $rc
