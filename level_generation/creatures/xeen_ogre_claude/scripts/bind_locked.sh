#!/usr/bin/env bash
# xn-ogre (N10): bind Xeen Ogre A/B/C and the Ogre Chieftain to xeen_ogre.glb and record the tier models and skins in
# monsters.yml (the Darkside tiers D-G and Graalg keep xeen_ogr). Run inside the bindings lock:
#   flock output/xeen_locks/bindings.lock level_generation/creatures/xeen_ogre_claude/scripts/bind_locked.sh
# Re-runs are idempotent (actors.yml entries replaced; the monsters.yml edits skip lines already changed).
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
python3 level_generation/creatures/xeen_tiers_claude/bind.py level_generation/creatures/xeen_ogre_claude/integration/actors.yml \
  --note "2026-12-01 xn-ogre (N10): the Clouds ogres Xeen Ogre A/B/C and the Ogre Chieftain on their own X32 body xeen_ogre.glb (skins ogre_a/b/c/chieftain, scale 105, no sword; xeen_ogre_claude). Ogre D-G and Graalg (D42) stay on xeen_ogr."
python3 - <<'PY'
import re
from pathlib import Path
p = Path('assets_dev/worlds/xeen/source/monsters.yml'); t = p.read_text()
M = 'model: worlds/xeen/models/xeen_ogre.glb'
edits = [
    (r"(\n      A: \{name: Ogre, level: 18, )skin: xogr_a\}", r"\1" + M + ", skin: ogre_a}"),
    (r"(\n      B: \{name: Ogre Brute, level: 22, )skin: xogr_b\}", r"\1" + M + ", skin: ogre_b}"),
    (r"(\n      C: \{name: Ogre Chief, level: 30, )skin: xogr_c(, bonus: Uncon\})", r"\1" + M + r", skin: ogre_c\2"),
    (r"(\{key: ogre_chieftain, id: 11063, name: Ogre Chieftain, level: 24, )skin: xogr_c(, look: C, note: XD-27's boss,)",
     r"\1" + M + r", skin: ogre_chieftain\2"),
]
for pat, rep in edits:
    n = len(re.findall(pat, t))
    if n == 1:
        t = re.sub(pat, rep, t)
    elif M not in t:
        raise SystemExit(f'pattern not found once ({n}): {pat}')
note = "      # N10 (xn-ogre, 2026-12-01): A-C and the Chieftain draw Clouds image 32 on their own body xeen_ogre.glb.\n"
anchor = "      # Melee only: no thrown rocks (the user, 2026-11-22).\n"
if note not in t:
    assert t.count(anchor) == 1, 'ogres anchor comment not found once'
    t = t.replace(anchor, anchor + note)
tmp = p.with_name(p.name + '.tmp'); tmp.write_text(t); tmp.chmod(p.stat().st_mode & 0o777); tmp.replace(p)
print('MONSTERS ogre tiers A-C and the Chieftain on xeen_ogre.glb')
PY
python3 tools/xeen/build_world.py 2>&1 | tail -3
build-xeen/game/openyamm --world xeen --headless-validate-actor-models 2>&1 | tail -4
