"""Step 1a2: the MPFB woman with macro.json, face_targets.json and body_targets.json in her rest pose, with the rig's joints and weights -> work/body_rest.npz.
Everything after this is numpy (body.py poses her)."""
import bpy, json, os, sys
from pathlib import Path
import numpy as np
import addon_utils
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
h = HumanService.create_human(macro_detail_dict=json.loads((P / 'scripts/macro.json').read_text())); D = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for j in ('face_targets', 'body_targets'):
    q = P / f'scripts/{j}.json'
    for name, value in (json.loads(q.read_text()) if q.exists() else {}).items():
        hits = list(D.glob(f'**/{name}.target*')); assert hits, name; TargetService.load_target(h, str(hits[0]), weight=value, name=name)
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
kb = h.data.shape_keys.key_blocks; base = np.array([v.co[:] for v in h.data.vertices]); co = base.copy()
for k in kb[1:]: co += (np.array([p.co[:] for p in k.data]) - base) * k.value
mw = np.array(h.matrix_world); co = co @ mw[:3, :3].T + mw[:3, 3]; print('world', mw[:3, 3], 'rig', np.array(rig.matrix_world)[:3, 3])
B = rig.data.bones; names = [b.name for b in B]; ix = {n: i for i, n in enumerate(names)}; W = np.zeros((len(co), len(names)), 'f4'); vg = {g.index: g.name for g in h.vertex_groups}; grp = {}
for v in h.data.vertices:
    for g in v.groups:
        n = vg[g.group]
        if n in ix: W[v.index, ix[n]] = g.weight
        elif g.weight > .5: grp.setdefault(n, []).append(v.index)
rw = np.array(rig.matrix_world); X = lambda p: rw[:3, :3] @ np.array(p) + rw[:3, 3]
np.savez_compressed(P / 'work/body_rest.npz', co=co, W=W, names=np.array(names), parent=np.array([ix[b.parent.name] if b.parent else -1 for b in B]), head=np.array([X(b.head_local) for b in B]), tail=np.array([X(b.tail_local) for b in B]),
    faces=np.array([list(p.vertices) if len(p.vertices) == 4 else list(p.vertices) + [p.vertices[-1]] for p in h.data.polygons]), **{'g_' + n: np.array(i) for n, i in grp.items() if n == 'body' or n.startswith('helper')})
bd = np.array(grp['body']); print('BODY', co[bd].min(0).round(3), co[bd].max(0).round(3), 'verts without weight', (W[bd].sum(1) < .5).sum()); print(names)
