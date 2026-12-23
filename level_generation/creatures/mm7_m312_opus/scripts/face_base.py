"""Step 1a0: MPFB woman with this figure's build; dumps her head and the offsets of every face target -> work/face_base.npz (for face_fit.py)."""
import bpy, json, os, gzip, sys
from pathlib import Path
import numpy as np
import addon_utils
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
h = HumanService.create_human(macro_detail_dict=json.loads((P / 'scripts/macro.json').read_text()))
dg = bpy.context.evaluated_depsgraph_get(); kb = h.data.shape_keys.key_blocks; print('keys', [(k.name[:40], round(k.value, 2)) for k in kb][:12])
base = np.array([v.co[:] for v in h.data.vertices]); co = base.copy()
for k in kb[1:]: co += (np.array([p.co[:] for p in k.data]) - base) * k.value
D = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'; T, names = [], []
ref = np.abs(base[:, 2]).max()
for d in ('head', 'eyes', 'nose', 'mouth', 'cheek', 'chin', 'forehead', 'eyebrows', 'ears', 'neck'):
    for f in sorted((D / d).glob('*.target*')):
        t = np.zeros((len(base), 3), 'f4')
        for l in (gzip.open(f, 'rt') if f.suffix == '.gz' else open(f)):
            q = l.split()
            if len(q) == 4 and q[0].isdigit(): i, x, y, z = int(q[0]), *map(float, q[1:]); t[i] = (x, -z, y)
        T.append(t); names.append(f.name.split('.target')[0])
print('scale check', ref, 'targets', len(names), 'max offset', np.abs(T).max())
# scale of a target file against the shape key MPFB makes from it
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
f = next(D.glob('nose/nose-trans-forward.target*')); TargetService.load_target(h, str(f), weight=1.0, name='probe'); k = h.data.shape_keys.key_blocks['probe']; q = np.array([p.co[:] for p in k.data]) - base; t = T[names.index('nose-trans-forward')]; i = np.abs(t).max(1).argmax(); print('probe', q[i], t[i]); s = np.linalg.norm(q[i]) / np.linalg.norm(t[i]); print('factor', s, 'worst', np.abs(q - t * s).max())
faces = [list(p.vertices) for p in h.data.polygons]; vg = {g.index: g.name for g in h.vertex_groups}; grp = {n: [] for n in vg.values()}
for v in h.data.vertices:
    for g in v.groups:
        if g.weight > .5: grp[vg[g.group]].append(v.index)
body = np.array(grp.get('body', range(len(base)))); print('groups', [(n, len(x)) for n, x in grp.items() if x][:40])
np.savez_compressed(P / 'work/face_base.npz', co=co, T=np.array(T) * s, names=np.array(names), faces=np.array([f if len(f)==4 else f+[f[-1]] for f in faces]), body=body, lash=np.array(grp['helper-l-eyelashes-1']+grp['helper-l-eyelashes-2']), lash_x=co[grp['helper-l-eyelashes-1']+grp['helper-l-eyelashes-2'],0]); print('head verts', (co[:, 2] > co[body, 2].max() - .25).sum(), 'height', co[body].min(0), co[body].max(0))
