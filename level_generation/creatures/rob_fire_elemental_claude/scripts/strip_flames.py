#!/usr/bin/env python3
"""Review-only copy of a GLB without the flame cage, fringe and fx primitives (materials FireElemental_Flame, _Fringe, _Fx), so the
viewer shows the body itself. Usage: strip_flames.py <in glb> <out glb>"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1]); d = g.doc
drop = {i for i, m in enumerate(d['materials']) if m['name'].startswith('FireElemental')
        and set(m['name'].split('_')[1:]) & {'Flame', 'Fringe', 'Fx'}}
n = 0
for m in d['meshes']:
    keep = [p for p in m['primitives'] if p.get('material') not in drop]
    n += len(m['primitives']) - len(keep)
    m['primitives'] = keep
g.save(sys.argv[2])
print('STRIPPED', n, 'primitives ->', sys.argv[2])
