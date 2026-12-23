import bpy; from pathlib import Path; import numpy as np
P=Path(__file__).resolve().parents[1]
for f in ('high','low'):
    bpy.ops.wm.open_mainfile(filepath=str(P/f'work/{f}.blend'))
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        if o.type!='MESH': continue
        v=np.array([o.matrix_world@x.co for x in o.data.vertices]); me=o.data; idx=np.empty(len(me.polygons),int); me.polygons.foreach_get('material_index',idx)
        print('PART',f,o.name,len(v),len(me.polygons),v.min(0).round(3).tolist(),v.max(0).round(3).tolist(),{me.materials[i].name if me.materials and me.materials[i] else i:int((idx==i).sum()) for i in np.unique(idx)},[a.name for a in me.attributes if a.name not in ('position','.edge_verts','.corner_vert','.corner_edge','material_index','sharp_face','.select_vert','.select_edge','.select_poly')][:6])
    for m in bpy.data.materials: print('MAT',m.name,[round(x,2) for x in m.diffuse_color])
