"""Refresh only the embedded texture payloads and the B/C dyes on the approved S4 meshes."""
import hashlib
import json
from pathlib import Path
import sys

p = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(p.parent / 'claude_shared'))
from region_variants import read_glb, write_glb

work = p / 'work'
old = work / 'before_s4b'
tex = p / 'textures'
ramps = json.loads((tex/'pman_ramps.json').read_text())['materials'][0]['ramps']
key = 'openyamm_region_ramps'

def payload(data, view):
    start = view.get('byteOffset', 0)
    return data[start:start + view['byteLength']]

def refresh(name):
    doc, data = read_glb(old/name)
    images = {im['bufferView']: im['name'] for im in doc['images']}
    assert len(images) == 7
    packed = bytearray()
    for i, view in enumerate(doc['bufferViews']):
        block = (tex/(images[i]+'.png')).read_bytes() if i in images else payload(data, view)
        packed.extend(b'\0' * (-len(packed) % 4))
        view.update(byteOffset=len(packed), byteLength=len(block))
        packed.extend(block)
    for mat in doc['materials']:
        if key in mat.get('extras', {}):
            mat['extras'][key] = ramps[mat['name'].lower()]
    write_glb(work/name, doc, packed)

def verify(candidate):
    frozen = old/(p.name+'.glb')
    digest = hashlib.sha256(frozen.read_bytes()).hexdigest()
    assert digest == '3c0a801c11978c329050166b6ca154b94c49e086a780d8a4654c968c7d2cd6f6'
    a, left = read_glb(frozen)
    b, right = read_glb(candidate)
    images = {im['bufferView']: im['name'] for im in a['images']}
    changed, dyes = [], []
    binary = hashlib.sha256()
    for i, (v, w) in enumerate(zip(a['bufferViews'], b['bufferViews'], strict=True)):
        x, y = payload(left, v), payload(right, w)
        if i in images:
            if x != y:
                changed.append(images[i])
            del v['byteLength'], w['byteLength']
        else:
            assert x == y, i
            binary.update(x)
        v.pop('byteOffset', None)
        w.pop('byteOffset', None)
    for m, n in zip(a['materials'], b['materials'], strict=True):
        if key in m.get('extras', {}):
            name = m['name']
            tier = name.lower().split('_lod')[0]
            assert n['extras'][key] == ramps[tier]
            if tier != 'pman_a':
                assert m['extras'].pop(key) != n['extras'].pop(key)
                dyes.append(name)
    del a['buffers'][0]['byteLength'], b['buffers'][0]['byteLength']
    assert a == b and len(dyes) == 6
    assert all(not name.endswith('mask') for name in changed)
    result = dict(before=digest, after=hashlib.sha256(candidate.read_bytes()).hexdigest(),
                  non_image_bytes_sha256=binary.hexdigest(), equal_views=len(a['bufferViews'])-len(images),
                  equal_accessors=len(a['accessors']), equal_meshes=len(a['meshes']),
                  equal_clips=[clip['name'] for clip in a['animations']],
                  changed_images=changed, changed_ramps=dyes)
    (p/'review/s4b/parity.json').write_text(json.dumps(result, indent=2)+'\n')
    print(result, flush=True)

if __name__ == '__main__':
    for name in ['near.glb', 'reduced.glb']:
        refresh(name)
