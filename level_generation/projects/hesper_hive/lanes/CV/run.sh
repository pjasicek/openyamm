#!/usr/bin/env bash
# Lane CV: the Blaster Cannon capture tours (make_tours.py) on the Hesper root with build-hesper, one after another.
#   lanes/CV/run.sh <out_dir> [place ...]     captures in <out_dir>/<place>/, game logs beside them
#   CV_GAME=<binary> picks another game binary (default build-hesper/game/openyamm), CV_ROOT another asset root.
set -eu
REPO=/home/pjasicek/github/OpenYAMM
out=$(realpath -m "$1"); shift
here=$(dirname "$(realpath "$0")")
places=("$@"); [ ${#places[@]} -gt 0 ] || places=(outdoor indoor)
python3 "$here/make_tours.py" "$out"
cd "$REPO"
for place in "${places[@]}"; do
  case $place in outdoor) map=hh_kreegfall.odm; world=hesper ;; indoor) map=d06.blv; world=mm8 ;; esac
  mkdir -p "$out/$place"
  SDL_AUDIODRIVER=dummy timeout 1800 level_generation/projects/hesper_hive/tools/slot.sh 6 ./tools/run_game.sh \
    --isolated "cv-cannon-$place" --assets "${CV_ROOT:-output/hesper_hive/root}" \
    --binary "${CV_GAME:-build-hesper/game/openyamm}" \
    --world "$world" --map "$map" --set debug.immortal=true --set debug.time_scale=0.35 --warmup 0 --seconds 150 \
    --set video.resolution=1280x720 --set video.window_mode=windowed \
    --set "debug.menu_input_tour_path=$out/tour_$place.yml" > "$out/$place/launcher.log" 2>&1 || true
  record=$(sed -n 's/^Isolated run: //p' "$out/$place/launcher.log" | tail -1)
  [ -n "$record" ] && cp "$record/game.log" "$out/$place/game.log" || true
done
