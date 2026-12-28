"""Step 1a0 (Blender, once): the MPFB (MakeHuman, CC0) woman with this figure's build in her rest pose, the rig's joints and weights, and the offsets
of every shape target of face and trunk -> work/base.npz. Everything after this is numpy."""
import bpy, json, os, gzip
from pathlib import Path
import numpy as np
import addon_utils
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
h = HumanService.create_human(macro_detail_dict=json.loads((P / 'scripts/macro.json').read_text())); rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
kb = h.data.shape_keys.key_blocks; base = np.array([v.co[:] for v in h.data.vertices]); co = base.copy()
for k in kb[1:]: co += (np.array([p.co[:] for p in k.data]) - base) * k.value
D = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'; T, names = [], []
for d in ('head', 'eyes', 'nose', 'mouth', 'cheek', 'chin', 'forehead', 'eyebrows', 'ears', 'neck', 'torso', 'hip', 'breast', 'measure', 'stomach', 'buttocks', 'armslegs', 'pelvis', 'hands', 'arms', 'legs', 'feet', 'expression', 'expression/units/caucasian', 'macrodetails'):
    if not (D / d).exists(): print('no folder', d); continue
    for f in sorted((D / d).glob('*.target*')):
        n = f.name.split('.target')[0]
        if n.startswith(('female-', 'male-')): continue
        t = np.zeros((len(base), 3), 'f4')
        for l in (gzip.open(f, 'rt') if f.suffix == '.gz' else open(f)):
            q = l.split()
            if len(q) == 4 and q[0].isdigit(): i, x, y, z = int(q[0]), *map(float, q[1:]); t[i] = (x, -z, y)
        T.append(t); names.append(n)
f = next(D.glob('nose/nose-trans-forward.target*')); TargetService.load_target(h, str(f), weight=1.0, name='probe'); q = np.array([p.co[:] for p in h.data.shape_keys.key_blocks['probe'].data]) - base; t = T[names.index('nose-trans-forward')]; i = np.abs(t).max(1).argmax(); s = np.linalg.norm(q[i]) / np.linalg.norm(t[i]); print('factor', s, 'worst', np.abs(q - t * s).max())
B = rig.data.bones; bn = [b.name for b in B]; ix = {n: i for i, n in enumerate(bn)}; W = np.zeros((len(co), len(bn)), 'f4'); vg = {g.index: g.name for g in h.vertex_groups}; grp = {}
for v in h.data.vertices:
    for g in v.groups:
        n = vg[g.group]
        if n in ix: W[v.index, ix[n]] = g.weight
        elif g.weight > .5: grp.setdefault(n, []).append(v.index)
rw = np.array(rig.matrix_world); X = lambda p: rw[:3, :3] @ np.array(p) + rw[:3, 3]
np.savez_compressed(P / 'work/base.npz', co=co, T=np.array(T) * s, tn=np.array(names), W=W, bn=np.array(bn), parent=np.array([ix[b.parent.name] if b.parent else -1 for b in B]), head=np.array([X(b.head_local) for b in B]), tail=np.array([X(b.tail_local) for b in B]),
    faces=np.array([list(p.vertices) if len(p.vertices) == 4 else list(p.vertices) + [p.vertices[-1]] for p in h.data.polygons]), **{'g_' + n: np.array(i) for n, i in grp.items() if n == 'body' or n.startswith('helper')})
print('BASE', len(T), 'targets', co[grp['body']].min(0), co[grp['body']].max(0), sorted(grp)[:60]); print(bn)
