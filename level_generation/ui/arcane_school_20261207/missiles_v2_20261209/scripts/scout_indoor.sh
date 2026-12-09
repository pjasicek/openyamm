#!/bin/bash
# Screenshots of a few MM6 dungeons' start positions, to pick a dark indoor backdrop for the missile captures.
R=/home/pjasicek/github/OpenYAMM
D=$R/level_generation/ui/arcane_school_20261207/missiles_v2_20261209
mkdir -p "$D/captures/scout"
for map in "$@"; do
    "$R/tools/heavy.sh" 6 "$R/tools/run_game.sh" --isolated "missiles_v2_scout_$map" --world mm6 --map "$map.blv" \
        --warmup 3 --seconds 10 --set "debug.screenshot_path=$D/captures/scout/$map.png" \
        --set debug.screenshot_delay_seconds=3 > "$D/captures/scout/$map.log" 2>&1
    echo "$map exit $?"
done
