"""Reopen the mapped rig and compare every half-frame against the collision-tested surface."""
from pathlib import Path
import bpy,numpy as np,json
P=Path(__file__).resolve().parents[1]
w=P/'work'
d=np.load(w/'bound.npz')
import sys
delivery='final' in sys.argv
maps=P/'textures'/('final' if delivery else 'graded')
final='paint' in sys.argv or delivery
scene=w/('stage4.blend' if delivery else 'stage3.blend') if final else w/'uv.blend'
if final:assert scene.exists()
if not scene.exists():scene=w/'mapped.blend'
bpy.ops.wm.open_mainfile(filepath=str(scene))
sc=bpy.context.scene
arm=bpy.data.objects['Astra']
ob=bpy.data.objects['Elf']
me=ob.data
assert np.array_equal(d['tri'],[p.vertices[:] for p in me.polygons])
assert np.array_equal(d['uv'].reshape(-1,2),[u.uv[:] for u in me.uv_layers.active.data])
assert np.array_equal(d['head'],[p.material_index for p in me.polygons])
assert len(bpy.data.actions)==7 and len(arm.data.bones)==97
if final:
    cfg=json.loads((maps/'ramps.json').read_text())
    assert sc['Monster ID']==342 and len(me.materials)==2
    assert arm.animation_data.action is None
    for i,look in enumerate(cfg['variants']):
        sc['Monster ID']=340+i
        sc.update_tag()
        sc.frame_set(i)
        deps=bpy.context.evaluated_depsgraph_get()
        for j,mat in enumerate(me.materials):
            nodes=mat.evaluated_get(deps).node_tree.nodes
            value=nodes['Monster ID'].outputs[0].default_value
            assert value==340+i,(look,mat.name,value)
            ramp=nodes[look].color_ramp
            expected=cfg['materials'][j]['ramps'][look][j]['colors']
            assert np.allclose([ramp.evaluate(k/15)[:3] for k in range(16)],expected,atol=2e-6)
            if not i:
                for kind in ['basecolor','mask','normal','orm']:
                    image=nodes[kind].image
                    source=maps/(['body','head'][j]+'_'+kind+'.png')
                    assert Path(bpy.path.abspath(image.filepath)).samefile(source)
                    assert image.size[0]==(2048 if j==0 and kind in ['basecolor','mask'] else 1024)
    print('Nine selectors, ramps and eight map links verified')
report={}
for act in bpy.data.actions:
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    saved=np.load(w/(act.name+'_actual.npy'),mmap_mode='r')
    v=np.empty(d['v'].size,dtype=np.float32)
    peak=0
    for f,measured in enumerate(saved):
        sc.frame_set(f//2,subframe=.5*(f%2))
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',v)
        peak=max(peak,float(abs(v.reshape(-1,3)*1000-measured).max()))
    print(act.name,peak)
    assert peak<.002
    report[act.name]=dict(samples=len(saved),peak_error_mm=peak)
(P/('review/s4/master.json' if delivery else 'review/paint_rig.json' if final else 'review/uv_rig.json')).write_text(json.dumps(report,indent=2))
