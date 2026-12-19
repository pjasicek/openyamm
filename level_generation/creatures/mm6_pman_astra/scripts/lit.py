"""Neutral studio, 1:1 head cameras, level-ground distance crops and company at true scale."""
import bmesh,bpy,numpy as np,sys,json,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from shader import material
w=P/'work'
folder=w/'lit3'
folder.mkdir(exist_ok=True)
keys=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(w/'stage3.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['Peasant']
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


from cameras import bust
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

master=ob.data
def view(key):
    output=key
    key=key.removeprefix('check_')
    ob.data=master
    ob.hide_render=key in ('gua','pfem')
    company_parts=[company(key+s) for s in ('','_head')] if ob.hide_render else []
    action='Standing' if key not in ('Walking','Jog') else key
    arm.animation_data.action=bpy.data.actions[action]
    arm.animation_data.action_slot=arm.animation_data.action.slots[0]
    if key.startswith('bind'):
        arm.data.pose_position='REST'
    else:
        arm.data.pose_position='POSE'
    sc.frame_set(0)
    tier=key[0] if '_' in key and key[0] in 'abc' else 'a'
    ob.data.materials[0]=bpy.data.materials['pman_'+tier]
    center=(0,-.018,.92)
    span,width,height=1.96,720,1536
    elevation=distance=angle=0
    if key.startswith('bind'):
        angle,center,span,width,height=0 if key=='bind01' else 180,(0,0,.875),1.838,1024,1536
    elif key.startswith('head_'):
        i=int(key[-2:])
        angle,s,x,y,depth=bust[i]
        t=math.radians(angle)
        center=Vector((0,-.018,1.75-(627-y)/s/1000))+Vector((math.cos(t),math.sin(t),0))*(627-x)/s/1000
        span,width,height=1.254/s,1254,1254
        # Horizontal bust cut at the matching master's shoulder line, only on the review copy.
        ob.data=master.copy()
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        normals=[n.vector.copy() for n in master.corner_normals]
        source=bm.loops.layers.int.new('source_corner')
        for f in bm.faces:
            for loop,index in zip(f.loops,master.polygons[f.index].loop_indices):loop[source]=index
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                              plane_co=(0,0,1.75-depth*.001),plane_no=(0,0,1),clear_inner=True)
        corner=[normals[loop[source]] for f in bm.faces for loop in f.loops]
        bm.to_mesh(ob.data)
        ob.data.normals_split_custom_set(corner)
        bm.free()
    elif key.startswith('mip'):
        distance=float(key[3:])
        height=900
        width=670 if distance<5 else 330
        span=2*distance*math.tan(math.radians(26))
        center=(0,-.018,.91)
    elif key.startswith('eye'):
        _,distance,angle=key.split('_')
        distance,angle=float(distance),float(angle)
        center=(0,-.018,1.599)
        span=.425*distance/2
        width,height=568,672
    elif key.startswith(('a_', 'b_', 'c_')):
        side=key[2:]
        angle=dict(front=0,turn=32,back=180,side=90,hem=147,inside=-141)[side]
        if side=='hem':
            center,span,width,height,elevation=(0,.012,.846),.34,1350,810,-6
        if side=='inside':
            center,span,width,height,elevation=(0,.012,.827),.334,1350,810,-23
    elif key not in ('gua','pfem','Walking','Jog'):
        angle,center,span,width,height,elevation={
           'neck':(22,(0,-.05,1.477),.325,996,916,6),
           'belt':(9,(0,-.08,1.08),.255,1240,776,3),
           'band':(58,(.216,.035,1.235),.268,920,920,5),
           'hand_L':(75,(.276,-.067,.838),.258,790,930,3),
           'hand_R':(-111,(-.276,-.067,.838),.258,790,930,3),
           'chest':(22,(0,-.031,1.305),.436,1320,974,8),
           'shoes':(24,(-.014,-.027,.056),.29,1320,704,19)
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
    cam.location.z=176/101.19956 if distance else c.z+4*math.tan(math.radians(elevation))
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    for box,(across,depth,z) in zip(lights,[(-1,1.27,2.38),(1.2,1.54,1.64),(.76,-1,2.32),
                                        (-.58,.95,.32),(.10,1.2,1.92),(-1.35,-.4,1.14)]):
        box.location=u*across+d*depth+Vector((0,0,z))
        box.rotation_euler=(Vector((0,0,1.17))-box.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.cycles.samples=96 if height==1254 else 72
    sc.render.filepath=str(folder/(output+'.png'))
    bpy.ops.render.render(write_still=True)
    for obj in company_parts:obj.hide_render=True
for key in keys:
    if key!='checker':
        view(key)
        continue
    # Last, on review-only materials. Each square spans 32 colour texels.
    assert key==keys[-1]
    for mat,scale in [(bpy.data.materials['pman_a'],64),(bpy.data.materials['pman_head'],32)]:
        tree=mat.node_tree
        bs=tree.nodes['Principled BSDF']
        grid=tree.nodes.new('ShaderNodeTexChecker')
        grid.inputs['Scale'].default_value=scale
        tree.links.new(tree.nodes.new('ShaderNodeTexCoord').outputs['UV'],grid.inputs['Vector'])
        tree.links.new(grid.outputs['Color'],bs.inputs['Base Color'])
        for name in ('Normal','Metallic','Specular IOR Level','Roughness'):
            for link in list(bs.inputs[name].links):tree.links.remove(link)
    view('check_a_turn')
    view('check_a_back')
    view('check_head_07')
