#!/bin/bash
# Wait until build/game/openyamm is newer than the broken 16:08 link and no cmake build runs, then run the
# all-worlds actor-model validation through the heavy slot. Log: n/work/validate_actor_models.log
set -u
REPO=/home/pjasicek/github/OpenYAMM
BIN=$REPO/build/game/openyamm
N=$REPO/level_generation/creatures/rob_spider_claude/n
M0=$1   # mtime (epoch) of the broken binary
for i in $(seq 1 240); do
    M=$(stat -c %Y "$BIN" 2>/dev/null || echo 0)
    if [ "$M" != "$M0" ] && ! pgrep -f "cmake --build $REPO/build " > /dev/null; then
        break
    fi
    sleep 30
done
echo "binary mtime $(stat -c %y "$BIN") at $(date +%H:%M)"
"$REPO/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 6 \
    bash "$REPO/level_generation/creatures/rise_of_baa/scripts/validate_actor_models.sh" "$N/work/validate_actor_models.log"
echo "validate done $(date +%H:%M)"
tail -5 "$N/work/validate_actor_models.log"
