"""Neutral studio, 1:1 head cameras, level-ground distance crops and company at true scale."""
import bpy,numpy as np,sys,json,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from shader import material
w=P/'work'
import os
revision=os.environ.get('FMP_S4C')
folder=w/('lit4c' if revision else 'lit3b')
folder.mkdir(exist_ok=True)
keys=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(w/'stage3.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['PeasantF2']
arm=ob.parent
arm.animation_data.action=bpy.data.actions['Standing']
arm.animation_data.action_slot=arm.animation_data.action.slots[0]
sc.frame_set(0)
sc.render.engine='CYCLES'
sc.cycles.max_bounces=2
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
devices=prefs.get_devices_for_type('OPTIX')
if any(d.type=='OPTIX' for d in devices):
    for device in devices:device.use=device.type=='OPTIX'
    sc.cycles.device='GPU'
    sc.cycles.use_adaptive_sampling=False
sc.render.use_persistent_data=True
print(sc.cycles.device,[(d.name,d.type,d.use) for d in devices],flush=True)
sc.cycles.use_denoising=False
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-1.42
sc.world=bpy.data.worlds.new('Studio sky')
sc.world.color=(.19,.203,.238)
sc.render.resolution_percentage=100
cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.sensor_fit='VERTICAL'
cam.data.sensor_height=24
lights=[]
for power,size,col in [(137,1.08,(1,.84,.69)),(48,1.72,(.75,.85,1)),(68,1.06,(1,.89,.73)),
                       (34,1.4,(1,.91,.86)),(6,.30,(1,1,1)),(35,.76,(.77,.84,1))]:
    data=bpy.data.lights.new('Softbox','AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    data.color=col
    o=bpy.data.objects.new('Softbox',data)
    sc.collection.objects.link(o)
    lights.append(o)


from cameras import bust,roll
def company(stem):
    src=w/'company'
    a=np.load(src/(stem+'.npz'))
    me=bpy.data.meshes.new(stem)
    me.from_pydata(a['v'].tolist(),[],a['tri'].tolist())
    me.update()
    assert not me.validate()
    me.uv_layers.new().data.foreach_set('uv',a['uv'].astype('f').ravel())
    for p in me.polygons:p.use_smooth=True
    me.normals_split_custom_set_from_vertices(a['n'].tolist())
    obj=bpy.data.objects.new(stem,me)
    sc.collection.objects.link(obj)
    ramps=json.loads((src/(stem+'.json')).read_text())
    me.materials.append(material(stem,ramps,stem,src))
    return obj

raw='raw' in keys
if raw:
    keys=[f'head_{i:02}' for i in range(6,12)]+['a_front','a_back','hand_L','chest']
    for mesh,name in [('body','fmp_'),('head','fmp_head_')]:
        mat=bpy.data.materials.new('draw_'+mesh)
        mat.use_nodes=True
        tree=mat.node_tree
        src=tree.nodes.new('ShaderNodeTexImage')
        src.image=bpy.data.images.load(str(P/'meshy'/mesh/'texture_urls_0_base_color.png'))
        tree.links.new(src.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
        tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.84
master=ob.data
def view(key):
    output=('raw_' if raw else '')+key
    key=key.removeprefix('check_')
    clay=key.startswith('clay_')
    key=key.removeprefix('clay_')
    peer=key.split('_')[1] if key.startswith('near_') else key
    ob.data=master
    ob.hide_render=peer in ('gua','pfem','pman')
    company_parts=[company(peer+s) for s in ('','_head')] if ob.hide_render else []
    action='Standing' if key not in ('Walking','Jog') else key
    arm.animation_data.action=bpy.data.actions[action]
    arm.animation_data.action_slot=arm.animation_data.action.slots[0]
    if key.startswith(('bind','head_')):
        arm.data.pose_position='REST'
    else:
        arm.data.pose_position='POSE'
    sc.frame_set(0)
    tier=key[0] if '_' in key and key[0] in 'abc' else 'a'
    if key.startswith('head_'):tier='b'
    ob.data.materials[0]=bpy.data.materials['draw_body' if raw else 'fmp_'+tier]
    ob.data.materials[1]=bpy.data.materials['draw_head' if raw else 'fmp_head_'+tier]
    center=(0,-.018,.94)
    span,width,height=1.99,620,1280
    elevation=distance=angle=0
    if clay:
        mat=bpy.data.materials.new('Porcelain')
        mat.diffuse_color=(.54,.53,.52,1)
        mat.roughness=.86
        ob.data.materials[0]=mat
        ob.data.materials[1]=mat
    if key.startswith('near_'):
        pose=json.loads((P/'review/s4c/perspective.json').read_text())[key]
        center=np.array(pose['center'])*.001
        distance,angle=map(float,key.split('_')[2:])
        width,height=324,390
        span=2*np.linalg.norm(np.array(pose['camera'])*.001-center)*math.tan(math.pi/6)*height/1080
    elif key=='user':
        dist,angle,cx,h,focal,elevation=json.loads((P/'review/s4c/camera.json').read_text())['fit']
        a=math.radians(angle)
        center=(cx*.001*math.cos(a),-.018+cx*.001*math.sin(a),h*.001)
        distance=dist*.001*math.cos(math.radians(elevation))
        width,height=351,417
        span=distance*height/focal
    elif key.startswith('bind'):
        angle,center,span,width,height=0 if key=='bind01' else 180,(0,0,.875),1.838,1024,1536
    elif key.startswith('head_'):
        i=int(key[-2:])
        angle,s,x,y=bust[i] if i!=11 else (48,3.33,627,37)
        t=math.radians(angle)
        center=Vector((0,-.018,1.6497-(627-y)/s/1000))+Vector((math.cos(t),math.sin(t),0))*(627-x)/s/1000
        span,width,height=1.254/s,1254,1254
    elif key.startswith('mip'):
        distance=float(key[3:])
        height=900
        width=670 if distance<5 else 330
        span=2*distance*math.tan(math.radians(26))
        center=(0,-.018,.91)
    elif key.startswith('eye'):
        _,distance,angle=key.split('_')
        distance,angle=float(distance),float(angle)
        center=(0,-.018,1.513)
        span=.425*distance/2
        width,height=432,510
    elif key.startswith(('a_', 'b_', 'c_')):
        side=key[2:]
        angle=dict(front=0,turn=32,back=180,side=90,edge=68,below=26,rear=170)[side]
        if side=='edge':
            center,span,width,height=(.04,-.146,.773),.86,480,936
        if side=='below':
            center,span,width,height,elevation=(0,-.10,.66),.78,630,936,-42
        if side=='rear':
            center,span,width,height,elevation=(0,.06,1.235),.64,555,936,-10
    elif key not in ('gua','pfem','pman','Walking','Jog'):
        angle,center,span,width,height,elevation={
           'bow':(164,(0,.106,1.022),.218,730,780,-8),
           'tie':(135,(-.007,.086,1.408),.24,730,780,-9),
           'hand_L':(78,(.24,-.084,.817),.265,604,855,3),
           'hand_R':(-120,(-.24,-.084,.817),.265,604,855,-5),
           'cuff_L':(134,(.24,-.077,.89),.149,604,560,4),
           'cuff_R':(-130,(-.24,-.077,.89),.149,604,560,1),
           'chest':(22,(0,-.031,1.21),.434,1140,910,8),
           'shoes':(21,(-.014,-.027,.1),.31,1360,620,0)
        }[key]
    elif key in ('Walking','Jog'):
        width=1060
        angle=28
    c=Vector(center)
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    cam.data.type='PERSP' if distance else 'ORTHO'
    cam.data.ortho_scale=span
    cam.data.lens=24*(distance or 1)/span
    cam.location=c+d*(distance or 4)
    cam.location.z=176/105.6564 if distance else c.z+4*math.tan(math.radians(elevation))
    if key.startswith('near_'):cam.location=Vector(np.array(pose['camera'])*.001)
    if key=='user':cam.location.z=c.z+distance*math.tan(math.radians(elevation))
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    if key=='head_07':cam.rotation_euler.rotate_axis('Z',math.radians(roll[7]))
    for box,(across,depth,z) in zip(lights,[(-1,1.27,2.38),(1.2,1.54,1.64),(.76,-1,2.32),
                                        (-.58,.95,.32),(.10,1.2,1.92),(-1.35,-.4,1.14)]):
        box.location=u*across+d*depth+Vector((0,0,z))
        box.rotation_euler=(Vector((0,0,1.17))-box.location).to_track_quat('-Z','Y').to_euler()
    # A low bounce card keeps the leather visible beneath the skirt.
    lights[-1].location=u*.66+d*.81+Vector((0,0,.065))
    lights[-1].rotation_euler=(Vector((0,0,.07))-lights[-1].location).to_track_quat('-Z','Y').to_euler()
    lights[-1].data.energy=18 if key=='shoes' else 8
    lights[-1].data.size=.46
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.cycles.samples=72 if raw else 128 if height==1254 else 80
    sc.render.filepath=str(folder/(output+'.png'))
    bpy.ops.render.render(write_still=True)
    for obj in company_parts:obj.hide_render=True
for key in keys:view(key)
