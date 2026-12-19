"""Workbench poses in the house three views, with one shared camera box per pose."""
from pathlib import Path
import bpy,sys,shutil
from mathutils import Vector

p=Path(__file__).resolve().parents[1]
w=p/'work/s7'
folder=w/'shots'
cases=[('Standing',0),('Walking',.23),('Jog',.28),('Attack',.45),('Attack',.89),('Cast',.80),
       ('Hit',.2),('Death',.5),('Dead',0)]
views=dict(front=(0,-1,.15),q34=(.75,-.75,.3),side=(1,0,.15))
models=sys.argv[sys.argv.index('--')+1:]
frames={}
for label in models:
    prop='Staff' in label
    for level in range(4):
        count=1 if prop else len(cases)
        alias='Installed' if label=='A' and level==0 else 'A' if label=='B' and level else None
        if alias:
            for role,t in cases[:count]:
                for view in views:
                    file=f'lod{level}_{view}.png'
                    dest=folder/f'{label}_{role}{round(t*100):02}'
                    dest.mkdir(exist_ok=True,parents=True)
                    shutil.copyfile(folder/f'{alias}_{role}{round(t*100):02}'/file,dest/file)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=str(w/'split'/label/f'lod{level}.glb'),disable_bone_shape=True)
        if not prop:
            arm,=[o for o in scene.objects if o.type=='ARMATURE']
            arm.animation_data.use_nla=False
        obj,=[o for o in scene.objects if o.type=='MESH' and not o.hide_render and (prop or o.find_armature())]
        cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam'))
        scene.collection.objects.link(cam)
        scene.camera=cam
        cam.data.type='ORTHO'
        cam.data.clip_end=50
        scene.render.engine='BLENDER_WORKBENCH'
        sh=scene.display.shading
        sh.light='STUDIO'
        sh.color_type='TEXTURE'
        sh.show_backface_culling=True
        scene.render.film_transparent=True
        scene.view_settings.view_transform='Standard'
        scene.render.resolution_x=scene.render.resolution_y=512
        scene.render.image_settings.color_mode='RGBA'
        for role,t in cases[:count]:
            if not prop:
                a=bpy.data.actions[role]
                arm.animation_data.action=a
                arm.animation_data.action_slot=a.slots[0]
            frame=t*scene.render.fps
            scene.frame_set(int(frame),subframe=frame-int(frame))
            key=prop,role,t
            if key not in frames:
                mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
                v=[mesh.matrix_world@x.co for x in mesh.data.vertices]
                lo=Vector(map(min,zip(*v)))
                hi=Vector(map(max,zip(*v)))
                frames[key]=((lo+hi)*.5,max(hi-lo)*1.15)
            centre,span=frames[key]
            cam.data.ortho_scale=span
            for name,direction in views.items():
                cam.location=centre+Vector(direction).normalized()*span*3
                cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler()
                scene.render.filepath=str(folder/f'{label}_{role}{round(t*100):02}'/f'lod{level}_{name}.png')
                bpy.ops.render.render(write_still=True)
        print('POSES',label,level,flush=True)
