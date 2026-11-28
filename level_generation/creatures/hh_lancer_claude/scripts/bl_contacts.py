"""Blender: the shared gate's arm-body and head penetration on candidate posed LOD0 vertex sets.
    blender -b --python bl_contacts.py -- <glb> <gates config> <candidates.npz> <out.json>
npz: V_<name> (posed colour0 vertices, Z-up). Uses run_gates' own regions and Surface (exact BVH)."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'gates'))
import run_gates as rg
glb_path, cfg_path, npz_path, out_path = sys.argv[sys.argv.index('--') + 1:]
config = json.loads(Path(cfg_path).read_text())
glb = rg.Glb(glb_path)
mesh = [m for m in rg.load_meshes(glb) if m.label.endswith('/colour0') and m.skin is not None][0]
report = rg.Report(config)
rg.configure_mesh(mesh, config, report)
data = np.load(npz_path)
res = {}
for key in data.files:
    if not key.startswith('V_'):
        continue
    V = data[key].astype(float)
    r = {}
    for s, surf in mesh.surfaces.items():
        d, v = rg.penetration(surf.build(V), V[mesh.contact_samples[s]])
        r['arm_' + s] = d
    if mesh.head_surface is not None:
        d, v = rg.penetration(mesh.head_surface.build(V), V[mesh.head_samples])
        r['head'] = d
    res[key[2:]] = r
    print('CAND', key[2:], {k: round(x, 1) for k, x in r.items()}, flush=True)
Path(out_path).write_text(json.dumps(res, indent=1))
