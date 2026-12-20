"""LOD0 comparison only. Read uncooked sources in a disposable scene."""
import bpy, numpy as np, re
from pathlib import Path
P=Path(__file__).resolve().parents[1]
root=P.parents[2]
for name in ['mm6_pfem','mm6_fmp','mm6_dru1','mm7_m352','mm7_m342']:
    world=Path('worlds',name[:3],'models')
    path=world/(name+'.glb')
    scale=float(re.search(str(path)+r'\s+scale: ([.\d]+)',(root/'assets_dev'/world/'actors.yml').read_text())[1])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(root/'assets_source'/path))
    arm=next(o for o in s.objects if o.type=='ARMATURE')
    action=next(a for a in bpy.data.actions if a.name.startswith('Standing'))
    arm.animation_data_clear()
    anim=arm.animation_data_create()
    anim.action=action
    anim.action_slot=action.slots[0]
    s.frame_set(0)
    dg=bpy.context.evaluated_depsgraph_get()
    v=[]; tri=[]; normals=[]
    for o in s.objects:
        if o.type!='MESH' or re.search('lod|shadow|icosphere',o.name,re.I): continue
        e=o.evaluated_get(dg)
        me=e.data
        tri.extend([np.array(t.vertices)+len(v) for t in me.loop_triangles])
        v.extend([list(e.matrix_world@p.co*1000) for p in me.vertices])
        normals.extend([[list((e.matrix_world.to_3x3()@me.corner_normals[k].vector).normalized()) for k in t.loops] for t in me.loop_triangles])
        print(name,o.name,len(me.vertices))
    v=np.array(v)
    print(name,scale,action.name,v.min(0),v.max(0),np.ptp(v[:,2]))
    np.savez(P/'work'/(name+'.npz'),v=v,tri=tri,normals=normals,scale=scale)
