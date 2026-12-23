"""Step 5c: work/high.blend from the npz files of the detailed model: one object per game part, one material per piece (plain colours for the repaint renders)."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; GROUP = {}; MAT = {}
COL = [('Skin', (.55, .36, .29)), ('Hand', (.55, .36, .29)), ('Pupil', (.01, .01, .01)), ('Iris', (.09, .20, .17)), ('White', (.72, .70, .67)), ('Hair', (.27, .075, .022)), ('Jacket.panel', (.028, .027, .031)), ('Jacket.lining', (.03, .03, .032)), ('Jacket', (.045, .20, .075)), ('Collar', (.045, .20, .075)), ('Top', (.028, .027, .031)), ('Sash.lower', (.028, .027, .031)), ('TabGreen', (.045, .20, .075)), ('TabBlack', (.028, .027, .031)), ('TabLow', (.028, .027, .031)), ('Sash', (.045, .20, .075)), ('Sleeve', (.03, .029, .032)), ('Trousers', (.045, .20, .075)), ('Stripe', (.22, .36, .25)), ('Studs', (.55, .30, .05)), ('Laces', (.022, .021, .023)), ('Boot', (.03, .029, .031)), ('Sole', (.022, .021, .022)), ('Heel', (.022, .021, .022))]
def group(n):
    a, _, s = n.partition('.')
    if n == 'Skin': return 'Head'
    if a in ('Pupil', 'Iris', 'White'): return 'Eye.' + s
    if a == 'Laces': return 'Boot.' + s
    if n in ('Jacket.lining', 'Sash.lower'): return n
    return {'Jacket': 'Jacket', 'Collar': 'Collar', 'Top': 'Top', 'Stripe': 'Trousers', 'Hair': 'Hair'}.get(a, n)
for fn in ('head', 'garments', 'boots', 'hair'):
    z = np.load(P / f'work/{fn}.npz', allow_pickle=True)
    sys.path.insert(0, str(P / 'scripts'))
    for n in [k[:-2] for k in z.files if k.endswith('|v')]: GROUP.setdefault(group(n), []).append((n, z[n + '|v'], z[n + '|f']))
for o, items in GROUP.items():
    V, F, M, at = [], [], [], 0; names = []
    for n, v, f in items:
        f = np.asarray(f); F += [[int(i) + at for i in dict.fromkeys(p) if i >= 0] for p in f.tolist()]; V.append(v); at += len(v); names.append(n); M += [len(names) - 1] * len(f)
    me = bpy.data.meshes.new(o); me.from_pydata(np.vstack(V).tolist(), [], F); assert len(me.polygons) == len(M)
    for n in names:
        c = next(c for k, c in COL if n.startswith(k)); m = MAT.get(c) or bpy.data.materials.new(n.split('.')[0]); MAT[c] = m; m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .8; me.materials.append(m)
    me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(M)); sc.collection.objects.link(bpy.data.objects.new(o, me)); print(o, len(F), names)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend')); print('HIGH')
