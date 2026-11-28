#!/usr/bin/env bash
# Lane KS: run the death tours (make_tours.py) on the Hesper root with build-hesper, one half after another.
#   tests/ks_deaths/run.sh <out_dir>     captures in <out_dir>/a and <out_dir>/b, game logs beside them
set -eu
REPO=/home/pjasicek/github/OpenYAMM
out=$(realpath -m "$1"); here=$(dirname "$(realpath "$0")")
python3 "$here/make_tours.py" "$out"
cd "$REPO"
for half in a b; do
  mkdir -p "$out/$half"
  SDL_AUDIODRIVER=dummy timeout 600 level_generation/projects/hesper_hive/tools/slot.sh 6 ./tools/run_game.sh \
    --isolated "ks-deaths-$half" --assets output/hesper_hive/root --binary build-hesper/game/openyamm \
    --world hesper --map hh_kreegfall.odm --set debug.immortal=true --warmup 0 --seconds 240 \
    --set video.resolution=1280x720 --set video.window_mode=windowed \
    --set "debug.menu_input_tour_path=$out/tour_$half.yml" > "$out/$half/launcher.log" 2>&1 || true
  record=$(sed -n 's/^Isolated run: //p' "$out/$half/launcher.log" | tail -1)
  cp "$record/game.log" "$out/$half/game.log"
done
