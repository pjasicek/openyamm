"""Render exact shared cameras and action times, including the back of the folded and extended wings."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

folder=Path(sys.argv[sys.argv.index('--')+1])
sources=sys.argv[sys.argv.index('--')+2:]
views=[('spread','Standing',.35,(0,-1,.17)),('reverse','Walking',.35,(.4,1,-.28)),
       ('strike','Attack',1.181,(.4,-1,.13)),('palm','Cast',1.09,(-.5,-1,.2)),
       ('fold','Dead',0,(.55,.8,.55))]
cameras={k:(Vector(v[0]),v[1]) for k,v in json.loads((folder/'cameras.json').read_text()).items()}
for src in sources:
 for tier in range(556,559):
  loc=folder/f'{src}-{tier}'
  for lod in (2,3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(loc/f'lod{lod}.glb'))
    scene=bpy.context.scene
    camera=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam'))
    scene.collection.objects.link(camera);scene.camera=camera
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='STUDIO'
    scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_backface_culling=True
    scene.render.film_transparent=True
    scene.render.resolution_x=scene.render.resolution_y=512
    scene.view_settings.view_transform='Standard'
    for name,action,t,view in views:
        arm=next(o for o in scene.objects if o.type=='ARMATURE')
        anim=arm.animation_data
        for track in anim.nla_tracks:track.mute=True
        matches=[a for a in bpy.data.actions if a.name.lower().split('|')[-1].split('.')[0]==action.lower() or a.name.lower()==action.lower()]
        assert matches,(action,[a.name for a in bpy.data.actions])
        anim.action=matches[0]
        if anim.action.slots:anim.action_slot=anim.action.slots[0]
        frame=t*scene.render.fps/scene.render.fps_base
        scene.frame_set(int(frame),subframe=frame-int(frame))
        if name not in cameras:
            deps=bpy.context.evaluated_depsgraph_get()
            xyz=[o.matrix_world@v.co for obj in scene.objects if obj.type=='MESH'
                 for o in [obj.evaluated_get(deps)] for v in o.data.vertices]
            lo=Vector(map(min,zip(*xyz)));hi=Vector(map(max,zip(*xyz)))
            cameras[name]=((lo+hi)*.5,max(hi-lo)*1.20)
        center,size=cameras[name]
        camera.data.type='ORTHO';camera.data.ortho_scale=size
        camera.location=center+Vector(view).normalized()*size*3
        camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(loc/f'lod{lod}_{name}.png')
        bpy.ops.render.render(write_still=True)
(folder/'cameras.json').write_text(json.dumps({key:[list(center),size] for key,(center,size) in cameras.items()},indent=2))
