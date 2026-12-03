#!/bin/bash
set -eu
bash scripts/checks.sh
bash scripts/game_runs.sh
bash scripts/combat.sh
p="$PWD"; repo=$(cd ../../.. && pwd)
for label in xeen xeen_cast_fixture; do
  root="$p/work/roots/after"; if [[ $label == xeen_cast_fixture ]]; then root="$p/work/roots/xeen_cast_fixture"; fi
  out="$p/review/game/$label"
  python3 - "$out" <<'PY'
from pathlib import Path
import sys,yaml
p=Path(sys.argv[1])
steps=[{'console':'render hud off'},{'console':f'arena load {p}/combat.arena.yml'},{'console':'arena overlay off'}]
for j in range(12):
    steps.extend([{'wait':.085},{'capture':f'combat_{j:02d}'}])
(p/'burst.yml').write_text(yaml.safe_dump(dict(output_dir=str(p),exit=True,steps=steps),sort_keys=False))
PY
  "$repo/tools/run_game.sh" --isolated "a15-release-$label" --binary "$repo/build/game/openyamm" --assets "$root" --world xeen --map xeen_x1.odm --position -5888 7900 640 --yaw-radians 4.71238898 --pitch-degrees 3 --warmup 0 --seconds 14 --set video.resolution=1280x720 --set debug.actor_models=true --set "debug.menu_input_tour_path=$out/burst.yml" > "$p/review/logs/desktop_$label.log" 2>&1
  run=$(sed -n 's/^Isolated run: //p' "$p/review/logs/desktop_$label.log")
  cp "$run/run.json" "$out/run.json"
  test -s "$out/combat_11.png"
done
