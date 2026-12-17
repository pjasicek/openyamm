#!/usr/bin/env bash
# Lane L9: new body layouts (uv.py out=uv_rob1, texpass.json of each project) one family after another, each through
# the heavy slot, then layout_check.py. A family that already has work/uv_rob1.npz is skipped (uv.py refuses anyway).
#   l9_uv_queue.sh <family> [<family> ...]     log per family: <project>/work/uv_rob1.log
R=/home/pjasicek/github/OpenYAMM
for fam in "$@"; do
    P=$R/level_generation/creatures/rob_${fam}_claude
    if [[ -f $P/work/uv_rob1.npz ]]; then echo "$fam: layout exists"; continue; fi
    TOKEN=$(python3 -c "import json;print(json.load(open('$P/work/LEASE.txt'))['token'])")
    (
        cd $R
        level_generation/creatures/rise_of_baa/scripts/heavyslot.sh 16 tools/run_creature_blender.sh --token $TOKEN \
            level_generation/creatures/rob_${fam}_claude/scripts/uv.py out=uv_rob1 2>&1 | tail -3
        cd $P/scripts && python3 layout_check.py ../work/uv_rob1.npz
    ) > $P/work/uv_rob1.log 2>&1
    echo "$fam: $(tail -2 $P/work/uv_rob1.log | tr '\n' ' ')"
done
