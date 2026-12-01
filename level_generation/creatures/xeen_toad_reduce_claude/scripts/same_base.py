#!/usr/bin/env python3
"""After prune_materials.py: every material of <after> that is not a far copy resolves (with its image bytes) exactly like
the same-named material of <before>; prints the names only <before> has (the pruned stale far-variant copies).
Usage: same_base.py <before.glb> <after.glb>"""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lod_repair_claude' / 'scripts'))
import verify_far_only as V  # noqa: E402
a, ab = V.read_glb(Path(sys.argv[1])); b, bb = V.read_glb(Path(sys.argv[2]))
far = re.compile(r'_LOD\d$')
ra = {m['name']: V.resolved_material(a, ab, i) for i, m in enumerate(a['materials'])}
bad = [m['name'] for i, m in enumerate(b['materials']) if not far.search(m['name'])
       and V.resolved_material(b, bb, i) != ra.get(m['name'])]
print('base materials differing:', bad or 'none')
print('only in before:', sorted(set(ra) - {m['name'] for m in b['materials']}))
