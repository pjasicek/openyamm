#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
for v in "$@"; do
 root="$p/work/roots/$v"
 for place in outdoor indoor; do
    out="$p/review/game/${place}_$v"
    mkdir -p "$out"
    if [[ $place == outdoor ]]; then
        map=oute3.odm; pose=(--position -9728 -11319 161 --yaw-radians 1.570796327 --pitch-degrees 4)
    else
        map=6d19.blv; pose=(--position 1900 -2938.578 -46.896 --yaw-radians 3.132 --pitch-degrees 1)
    fi
    python3 - "$out" "$place" <<'PY'
import sys,yaml
from pathlib import Path
out=Path(sys.argv[1]);outdoor=sys.argv[2]=='outdoor'
steps=[{'expect':'gameplay'},{'console':'render freeze on'},{'console':'render hud off'}]
for j,id in enumerate([556,557,558]):
    xyz=f'{-9728+(j-1)*265} -10550 161' if outdoor else f'1190 {-2939+(j-1)*255} -47'
    steps.append({'console':f'actor spawn {id} 1 {xyz} friendly'})
steps += [{'wait':.25},{'capture':'tiers'}]
(out/'tour.yml').write_text(yaml.safe_dump(dict(exit=True,output_dir=str(out),steps=steps),sort_keys=False))
PY
    tools/run_game.sh --isolated "a10-hrp-$place-$v" --assets "$root" --world mm6 --map "$map" "${pose[@]}" \
      --set video.resolution=1600x900 --set gameplay.enemy_health_bars=off --set debug.actor_models=true \
      --set "debug.menu_input_tour_path=$out/tour.yml" --warmup 0 --seconds 16 > "$out/launcher.log" 2>&1
    run=$(sed -n 's/^Isolated run: //p' "$out/launcher.log")
    test -s "$out/tiers.png"
    cp "$run/run.json" "$run/game.log" "$out/"
 done
done
