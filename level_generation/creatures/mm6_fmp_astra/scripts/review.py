"""Reopen the unposed master for each small batch. Check the saved positions and triangles."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from mesh import bpy,parts,np
work=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'fmp_astra.blend'))
me=bpy.context.active_object.data
parts.extend(me.materials[f.material_index].name for f in me.polygons)
surface=np.load(work/'surface.npz')
assert np.max(np.abs(surface['v']-np.array([v.co for v in me.vertices])))<1e-6
assert np.array_equal(surface['tri'],[tuple(t.vertices) for t in me.loop_triangles])
from render import args,figures
figures()
if 'open' in args:
    from study import study
    study()
if 'trial' in args:
    from trials import trials
    trials()
