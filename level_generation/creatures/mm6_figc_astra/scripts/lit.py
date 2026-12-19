"""All reviews carry the source equipment on the corresponding Standing pose."""
import bpy,numpy as np,sys,json,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from shader import material
w=P/'work'
folder=w/'lit'
folder.mkdir(exist_ok=True)
keys=sys.argv[sys.argv.index('--')+1:]
archive=keys[0][2:] if keys[:1] in (['--4b'],['--4c'],['--5b'],['--7']) else ''
archived=bool(archive)
if archived: keys=keys[1:]
master=w/('s'+archive)/'work' if archived else w
bpy.ops.wm.open_mainfile(filepath=str(master/'figc_astra.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['FighterChain']
arm=ob.parent
arm.animation_data.action=bpy.data.actions['Standing']
arm.animation_data.action_slot=arm.animation_data.action.slots[0]
sc.frame_set(0)
sc.render.engine='CYCLES'
sc.cycles.max_bounces=2
sc.cycles.use_denoising=True
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.97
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

def prop(stem,posed=False):
    a=np.load(w/('view_'+stem+'.npz'))
    me=bpy.data.meshes.new(stem)
    me.from_pydata(a['posed' if posed else 'v'].tolist(),[],a['tri'].tolist())
    me.update()
    assert not me.validate()
    me.uv_layers.new().data.foreach_set('uv',a['uv'].astype('f').ravel())
    for p in me.polygons:p.use_smooth=True
    me.normals_split_custom_set_from_vertices(a['posed_n' if posed else 'n'].tolist())
    obj=bpy.data.objects.new(stem,me)
    sc.collection.objects.link(obj)
    for k,r in zip('abc',json.loads((w/(stem+'.json')).read_text())):
        name=stem+'_'+k
        if name not in bpy.data.materials:material(name,r,stem,w,stem=='pole')
    me.materials.append(bpy.data.materials[stem+'_a'])
    return obj
gear=[prop('Shield',True),prop('Axe',True)]

def view(key):
    k,side=key[0],key[1:]
    tier={'i':'a','j':'b','k':'c','g':'a'}.get(k,k)
    for obj,stem in zip(old,['old','Shield','Axe']):
        obj.data.materials[0]=bpy.data.materials[stem+'_'+tier]
    for o in old:o.hide_render=k not in 'ijk'
    for o in guard:o.hide_render=k!='g'
    for o in [ob]+gear:o.hide_render=k in 'ijkg'
    for i,stem in enumerate(('figc','figc_head')):
        ob.data.materials[i]=bpy.data.materials[stem+'_'+tier]
    for obj,stem in zip(gear,['Shield','Axe']):
        obj.data.materials[0]=bpy.data.materials[stem+'_'+tier]
    distance=0
    center=(0,-.045,.92)
    span,width,height=2.03,806,1210
    elevation=0
    if side.isdigit():
        angle=0
        distance=int(side)
        width,height=480,860
    elif side in ('front','turn','back'):
        angle=dict(front=0,turn=-35,back=180)[side]
        if side=='turn':center=(.055,-.033,.92)
    else:
        angle,center,span,width,height,elevation={
           'face':(0,(0,-.041,1.635),.358,916,912,0),
           'profile':(-29,(0,-.04,1.631),.368,916,912,0),
           'tabard':(-8,(-.03,-.12,1.222),.478,912,864,3),
           'shoulder':(-39,(-.235,.0,1.362),.48,924,792,11),
           'grip':(-59,(-.32,-.081,.91),.346,780,690,6),
           'hand':(121,(.305,-.276,1.094),.361,780,690,13),
           'greave':(-25,(-.17,-.045,.285),.425,620,850,4),
           'knee':(-26,(-.154,-.053,.485),.432,780,706,11),
           'shoes':(32,(-.016,-.05,.098),.389,964,546,18)
           }[side]
    c=Vector(center)
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    cam.data.type='PERSP' if distance else 'ORTHO'
    cam.data.ortho_scale=span
    cam.data.lens=24/(2*math.tan(math.radians(26)))
    cam.location=c+d*(distance or 4)
    cam.location.z=1.44 if distance else c.z+4*math.tan(math.radians(elevation))
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    for box,(across,depth,z) in zip(lights,[(-1,1.27,2.38),(1.2,1.54,1.64),(.76,-1,2.32),
                                        (-.58,.95,.32),(.10,1.2,1.92),(-1.35,-.4,1.14)]):
        box.location=u*across+d*depth+Vector((0,0,z))
        box.rotation_euler=(Vector((0,0,1.17))-box.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.cycles.samples=6 if not distance else 8
    sc.render.filepath=str(folder/(('4b_' if archived else '')+key+'.png'))
    bpy.ops.render.render(write_still=True)
if keys[:1]==['shoulders']:
    from shoulders import render
    render(sc,cam,ob,gear,lights,archive,keys[1:])
else:
    old=[prop('old'),prop('Shield'),prop('Axe')]
    guard=[prop('guard'),prop('guard_head'),prop('pole')]
    for key in keys: view(key)
