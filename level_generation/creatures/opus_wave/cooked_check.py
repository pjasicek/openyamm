"""Compare the source hash stored in every cooked model with the hash of its source (read only)."""
import hashlib, json, struct, sys, time
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM')
sys.path.insert(0, str(R / 'tools'))
def find(node):
    if isinstance(node, dict):
        if 'source_sha256' in node: return node['source_sha256']
        for v in node.values():
            r = find(v)
            if r: return r
def doc(p):
    b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20+n])
bad = none = ok = missing_tex = 0
for src in sorted((R/'assets_source').rglob('models/*.glb')):
    if '.cook-cache' in src.parts: continue
    dev = R/'assets_dev'/src.relative_to(R/'assets_source')
    if not dev.exists(): continue
    d = doc(dev); h = find({'e': d.get('extras'), 'a': d.get('asset')})
    if h is None: none += 1; continue
    if h != hashlib.sha256(src.read_bytes()).hexdigest():
        bad += 1; print('STALE', dev.relative_to(R), time.strftime('%d %H:%M:%S', time.localtime(dev.stat().st_mtime)), 'source', time.strftime('%d %H:%M:%S', time.localtime(src.stat().st_mtime)))
    else: ok += 1
    for i in d.get('images', []):
        if 'uri' in i and not (dev.parent/i['uri']).exists():
            missing_tex += 1; print('MISSING', dev.name, i['uri'])
print('ok', ok, 'stale', bad, 'no hash', none, 'missing textures', missing_tex)
