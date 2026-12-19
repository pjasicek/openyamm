"""Checker and neutral clay plates. All render overrides stay in memory."""
import bpy, json, numpy as np, sys
from mathutils import Vector
from math import sin,cos,radians
from pathlib import Path
P=Path(__file__).resolve().parents[1]
work=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'uv.blend'))
sc=bpy.context.scene
body=bpy.data.objects['Sorcerer']
rig=bpy.data.objects['Astra']
pole=bpy.data.objects['Staff']
for obj in sc.objects:obj.hide_render=obj not in (body,pole,rig)
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=6
sc.cycles.use_denoising=True
sc.cycles.max_bounces=2
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.film_transparent=False
sc.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Studio')
sc.world=world
world.color=(.12,.15,.18)
def point(ob,pos,aim):
    ob.location=pos
    ob.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
for xyz,power,width in [((-2,-3,3.8),245,2),((2.3,-1,2.1),85,2.5),((.3,1.8,3),170,2)]:
    bpy.ops.object.light_add(type='AREA')
    ob=bpy.context.object
    point(ob,xyz,(0,0,1.1))
    ob.data.energy=power
    ob.data.shape='DISK'
    ob.data.size=width
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object
cam.data.type='ORTHO'
def view(label,aim,turn,tilt,span,width=768,height=768):
    phi,t=radians(turn),radians(tilt)
    axis=Vector((cos(t)*sin(phi),-cos(t)*cos(phi),sin(t)))
    point(cam,Vector(aim)+axis*4,aim)
    cam.data.ortho_scale=span
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.render.filepath=str(work/(label+'.png'))
    bpy.ops.render.render(write_still=True)
rig.data.pose_position='REST'
pole.hide_render=True
clay_only='clay' in sys.argv
if not clay_only:
    for i,angle in enumerate([0,90,180,-90]):
        view('check_full_'+str(i),(0,0,.853),angle,0,1.80,824,1440)
    view('check_bands',(0,0,1.308),-18,8,.587)
    view('check_skirt',(0,-.05,.629),10,-2,1.14)
d=np.load(work/'s2/rig.npz')
hands=d['tri'][d['tags']=='Hand'].ravel()
for clay in ([True] if clay_only else [False,True]):
    if clay:
        sc.view_settings.exposure=-.65
        body.data.materials.clear()
        labels=json.loads(body['regions'])
        tone=dict(Hair=.18,Beard=.21,Brow=.12,Lash=.1,Iris=.11,Pupil=.032,Limbus=.065,Lip=.39,
                  Eye=.62,Collar=.29,Brocade=.28,Robe=.26,Wing=.36)
        for tag in labels:
            mat=bpy.data.materials.new('Clay '+tag)
            mat.diffuse_color=(tone.get(tag,.53),)*3+(1,)
            mat.use_nodes=True
            bsdf=mat.node_tree.nodes.get('Principled BSDF')
            bsdf.inputs['Base Color'].default_value=mat.diffuse_color
            bsdf.inputs['Roughness'].default_value=.82
            body.data.materials.append(mat)
        reg=body.data.attributes['region'].data
        body.data.polygons.foreach_set('material_index',np.array([a.value for a in reg],'i'))
        for m in pole.data.materials:
            m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.22,.22,.22,1.)
    prefix='clay_' if clay else 'check_'
    rig.data.pose_position='REST'
    pole.hide_render=True
    view(prefix+'front',(0,-.01,1.56),0,1,.320)
    view(prefix+'side',(0,-.01,1.56),-54,5,.320)
    for i,angle in enumerate((66,-42)):
        rig.data.pose_position='REST' if i==0 else 'POSE'
        pole.hide_render=i==0
        sc.frame_set(0)
        bpy.context.view_layer.update()
        mesh=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        xyz=np.array([p.co[:] for p in mesh.vertices])[hands[(d['v'][hands,0]>0)==(i==0)]]
        aim=(xyz.min(0)+xyz.max(0))*.5
        view(prefix+('open' if i==0 else 'fist'),aim,angle,9,.215 if i==0 else .19)
