"""Pose split LOD files with their staff. blender -b -P far6_poses.py -- <body.glb> <staff.glb> <out dir> <label>"""
import bpy,sys
from mathutils import Matrix,Vector
body,staff,out,label=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=body)
arm=next(o for o in sc.objects if o.type=='ARMATURE')
actions={a.name:a for a in bpy.data.actions}
old=set(sc.objects)
bpy.ops.import_scene.gltf(filepath=staff)
pole=next(o for o in sc.objects if o not in old and o.type=='MESH')
rest=pole.matrix_world.copy()
bone=arm.data.bones['Staff']
arm.animation_data_create()
for t in arm.animation_data.nla_tracks:t.mute=True
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam'));sc.collection.objects.link(cam);sc.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=2.6;cam.data.clip_end=50
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE';sh.show_backface_culling=True
sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
sc.render.resolution_x=sc.render.resolution_y=1040
sc.render.image_settings.color_mode='RGBA'
fps=sc.render.fps
for name,t in [('Standing',0),('Walking',.2),('Walking',.6),('Jog',.15),('Attack',.5333),('Cast',.55),('Hit',.2),('Death',.95),('Dead',0)]:
    a=next(v for k,v in actions.items() if k==name or k.startswith(name+'_'))
    arm.animation_data.action=a
    if a.slots:arm.animation_data.action_slot=a.slots[0]
    f=t*fps
    sc.frame_set(int(f),subframe=f-int(f))
    bpy.context.view_layer.update()
    pole.matrix_world=arm.matrix_world@arm.pose.bones['Staff'].matrix@bone.matrix_local.inverted()@Matrix.Translation(bone.head_local)@arm.matrix_world.inverted()@rest
    hips=arm.matrix_world@arm.pose.bones['Hips'].head
    centre=Vector((hips.x,hips.y,1.0 if name not in('Death','Dead') else .6))
    for view,d in (('q34',(.75,-.75,.3)),('side',(1,0,.15)),('back',(-.5,.85,.3))):
        cam.location=centre+Vector(d).normalized()*8
        cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{out}/{label}_{name}{int(t*100):03d}_{view}.png'
        bpy.ops.render.render(write_still=True)
