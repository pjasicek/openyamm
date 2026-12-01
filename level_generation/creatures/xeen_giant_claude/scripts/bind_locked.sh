#!/usr/bin/env bash
# xn-giant: bind Xeen Giant B/C/E/F to xeen_giant.glb and note the family model in monsters.yml (inside the bindings lock)
# Run as: flock output/xeen_locks/bindings.lock level_generation/creatures/xeen_giant_claude/scripts/bind_locked.sh (re-runs are idempotent for actors.yml; the monsters.yml edit asserts the old line, so it stops once applied)
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
python3 level_generation/creatures/xeen_tiers_claude/bind.py level_generation/creatures/xeen_giant_claude/integration/actors.yml \
  --note "2026-12-01 xn-giant (N5): Xeen Giant B/C (wild Giant, Elder Giant; both iron hooks, attachments xeen_giant_hook_r/l) and E/F (the People's Giant and Elder Giant; no hooks, rock throw from Socket_RightPalm) on the new Darkside D22 body xeen_giant.glb, skins giant_b/c/e/f, scale 152 (304 tall) (xeen_giant_claude). Giant A/D (Cyclops) unchanged."
python3 - <<'PY'
from pathlib import Path
p = Path('assets_dev/worlds/xeen/source/monsters.yml'); t = p.read_text()
old = "    model: reuse MM8 cyclops, MM9 giant\n    where: X5 Land of the Giants corner"
new = ("    model: worlds/xeen/models/xeen_giant.glb  # B/C/E/F: the D22 giant (N5, xeen_giant_claude; B/C carry the hooks); "
       "Cyclops A/D stay on MM8's cyclops (mm8_m520 / xeen_m520)\n    where: X5 Land of the Giants corner")
assert t.count(old) == 1, 'giants model line not found once'
tmp = p.with_name(p.name + '.tmp'); tmp.write_text(t.replace(old, new)); tmp.chmod(p.stat().st_mode & 0o777); tmp.replace(p)
print('MONSTERS giants model line updated')
PY
python3 tools/xeen/build_world.py 2>&1 | tail -3
build-xeen/game/openyamm --world xeen --headless-validate-actor-models 2>&1 | tail -4
