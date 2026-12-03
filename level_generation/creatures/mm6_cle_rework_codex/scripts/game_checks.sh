#!/usr/bin/env bash
# Run inside heavyslot.sh 6 from the repository root.
set -euo pipefail
p=$(realpath "$(dirname "$0")/..")
root="$p/work/preview_assets"
out="$p/review/game/verified"
mkdir -p "$out"
export OPENYAMM_START_MINIMIZED=1
for filter in mm6_cleric_actor mm6_mm7_mm8_actor_models_build_every_binding; do
    OPENYAMM_REGRESSION_FILTER="$filter" build/game/openyamm --asset-root "$root" --world mm6 \
        --user-data "$p/work/game_user" --headless-run-regression-suite actors > "$out/$filter.log" 2>&1
    rg 'Regression suite summary: passed=[1-9][0-9]* failed=0' "$out/$filter.log"
done
for mode in exterior interior; do
    for art in model sprite before; do
        if [[ $mode == exterior ]]; then
            map=oute3.odm; pose=(--position -10900 -11919 220 --yaw-radians 0 --pitch-degrees 0)
            sed -e "s@^output_dir:.*@output_dir: $out/${mode}_$art@" -e 's/-12119/-12390/g; s/-11719/-11445/g; s/-8920 -11919 280/-8520 -11919 270/'  "$p/review/game/before.yml" > "$out/${mode}_$art.yml"
        else
            map=6d19.blv; pose=(--position 1900 -2938.578 -46.896 --yaw-radians 3.132 --pitch-degrees -14.868)
            cat > "$out/${mode}_$art.yml" <<YAML
output_dir: $out/${mode}_$art
exit: true
steps:
  - expect: gameplay
  - console: render freeze on
  - console: actor spawn 490 1 1200 -3070 -47 friendly
  - console: actor spawn 491 1 1200 -2935 -47 friendly
  - console: actor spawn 492 1 1200 -2800 -47 friendly
  - wait: 0.1
  - capture: clerics_abc
YAML
        fi
        enabled=true
        artroot="$root"
        [[ $art == model ]] || artroot="$p/work/control_assets"
        [[ $art != sprite ]] || enabled=false
        ./tools/run_game.sh --isolated "cle-a4-${mode}-$art" --world mm6 --map "$map" --assets "$artroot" \
            "${pose[@]}" --set "debug.actor_models=$enabled" --set debug.immortal=true \
            --set "debug.menu_input_tour_path=$out/${mode}_$art.yml" --warmup 1 --seconds 40 > "$out/${mode}_$art.log" 2>&1
        test -s "$out/${mode}_$art/clerics_abc.png"
    done
done
sha256sum "$root/worlds/mm6/models/mm6_cle.glb" "$root/worlds/mm6/models/mm6_cle_staff.glb" > "$out/cooked.sha256"

