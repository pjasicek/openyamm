from pathlib import Path
import sys,bpy,json
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
bpy.ops.wm.open_mainfile(filepath=str(P/'work/cle_astra.blend'))
from render import *
ob.data.transform(Matrix.Scale(1750/1578,4))
ob.data.update()
parts.clear()
parts.extend(ob.data.materials[f.material_index].name for f in ob.data.polygons)
figures()

if 'trial' in args:
    from trials import trials
    trials()
elif set(args)&{'grip','open','probe'}:
    from study import study
    study()

if 'compare' in args:import compare
