"""Standing reviews with the contact-tested pole and the original source for comparison."""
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
even=keys[0] in ('before','after')
stage=keys.pop(0) if even else ''
source=w/'before' if stage=='before' else w
bpy.ops.wm.open_mainfile(filepath=str(source/'gua_astra.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['Guard']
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

if even:
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(1,1,1,1)
    bg.inputs[1].default_value=1
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    sc.view_settings.exposure=0
    for box in lights:box.hide_render=True

def prop(stem,posed=False):
    a=np.load(w/(stem+'.npz'))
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
        if name not in bpy.data.materials:material(name,r,stem,w,True)
    me.materials.append(bpy.data.materials[stem+'_a'])
    return obj
pole=prop('pole',True)
old=[prop('old'),prop('old_head'),prop('pole')]
def view(key):
    k,side=key[0],key[1:]
    installed=k=='i'
    tier='a' if installed else k
    for o in old:o.hide_render=not installed
    ob.hide_render=pole.hide_render=installed
    for i,stem in enumerate(('gua','gua_head')):
        ob.data.materials[i]=bpy.data.materials[stem+'_'+tier]
    pole.data.materials[0]=bpy.data.materials['pole_'+tier]
    distance=0
    center=(0,-.045,.92)
    span,width,height=2.04,830,1536
    elevation=0
    if side.isdigit():
        angle=0
        distance=int(side)
        width,height=658,1160
    elif side in ('front','turn','back'):
        angle=dict(front=0,turn=-35,back=180)[side]
        if side=='turn':center=(-.075,-.033,.92)
    else:
        angle,center,span,width,height,elevation={
           'face':(0,(.004,-.043,1.701),.397,1200,1200,0),
           'profile':(-24,(.004,-.043,1.701),.397,1080,1080,0),
           'seam':(27,(0,-.05,1.51),.312,1152,800,7),
           'nape':(155,(0,.07,1.52),.334,1080,792,11),
           'grip':(-49,(-.37,-.266,.973),.247,832,800,7),
           'hand':(57,(.336,-.01,.90),.266,800,832,4),
           'hem':(10,(0,-.065,.97),.448,1080,864,3),
           'shoes':(24,(-.02,-.05,.105),.419,1140,612,13)
           }[side]
    c=Vector(center)
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    cam.data.type='PERSP' if distance else 'ORTHO'
    cam.data.ortho_scale=span
    cam.data.lens=24/(2*math.tan(math.radians(26)))
    cam.location=c+d*(distance or 4)
    cam.location.z=176/107.27 if distance else c.z+4*math.tan(math.radians(elevation))
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    for box,(across,depth,z) in zip(lights,[(-1,1.27,2.38),(1.2,1.54,1.64),(.76,-1,2.32),
                                        (-.58,.95,.32),(.10,1.2,1.92),(-1.35,-.4,1.14)]):
        box.location=u*across+d*depth+Vector((0,0,z))
        box.rotation_euler=(Vector((0,0,1.17))-box.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.cycles.samples=10 if not distance else 12
    sc.render.filepath=str(folder/(stage+key+'.png'))
    bpy.ops.render.render(write_still=True)
for key in keys: view(key)
