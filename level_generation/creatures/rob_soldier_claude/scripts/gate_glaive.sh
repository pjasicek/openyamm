#!/usr/bin/env bash
# Shared gates of the candidate with the glaive on Xbase (gates_glaive.json) -> review/gates/shared_glaive/, then the
# prop rows against the installed halberd's run (review/gates/shared_halberd/).
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_soldier_claude
mkdir -p $P/review/gates/shared_glaive
cd $R    # run_creature_blender.sh takes the script path relative to the repo
tools/run_creature_blender.sh --token 9d9eb5b81b2e48e0b8d0c755cc0af12a level_generation/creatures/rob_soldier_claude/scripts/gates_blender.py \
    $P/export/rob_soldier.glb --config $P/gates_glaive.json --out $P/review/gates/shared_glaive | tail -1 || true
python3 $P/scripts/prop_rows.py $P/review/gates/shared_glaive/gates.json $P/review/gates/shared_halberd/gates.json
