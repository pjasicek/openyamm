"""Replace tiers B and C region ramps (range and colours) in a built rob_spider_widow.glb with those in
textures/spider_ramps_bc.json, without a rebuild: ramps are material extras, so meshes, textures and clips stay
byte-identical (compose_spider.py writes the same mask and textures each run). Usage: patch_c_ramps.py <glb>"""
import json
import struct
import sys
from pathlib import Path

glb = Path(sys.argv[1])
ramps = json.loads((Path(__file__).resolve().parents[1] / 'textures' / 'spider_ramps_bc.json').read_text())
R = ramps["materials"][0]["ramps"]   # spider_b, spider_c
data = glb.read_bytes()
magic, version, length = struct.unpack_from('<4sII', data, 0)
jlen, jtype = struct.unpack_from('<I4s', data, 12)
doc = json.loads(data[20:20 + jlen])
rest = data[20 + jlen:]
changed = []
for mat in doc.get('materials', []):
    ex = mat.get('extras', {})
    tier = mat.get('name', '').split('_')[1] if mat.get('name', '').count('_') else ''
    if tier in ('B', 'C') and 'openyamm_region_ramps' in ex:
        new = R['spider_' + tier.lower()]
        ex['openyamm_region_ramps'] = new
        changed.append(mat['name'])
if not changed:
    sys.exit('no Spider_B/C material with region ramps')
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * ((4 - len(js) % 4) % 4)
out = struct.pack('<4sII', magic, version, 12 + 8 + len(js) + len(rest)) + struct.pack('<I4s', len(js), jtype) + js + rest
tmp = glb.with_suffix('.tmp.glb')
tmp.write_bytes(out)
tmp.replace(glb)
print('PATCHED', changed)
