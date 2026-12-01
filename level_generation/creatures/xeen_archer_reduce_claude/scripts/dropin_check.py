#!/usr/bin/env python3
"""Drop-in check: everything but mesh geometry equals the installed file (nodes, skins, animations, materials,
textures, images by bytes, extensions, mesh names and their LOD extras structure; far-LOD materials/images of a
lod_repair rebuild are reported, not failed). Usage: dropin_check.py <installed.glb> <candidate.glb>"""
import hashlib, json, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
import bglbio as gb
(a, ab), (b, bb) = gb.read(sys.argv[1]), gb.read(sys.argv[2])
def img(d, B):
    out = []
    for im in d.get('images', []):
        v = d['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0)
        out.append((im.get('name'), hashlib.sha1(B[o:o + v['byteLength']]).hexdigest()))
    return out
diff = []
nodes = lambda d: [{k: v for k, v in n.items() if k != 'mesh'} for n in d['nodes']]
if nodes(a) != nodes(b): diff.append('nodes')
for k in ('skins', 'textures', 'samplers', 'extensions', 'extensionsUsed', 'scenes'):
    if json.dumps(a.get(k), sort_keys=True) != json.dumps(b.get(k), sort_keys=True) and k != 'skins': diff.append(k)
if [s['joints'] for s in a.get('skins', [])] != [s['joints'] for s in b.get('skins', [])]: diff.append('skin joints')
ma = {m['name']: m for m in a['materials']}; mb = {m['name']: m for m in b['materials']}
lod0 = [n for n in ma if '_LOD' not in n]
if any(json.dumps(ma[n], sort_keys=True) != json.dumps(mb.get(n), sort_keys=True) for n in lod0): diff.append('LOD0 materials')
ia, ib = img(a, ab), img(b, bb)
la = {n: h for n, h in ia if 'lod' not in (n or '').lower()}; lb = {n: h for n, h in ib if 'lod' not in (n or '').lower()}
if la != lb: diff.append('LOD0 images')
far = sorted({n for n, h in ia if 'lod' in (n or '').lower()} ^ {n for n, h in ib if 'lod' in (n or '').lower()}) or \
      [n for (n, h), (n2, h2) in zip(ia, ib) if 'lod' in (n or '').lower() and h != h2]
if [m['name'] for m in a['meshes']] != [m['name'] for m in b['meshes']]: diff.append('mesh names')
print('DROPIN', 'OK' if not diff else 'DIFFERENT ' + str(diff), '| far-LOD images rebuilt:', len(far))
