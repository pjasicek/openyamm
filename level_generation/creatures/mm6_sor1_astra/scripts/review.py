"""Reopen the unposed master for each small batch. Read back the hand topology for the trial."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from arms import paths,tips
from mesh import bpy,parts,np
work=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'sor1_astra.blend'))
me=bpy.context.active_object.data
parts.extend(me.materials[f.material_index].name for f in me.polygons)
surface=np.load(work/'surface.npz')
assert np.max(np.abs(surface['v']-np.array([v.co*1000 for v in me.vertices])))<.001
assert np.array_equal(surface['tri'],[tuple(t.vertices) for t in me.loop_triangles])
paths.extend(json.loads((work/'rings.json').read_text()))
tips.update(json.loads((work/'nails.json').read_text()))
from render import args,figures
if 'trial' in args:
    pole=bpy.data.objects['Staff'].data
    np.savez(work/'pole.npz',v=np.array([v.co*1000 for v in pole.vertices]),
             tri=np.array([t.vertices[:] for t in pole.loop_triangles]))
figures()
if set(args)&{'grip','open'}:
    from study import study
    study()
if 'trial' in args:
    from trials import trials
    trials()

if 'lineup' in args:
    from lineup import comparisons
    comparisons()
