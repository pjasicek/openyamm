"""Paired 1:1 renders of the viewer meshes at projected LOD switch heights."""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector
P=Path(__file__).resolve().parents[1]
src=P/'review/viewer'
out=P/'work/s4/shots'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
sc.render.engine='CYCLES'
sc.cycles.max_bounces=2
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
devices=prefs.get_devices_for_type('OPTIX')
if any(d.type=='OPTIX' for d in devices):
    for device in devices:device.use=device.type=='OPTIX'
    sc.cycles.device='GPU'
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.denoiser='OPTIX'
    sc.cycles.denoising_use_gpu=True
sc.render.use_persistent_data=True
print(sc.cycles.device,[(d.name,d.type,d.use) for d in devices],flush=True)
sc.cycles.use_denoising=True
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='None'
sc.view_settings.exposure=-1.68
sc.world=bpy.data.worlds.new('Studio sky')
sc.world.color=(.19,.203,.238)
sc.render.resolution_percentage=100
cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.sensor_fit='VERTICAL'
cam.data.sensor_height=24
lights=[]
for power,size,col in [(137,1.08,(1,.919,.827)),(48,1.72,(.75,.85,1)),(68,1.06,(1,.94,.88)),
                       (34,1.4,(1,.968,.95)),(6,.30,(1,1,1)),(35,.76,(.77,.84,1))]:
    data=bpy.data.lights.new('Softbox','AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    data.color=col
    o=bpy.data.objects.new('Softbox',data)
    sc.collection.objects.link(o)
    lights.append(o)


sc.cycles.samples=24
for light,pos in zip(lights,[(-1,-1.27,2.38),(1.2,-1.54,1.64),(.76,1,2.32),
                             (-.62,-1.66,.61),(.10,-1.43,1.92),(-1.35,.4,1.14)]):
    light.location=pos
    light.rotation_euler=(Vector((0,0,1.17))-light.location).to_track_quat('-Z','Y').to_euler()
focal=540/math.tan(math.radians(26))
def render(name,pixels,target=(0,0,.9),angle=0,tilt=0,span=1.8,aspect=.76):
    radius=span*focal/pixels
    yaw=math.radians(angle)
    elev=math.radians(tilt) if tilt else math.asin((1.761-target[2])/radius)
    cam.location=Vector(target)+Vector((math.sin(yaw)*math.cos(elev),-math.cos(yaw)*math.cos(elev),math.sin(elev)))*radius
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    h=round(pixels*1.14)
    sc.render.resolution_y=h
    sc.render.resolution_x=round(h*aspect)
    cam.data.lens=focal*24/h
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)

for level,steps in enumerate([(630,450),(450,180),(180,72),(72,)]):
    for tier in 'abcd':
        for name in [f'pmn2_{tier}_lod{level}',f'ash_lod{level}']:
            bpy.ops.import_scene.gltf(filepath=str(src/(name+'.glb')),bone_heuristic='BLENDER',disable_bone_shape=True)
        # Reconnect the game specular mask after glTF import.
        for mat in bpy.data.materials:
            if not mat.node_tree:continue
            nodes=mat.node_tree.nodes
            bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
            orm=bs.inputs['Roughness'].links[0].from_node
            spec=nodes.new('ShaderNodeMath')
            spec.operation='MULTIPLY'
            spec.inputs[1].default_value=.5
            mat.node_tree.links.new(orm.outputs[0],spec.inputs[0])
            mat.node_tree.links.new(spec.outputs[0],bs.inputs['Specular IOR Level'])
        arm,=[o for o in sc.objects if o.type=='ARMATURE']
        staff=sc.objects['Staff']
        assert len(sc.objects['Mage'].data.polygons)==[11988,7072,3836,2516][level]
        assert len(staff.data.polygons)==[592,384,160,94][level]
        arm.animation_data.use_nla=False
        def pose(k,t):
            act=bpy.data.actions[k]
            arm.animation_data.action=act
            arm.animation_data.action_slot=act.slots[0]
            assert abs(float(act.frame_range[1])-round(float(act.frame_range[1])*2)*.5)<.001
            sc.frame_set(int(t*30),subframe=t*30%1)
            from mathutils import Matrix
            if k=='Attack':assert abs(act.frame_range[1]-36.5)<.001
            staff.matrix_world=arm.matrix_world@arm.pose.bones['Staff'].matrix@Matrix.Rotation(-math.pi/2,4,'X')
        pose('Standing',0)
        if 'surfaces' in sys.argv:
            sys.path.insert(0,str(P/'scripts'))
            from render5 import surfaces
            surfaces(sc,lights,cam,P/'work/s5')
            break
        for size in steps:render(f'{tier}{level}_{size}',size)
        if level==0 and tier=='a':
            for k,t,angle in [('Standing',0,35),('Walking',.28,66),('Jog',.19,-60),('Running',.07,80),
                              ('Attack',.98,25),('Cast',.98,15),('Hit',.24,30),('Fidget',1.25,10),
                              ('Death',.72,-58),('Dead',0,-32)]:
                pose(k,t)
                centre,tilt,span=(0,0,1.00),12,2.1
                if k in ['Attack','Cast']:centre,span=(0,-.22,1.23),2.6
                if k=='Dead':centre,tilt,span=(0,.46,.39),61,2.5
                if k=='Death':centre,tilt,span=(0,.43,.84),14,2.6
                render(k,412,centre,angle,tilt,span,1.0)
        for ob in list(sc.objects):
            if ob.type in ('ARMATURE','MESH','EMPTY'):bpy.data.objects.remove(ob,do_unlink=True)
        for act in list(bpy.data.actions):bpy.data.actions.remove(act)
        bpy.data.orphans_purge(do_recursive=True)
    if 'surfaces' in sys.argv:break
