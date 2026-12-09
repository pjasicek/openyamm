#!/bin/bash
# Runs the survey screenshot tours, one isolated game per map, one after the other.
# usage: bash run_tours.sh [stem ...]   (default: oute3 outc2)
REPO=/home/pjasicek/github/OpenYAMM
HERE=$REPO/level_generation/projects/arcane_guilds/survey/mm6
stems=("$@")
if [ ${#stems[@]} -eq 0 ]; then
    stems=(oute3 outc2)
fi
for stem in "${stems[@]}"; do
    mkdir -p "$HERE/pictures/raw/$stem"
    "$REPO/tools/heavy.sh" 6 "$REPO/tools/run_game.sh" --isolated "arcane-survey-$stem" --world mm6 --map "$stem.odm" \
        --warmup 6 --seconds 120 \
        --set "debug.screenshot_tour_path=$HERE/captures/tour_$stem.yml" > "$HERE/captures/run_$stem.log" 2>&1
    echo "$stem exit $?"
done
