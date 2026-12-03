#!/bin/bash
set -u
p=$(cd "$(dirname "$0")/.." && pwd)
run() { name=$1;shift; "$@" > "$p/review/logs/round2-$name.log" 2>&1; echo "$name $?" ; }
run measures python3 "$p/scripts/measure.py"
run browser bash "$p/scripts/browser.sh"
run game python3 "$p/scripts/game_tiers.py"
run switches python3 "$p/scripts/switches.py"
