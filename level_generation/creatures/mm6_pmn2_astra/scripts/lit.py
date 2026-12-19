"""Neutral studio, 1:1 head cameras, level-ground distance crops and company at true scale."""
import bpy,numpy as np,sys,json,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from shader import material
w=P/'work/s3b'
folder=w/'lit3'
folder.mkdir(exist_ok=True)
keys=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(w/'stage3.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['Mage']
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

staff=bpy.data.objects['Ash staff']
body=ob.data
def view(key):
    ob.data=body
    other=key in ('gua','pfem','pman')
    ob.hide_render=other or key in ('club','staff')
    staff.hide_render=other or key.startswith(('head_','eye')) or key in ('neck','inside')
    company_parts=[company(key+s) for s in ('','_head')] if other else []
    action=key if key in ['Attack','Dead'] else 'Standing'
    arm.animation_data.action=bpy.data.actions[action]
    arm.animation_data.action_slot=arm.animation_data.action.slots[0]
    arm.data.pose_position='REST' if key.startswith('head_') else 'POSE'
    if action=='Attack': sc.frame_set(29,subframe=.4)
    else:sc.frame_set(0)
    tier=key[0] if key[1]=='_' else 'a'
    ob.data.materials[0]=bpy.data.materials['Mage_'+tier.upper()]
    center=(0,-.018,.91)
    span,width,height=1.96,458,694
    elevation=distance=angle=0
    if key=='inside':
        # Lift the sewn cape out only in this unsaved diagnostic view to see the entire lining.
        import bmesh
        tags=np.load(P/'work/s3a/bound.npz')['tag']
        bm=bmesh.new()
        ob.data=body.copy()
        bm.from_mesh(ob.data)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if tags[f.index] not in ('Mantle','Lining','Collar','Binding') or max(v.index for v in f.verts)>=3100],context='FACES')
        bm.to_mesh(ob.data)
        bm.free()
        angle,center,span,width,height,elevation=(160,(0,.043,1.31),.538,896,618,-81)
    elif key.startswith('head_'):
        i=int(key[-2:])
        angle,s,x,y,depth=bust[i]
        t=math.radians(angle)
        center=Vector((0,-.027,1.8-(627-y)/s/1000))+Vector((math.cos(t),math.sin(t),0))*(627-x)/s/1000
        span,width,height=1.254/s,1254,1254
    elif key.startswith('mip'):
        _,distance,angle=key.split('_')
        distance,angle=float(distance),float(angle)
        height=1080
        width=670 if distance<5 else 330
        span=2*distance*math.tan(math.radians(26))
    elif key.startswith('eye'):
        _,distance,angle=key.split('_')
        distance,angle=float(distance),float(angle)
        center=(.008,-.025,1.645)
        span=.398*distance/2
        width,height=390,460
    elif key[1]=='_':
        angle=dict(front=0,turn=34,back=180,side=90)[key[2:]]
        center=(-.075,-.09,.91)
    elif not other:
        angle,center,span,width,height,elevation={
           'neck':(20,(0,-.047,1.505),.292,806,598,5),
           'belt':(5,(0,-.105,1.01),.439,900,660,3),
           'elbow':(112,(.302,.01,1.086),.485,512,730,6),
           'hand_L':(60,(.35,-.061,.825),.266,502,600,4),
           'hand_R':(-30,(-.509,-.26,1.171),.246,502,600,14),
           'boots':(26,(0,-.04,.21),.601,824,714,12),
           'lining':(-137,(0,.083,1.33),.47,896,618,-63),
           'hem':(161,(0,.012,1.33),.52,896,618,1),
           'staff':(0,(-.505,-.31,.849),1.788,155,1340,0),
           'club':(39,(-.506,-.319,1.541),.365,440,900,12),
           'Attack':(8,(0,.04,.927),2.16,734,790,7),
           'Dead':(-110,(-.146,.52,.196),1.648,1056,790,43)
        }[key]
    c=Vector(center)
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    cam.data.type='PERSP' if distance else 'ORTHO'
    cam.data.ortho_scale=span
    cam.data.lens=24*(distance or 1)/span
    cam.location=c+d*(distance or 4)
    cam.location.z=176/99.944016 if distance else c.z+4*math.tan(math.radians(elevation))
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    for box,(across,depth,z) in zip(lights,[(-1,1.27,2.38),(1.2,1.54,1.64),(.76,-1,2.32),
                                        (-.62,1.66,.61),(.10,1.43,1.92),(-1.35,-.4,1.14)]):
        box.location=u*across+d*depth+Vector((0,.52 if action=='Dead' else 0,z))
        box.rotation_euler=(Vector((0,0,1.17))-box.location).to_track_quat('-Z','Y').to_euler()
    if key=='inside':
        # The cavity faces away from the studio lights. Add a white diffuse inspection light.
        fill=lights[3]
        fill.location=(0,.06,.36)
        fill.rotation_euler=(Vector((0,.02,1.34))-fill.location).to_track_quat('-Z','Y').to_euler()
        fill.data.energy=61
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.cycles.samples=32 if height==1254 else 24
    sc.render.filepath=str(folder/(key+'.png'))
    bpy.ops.render.render(write_still=True)
    if key=="inside":fill.data.energy=34
    for obj in company_parts:obj.hide_render=True
for key in keys:view(key)
