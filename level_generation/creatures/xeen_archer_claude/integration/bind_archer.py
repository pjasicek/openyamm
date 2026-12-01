#!/usr/bin/env python3
"""Bind Xeen Ranger A/B/C (Evil Archer, Evil Ranger, Elite Ranger: monsters 11130-11132) to the Evil Archer model
(N1, xeen_archer_claude) by targeted text edits (idempotent: a rerun updates the blocks), run under flock output/xeen_locks/bindings.lock:
- assets_dev/worlds/xeen/models/actors.yml: the three descriptor blocks are replaced by integration/actors.yml's
  (everything else untouched, including the Barbarian D/E rows that stay on xeen_arc1);
- assets_dev/worlds/xeen/source/monsters.yml: the evil_rangers family's model line and tier skins.
Run from the repository root: python3 level_generation/creatures/xeen_archer_claude/integration/bind_archer.py"""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
A = ROOT / 'assets_dev/worlds/xeen/models/actors.yml'
M = ROOT / 'assets_dev/worlds/xeen/source/monsters.yml'
NEW = (Path(__file__).parent / 'actors.yml').read_text()
blocks = {m.group(1): m.group(0) for m in re.finditer(r'(?ms)^- descriptor: (Xeen Ranger [ABC])\n.*?(?=^- descriptor: |\Z)', NEW)}
assert set(blocks) == {'Xeen Ranger A', 'Xeen Ranger B', 'Xeen Ranger C'}, blocks.keys()
text = A.read_text()
for name, block in blocks.items():
    pat = re.compile(r'(?ms)^- descriptor: ' + re.escape(name) + r'\n.*?(?=^- descriptor: |\Z)')
    assert len(pat.findall(text)) == 1, name
    text = pat.sub(lambda m: block, text, count=1)
new_note = ('# - Evil rangers: xeen_arc1.glb (xarc_a-c), 2026-11-20; since 2026-12-01 (N1) their own Evil Archer\n'
            '#   xeen_archer.glb (xarch_a-c, hood and long cape attachments on B/C; xeen_archer_claude).\n')
for old in ('# - Evil rangers: xeen_arc1.glb (xarc_a-c), 2026-11-20.\n',
            '# - Evil rangers: xeen_arc1.glb (xarc_a-c), 2026-11-20; since 2026-12-01 (N1) their own Evil Archer\n'
            '#   xeen_archer.glb (xarch_a-c, hood attachment on B/C; xeen_archer_claude).\n'):
    text = text.replace(old, new_note)
A.write_text(text)
mt = M.read_text()
a = mt.index('  evil_rangers:\n'); b = mt.index('\n\n', a)
fam = mt[a:b]
note = ('    # N1 (xn-archer, 2026-12-01): the Xeen Evil Archer (X43) as its own model; B/C wear a hood and a long cape '
        '(attachments, xeen_archer_claude)\n    model: worlds/xeen/models/xeen_archer.glb\n')
fam2 = fam.replace('    model: worlds/xeen/models/xeen_arc1.glb  # mm6_arc1 with Xeen tiers\n', note)
fam2 = fam2.replace('    # N1 (xn-archer, 2026-12-01): the Xeen Evil Archer (X43) as its own model; B/C wear a hood attachment '
                    '(xeen_archer_claude)\n    model: worlds/xeen/models/xeen_archer.glb\n', note)
for t in 'abc':
    fam2 = fam2.replace(f'skin: xarc_{t},', f'skin: xarch_{t},')
assert 'xarc_' not in fam2 and 'xeen_archer.glb' in fam2
M.write_text(mt[:a] + fam2 + mt[b:])
print('BOUND Xeen Ranger A/B/C -> xeen_archer.glb; monsters.yml evil_rangers updated')
