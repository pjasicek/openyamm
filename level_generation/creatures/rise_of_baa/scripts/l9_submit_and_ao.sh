#!/usr/bin/env bash
# Lane L9: submit a family's body retextures (scripts/submit_bodies.sh, once, polls, downloads), then bake AO on its
# layout through the heavy slot (bake_ao.py -> textures/tp_ao_2k.png).
#   l9_submit_and_ao.sh <family> <tiers...>      logs: <project>/work/submit.log, <project>/work/ao.log
R=/home/pjasicek/github/OpenYAMM
fam=$1; shift
P=$R/level_generation/creatures/rob_${fam}_claude
TOKEN=$(python3 -c "import json;print(json.load(open('$P/work/LEASE.txt'))['token'])")
bash $P/scripts/submit_bodies.sh $TOKEN "$@" > $P/work/submit.log 2>&1
echo "$fam submit: $(grep -c SUCCEEDED $P/work/submit.log) succeeded lines"
if [[ ! -f $P/textures/tp_ao_2k.png ]]; then
    cd $R
    level_generation/creatures/rise_of_baa/scripts/heavyslot.sh 16 tools/run_creature_blender.sh --token $TOKEN \
        level_generation/creatures/rob_${fam}_claude/scripts/bake_ao.py > $P/work/ao.log 2>&1
    echo "$fam ao: $(ls $P/textures/tp_ao_2k.png 2>&1)"
fi
