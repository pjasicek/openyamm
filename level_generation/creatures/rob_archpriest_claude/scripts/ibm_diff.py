"""Diagnostic: which joints' inverse bind matrices change on a Blender glTF import/export round trip. Args: <glb> <tmp glb>"""
import bpy, sys, struct, json
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/tools')
from pathlib import Path
from build_actor_lods import read_glb, accessor_bytes
src, tmp = sys.argv[sys.argv.index('--') + 1:]
def ibm(path):
    d, b = read_glb(Path(path)); s = d['skins'][0]
    m = list(struct.iter_unpack('<16f', accessor_bytes(d, b, s['inverseBindMatrices'])))
    return {d['nodes'][j]['name']: m[k] for k, j in enumerate(s['joints'])}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
bpy.ops.export_scene.gltf(filepath=tmp, export_format='GLB', export_animations=False, export_skins=True)
a, b = ibm(src), ibm(tmp)
bad = {n: round(max(abs(x - y) for x, y in zip(a[n], b[n])), 5) for n in a if n in b and max(abs(x - y) for x, y in zip(a[n], b[n])) > 1e-4}
print('IBMDIFF', len(a), len(b), json.dumps(bad)[:1500], 'missing', [n for n in a if n not in b][:10])
