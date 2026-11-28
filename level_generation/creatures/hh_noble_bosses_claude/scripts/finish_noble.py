"""Reference ramps for the carried body/head set (and the carapace when given) on every variant and LOD.

    finish_noble.py <in.glb> <out.glb> PREFIX=ramps.json[:variant] ...

A material whose name starts with PREFIX (longest match) takes that JSON's `ramps[variant]` (default the JSON's first
tier) on every skin. These are only the reference (luminance profile) ramps: lane KC's kc_apply.py SKINS key the
bound skins' colours afterwards (H-77). Glow materials (NB_Glow*) are left to kc_apply's emissive.
"""
import json
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb  # noqa: E402

src, dst = sys.argv[1], sys.argv[2]
table = {}
for arg in sys.argv[3:]:
    prefix, rest = arg.split('=', 1)
    path, _, tier = rest.partition(':')
    ramps = json.load(open(path))['ramps']
    table[prefix] = ramps[tier or next(iter(ramps))]
g = Glb(src)
count = {}
for material in g.doc['materials']:
    hits = [k for k in table if material['name'].startswith(k)]
    if not hits:
        continue
    key = max(hits, key=len)
    material.setdefault('extras', {})['openyamm_region_ramps'] = table[key]
    count[key] = count.get(key, 0) + 1
g.save(dst)
print('FINISHED', dst, count)
