"""Neutral studio, 1:1 head cameras, level-ground distance crops and company at true scale."""
import bpy,numpy as np,sys,json,math
from mathutils import Vector,Matrix,Euler,Quaternion
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from shader import material
w=P/'work'
folder=w/'lit3'
keys=sys.argv[sys.argv.index('--')+1:]
file=w/('uv.blend' if 'raw' in keys else 'stage3.blend')
if 'finish' in keys:
    keys.remove('finish')
    folder=w/'s4/lit'
    file=P/'export/mm6_mep_full.blend'
folder.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(file))
sc=bpy.context.scene
ob=bpy.data.objects['Mep']
arm=ob.parent
level=0
used=slice(None)
if keys and keys[0]=='mesh':
    from trialmesh import replace
    _,series,l,*keys=keys
    level=int(l)
    folder=w/f's4/{series}/lit{level}'
    used=replace(ob,P,series,level,'save' in keys)
    if 'save' in keys:keys.remove('save')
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
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.view_settings.exposure=-2.055
sc.world=bpy.data.worlds.new('Studio sky')
sc.world.color=(.58,.59,.61)
sc.render.resolution_percentage=100
cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.sensor_fit='VERTICAL'
cam.data.sensor_height=24
lights=[]
for power,size,col in [(137,1.45,(1,.978,.955)),(48,1.72,(.89,.94,1)),(68,1.06,(1,.97,.955)),
                       (34,1.4,(1,.98,.963)),(6,.30,(1,1,1)),(35,.76,(.86,.91,1))]:
    data=bpy.data.lights.new('Softbox','AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    data.color=col
    o=bpy.data.objects.new('Softbox',data)
    sc.collection.objects.link(o)
    lights.append(o)



staff=bpy.data.objects['Staff']
prop=w/'company'
staff.data.uv_layers.new().data.foreach_set('uv',np.load(prop/'mep_staff.npz')['uv'].astype('f').ravel())
for tier in 'abc':
    dye=json.loads((prop/f'mep_staff_{tier}.json').read_text())
    staff.data.materials.append(material('prop_'+tier,dye,'mep_staff',prop))
if 'raw' in keys:
    keys.remove('raw')
    for i,part in enumerate(('body','head')):
        m=ob.data.materials[i]
        m.use_nodes=True
        tree=m.node_tree
        n=tree.nodes.new('ShaderNodeTexImage')
        n.image=bpy.data.images.load(str(P/f'meshy/{part}/texture_urls_0_base_color.png'))
        bs=tree.nodes['Principled BSDF']
        tree.links.new(n.outputs[0],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=.84
        bs.inputs['Specular IOR Level'].default_value=.08
    prefix='raw_'
else:prefix=''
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
    mat=material(stem,ramps,stem,src)
    if stem=='pman':
        inp=mat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level']
        mat.node_tree.links.remove(inp.links[0])
        inp.default_value=0
    me.materials.append(mat)
    return obj


def view(key):
    partner=key in ('pman','pmn2')
    ob.hide_render=partner
    extras=[]
    if partner:
        extras=[company(key)]
        if key=='pmn2':extras.append(company(key+'_head'))
    tier,kind=key.split('_',1) if not partner else ('a','front')
    staff.hide_render=kind not in ('grip','palm','armed','fist','cuff')
    if not staff.hide_render:staff.data.materials[0]=bpy.data.materials['prop_'+tier]
    if not prefix:
        for i,name in enumerate(['mep','mep_head']):ob.data.materials[i]=bpy.data.materials[('far_' if level>=2 else '')+name+'_'+tier]
    angle=elevation=distance=0
    center=(0,0,.89)
    span,width,height=1.84,484,840
    if key=='pmn2':
        width=534
        center=(-.075,0,.89)
    if kind.startswith('pose'):
        _,role,k,yaw=kind.split('_')
        k=int(k)
        arm.animation_data.action=bpy.data.actions[role]
        arm.animation_data.action_slot=arm.animation_data.action.slots[0]
        sc.frame_set(k//2,subframe=.5*(k%2))
        angle=float(yaw)
        v=np.load(w/f'{role}_actual.npy',mmap_mode='r')[k]/1000
        t=math.radians(angle)
        u=np.array([math.cos(t),math.sin(t),0])
        x=v@u
        z=v[:,2]
        center=u*((x.max()+x.min())*.5)+[0,0,(z.max()+z.min())*.5]
        width=height=522
        span=max(np.ptp(x),np.ptp(z))*height/450
    elif kind.startswith('look'):
        yaw,pitch=[int(x) for x in kind.split('_')[1:]]
        q=Euler((-math.radians(pitch),0,math.radians(yaw)),'XYZ').to_quaternion()
        half=Quaternion().slerp(q,.5).to_matrix().to_4x4()
        for name in ('B_Neck','B_Head'):
            bone=arm.pose.bones[name]
            pivot=Matrix.Translation(bone.head)
            bone.matrix=pivot@half@pivot.inverted()@bone.matrix
            bpy.context.view_layer.update()
        idx=json.loads((w/'Look40_16.json').read_text()).index(['Standing',0,yaw,pitch])
        ref=np.load(w/'Look40_16_skin.npy',mmap_mode='r')[idx,used]
        actual=np.empty_like(ref,dtype='f')
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',actual.ravel())
        err=float(abs(actual*1000-ref).max())
        print('Look comparison mm',key,err,flush=True)
        assert err<.04
        angle=46 if yaw<0 else -46
        span,width,height=.332,365,364
        center=(0,-.021,1.465)
        elevation=-7
    elif kind.startswith(('face','tiny','game')):
        angle=float(kind.split('_')[1])
        center=(0,0,1.52)
        distance=2
        span,width,height=.429,389,456
        if kind.startswith('game'):
            span,width,height=4*math.tan(math.radians(26))*230/900,206,230
        if kind.startswith('tiny'):span,width,height=.452,78,82
    elif kind=='far':
        center=(0,0,.87)
        distance=7.5
        width,height=146,248
        span=2*distance*math.tan(math.radians(26))*height/900
    elif kind=='armed':pass
    elif kind=='turn':
        angle=32
        center=(-.07,0,.89)
    elif kind in ('back','side','angle'):
        angle={'back':180,'side':-90,'angle':32}[kind]
        span,width,height=1.84,326,584
        if kind=='angle':center=(-.07,0,.89)
    elif kind!='front':
        angle,center,span,width,height,elevation={
           'grip':(-24,(-.357,-.29,1.10),.221,335,342,18),
           'fist':(40,(-.357,-.29,1.10),.221,335,342,-13),
           'cuff':(-105,(-.339,-.094,1.09),.295,384,324,-24),
           'palm':(-46,(.303,-.091,.827),.234,335,342,-36),
           'hand':(65,(.303,-.06,.852),.275,335,342,8),
           'elbow':(94,(.299,-.01,1.001),.314,384,324,-32),
           'heel':(158,(0,-.045,.158),.409,507,332,9),
           'hem':(-26,(0,-.051,.845),.38,465,362,-49),
           'button':(45,(.088,-.109,1.211),.239,335,342,-16),
           'neck':(62,(0,-.04,1.452),.224,375,355,1),
           'trim':(-27,(0,-.118,1.12),.375,385,410,-18),
           'edge':(21,(0,-.12,.832),.284,440,326,-27),
           'nape':(142,(0,.039,1.477),.315,352,350,2),
           'feet':(22,(0,-.06,.153),.43,507,332,11)
        }[kind]
    c=Vector(center)
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    cam.data.type='PERSP' if distance else 'ORTHO'
    cam.data.ortho_scale=span
    cam.data.lens=24*(distance or 1)/span
    cam.location=c+d*(distance or 4)
    cam.location.z=176/103.127492 if distance else c.z+4*math.tan(math.radians(elevation))
    cam.data.shift_y=0
    if kind.startswith(('game','tiny')):
        c.z=cam.location.z-2*math.tan(.02)
        cam.data.shift_y=(1.52-c.z)/span
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    for box,(across,depth,z) in zip(lights,[(-1,1.27,2.38),(1.2,1.54,1.64),(.76,-1,2.32),
                                        (-.58,.95,.32),(.10,1.2,1.92),(-1.35,-.4,1.14)]):
        box.location=u*across+d*depth+Vector((0,0,z))
        box.rotation_euler=(Vector((0,0,1.17))-box.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.cycles.samples=80 if height>=400 else 96
    if kind.startswith('pose'):sc.cycles.samples=32
    sc.render.filepath=str(folder/(prefix+key+'.png'))
    bpy.ops.render.render(write_still=True)
    for obj in extras:obj.hide_render=True
    if kind.startswith(('pose','look')):
        arm.animation_data.action=bpy.data.actions['Standing']
        arm.animation_data.action_slot=arm.animation_data.action.slots[0]
        sc.frame_set(1)
        sc.frame_set(0)
for key in keys:view(key)
