#!/usr/bin/env bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$project/../../.." && pwd)
case "$1" in
outside) map=oute3.odm; pos=(-9728 -11319 161); yaw=1.570796327; pitch=-2 ;;
inside) map=6d19.blv; pos=(1685 -2935 -46.896); yaw=3.14159265; pitch=-3 ;;
esac
out="$project/review/$1"
mkdir -p "$project/work/tmp"
cd "$repo"
TMPDIR="$project/work/tmp" output/xeen_model_remake/heavyslot.sh 6 tools/run_game.sh --isolated "pfem-new-$1" \
    --assets "$project/work/game-root" --world mm6 --map "$map" --position "${pos[@]}" --yaw-radians "$yaw" \
    --pitch-degrees "$pitch" --warmup 0 --seconds 35 --set video.resolution=1600x900 --set gameplay.enemy_health_bars=off \
    --set debug.actor_models=true --set "debug.menu_input_tour_path=$out/tour.yml" >"$out/run.log" 2>&1
record=$(sed -n 's/^Run record: //p' "$out/run.log")
cp "$record" "$out/run.json"
