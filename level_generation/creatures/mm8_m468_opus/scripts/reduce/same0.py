"""same0.py <base.glb> <new.glb>: proves that LOD0 (mesh, weights, uv, normals), skeleton, bind pose, clips, materials and pictures of the base are byte for byte in the new file"""
import json, struct, sys, hashlib
def load(f): b = open(f, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), b[28 + n:]
(a, A), (b, B) = load(sys.argv[1]), load(sys.argv[2]); bad = []
def view(d, D, i): v = d['bufferViews'][i]; o = v.get('byteOffset', 0); return D[o:o + v['byteLength']]
for k in ('nodes', 'skins', 'animations', 'scenes'):
    if a.get(k) != b.get(k): bad.append(k)
for k in ('accessors', 'bufferViews', 'images', 'textures', 'materials', 'samplers'):
    if a.get(k, []) != b.get(k, [])[:len(a.get(k, []))]: bad.append(k)
if a['meshes'][0]['primitives'] != b['meshes'][0]['primitives']: bad.append('mesh')
n = [i for i in range(len(a['bufferViews'])) if view(a, A, i) != view(b, B, i)]
print('different parts:', bad or 'none', '; buffer views', len(a['bufferViews']), 'different', len(n), '; images', len(a['images']), [hashlib.sha256(view(b, B, q['bufferView'])).hexdigest()[:8] for q in b['images'][:len(a['images'])]], '; clips', len(a['animations'])); sys.exit(bool(bad or n))
