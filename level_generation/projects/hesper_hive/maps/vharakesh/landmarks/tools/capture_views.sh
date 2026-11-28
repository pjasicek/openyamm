#!/bin/bash
# Screenshot named shots of any groups on V-O's built Vharakesh (shared root), one game run.
#   tools/capture_views.sh <round> <group>:<shot> [<group>:<shot> ...]
set -euo pipefail
R="$1"; shift
REPO=/home/pjasicek/github/OpenYAMM
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TOUR=$REPO/output/hesper_hive/VL/tour_views_$R.yml
python3 - "$TOUR" "$R" "$@" <<'PY'
import subprocess, sys, yaml
tour, rnd, picks = sys.argv[1], sys.argv[2], sys.argv[3:]
shots = []
for pick in picks:
    g, name = pick.split(':')
    t = subprocess.run([sys.executable, 'tools/tour.py', g, f'views_{rnd}', '--map', name], capture_output=True,
                       text=True, check=True).stdout.strip()
    shots += yaml.safe_load(open(t))['shots']
out = {'output_dir': f'/home/pjasicek/github/OpenYAMM/output/hesper_hive/VL/shots/views/{rnd}', 'settle_seconds': 2.0,
       'exit': True, 'shots': shots}
open(tour, 'w').write(yaml.safe_dump(out, sort_keys=False))
PY
N=$(python3 -c "import yaml;print(len(yaml.safe_load(open('$TOUR'))['shots']))")
cd "$REPO"
while pgrep -x cmake >/dev/null; do sleep 5; done
SDL_AUDIODRIVER=dummy "$HERE/tools/vl_heavy.sh" 6 timeout 900 ./tools/run_game.sh --isolated "vlviews_$R" \
  --binary build-hesper/game/openyamm --assets output/hesper_hive/root \
  --world hesper --map hh_vharakesh.odm --position 0 0 3000 --yaw-radians 0 --pitch-degrees 0 --warmup 3 \
  --seconds $((40 + 6 * N)) --set debug.screenshot_tour_path="$TOUR"
ls "$REPO/output/hesper_hive/VL/shots/views/$R"
