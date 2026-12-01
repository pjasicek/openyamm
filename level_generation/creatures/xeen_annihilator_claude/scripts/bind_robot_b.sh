#!/usr/bin/env bash
# Bind Robot B to the Annihilator. Run inside the bindings lock:
#   flock output/xeen_locks/bindings.lock level_generation/creatures/xeen_annihilator_claude/scripts/bind_robot_b.sh
# 1. actors.yml: the Xeen Robot B entry from integration/actors.yml (xeen_tiers_claude/bind.py re-reads the file and
#    keeps every other entry); 2. monsters.yml: tier B gets fly N (a legged walker, not a hovering sphere), its model
#    and skin records (targeted edit of the one line); 3. build_world.py; 4. the actor-model validation.
set -euo pipefail
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../../.." && pwd)"
cd "$repo"
python3 level_generation/creatures/xeen_tiers_claude/bind.py \
  level_generation/creatures/xeen_annihilator_claude/integration/actors.yml \
  --note "${BIND_NOTE:-2026-12-01 xn-annihilator: Xeen Robot B on its own model xeen_annihilator (N3, the spider-legged Annihilator, D2)}"
python3 - <<'PY'
from pathlib import Path
p = Path('assets_dev/worlds/xeen/source/monsters.yml')
s = p.read_text()
old = '      B: {name: Annihilator, level: 62, type: Ener, missile: Ener}\n'
new = ('      # N3 (2026-12-01): the Annihilator is its own spider-legged walker (Darkside image 2), so it walks (fly N)\n'
       '      # instead of hovering like the sphere robots; it still shoots its Energy missile.\n'
       '      B: {name: Annihilator, level: 62, type: Ener, missile: Ener, fly: N,\n'
       '          model: worlds/xeen/models/xeen_annihilator.glb, skin: annihilator_a}\n')
if new in s:
    print('MONSTERS already bound')
else:
    assert s.count(old) == 1, 'Robot B line not found exactly once'
    tmp = p.with_name(p.name + '.tmp'); tmp.write_text(s.replace(old, new)); tmp.chmod(0o644); tmp.replace(p)
    print('MONSTERS Robot B: fly N, model, skin')
PY
python3 tools/xeen/build_world.py 2>&1 | tail -3
build-xeen/game/openyamm --world xeen --headless-validate-actor-models 2>&1 | tail -3
