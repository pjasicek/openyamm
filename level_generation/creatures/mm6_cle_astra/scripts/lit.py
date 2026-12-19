"""Neutral studio, 1:1 head cameras, level-ground distance crops and company at true scale."""
import bmesh,bpy,numpy as np,sys,json,math
from mathutils import Vector,Matrix
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from shader import material
w=P/'work'
s4b='s4b' in sys.argv
s4='s4' in sys.argv or s4b
folder=w/('lit4b' if s4b else 'lit4' if s4 else 'lit3')
folder.mkdir(exist_ok=True)
keys=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(w/('stage4.blend' if s4 else 'stage3.blend')))
sc=bpy.context.scene
ob=bpy.data.objects['Cleric']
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
sc.view_settings.exposure=-1.78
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

with bpy.data.libraries.load(str(w/'staff_stage3.blend')) as (src,dst):
    dst.objects=['Staff']
staff=dst.objects[0]
sc.collection.objects.link(staff)
if s4b:
    # These portrait views use the same head and attached staff as the in-game pass.
    for im in bpy.data.images:
        if im.packed_file:
            path=P/'textures'/im.name
            assert path.exists()
            im.unpack(method='REMOVE')
            im.filepath=str(path)
            im.reload()
            im.pack()
    for mat in bpy.data.materials:
        if mat.use_nodes:
            bs=mat.node_tree.nodes.get('Principled BSDF')
            if not bs:continue
            for key,amount in [('Metallic',0),('Specular IOR Level',0 if mat.name=='cle_head' else .045)]:
                slot=bs.inputs[key]
                for link in list(slot.links):mat.node_tree.links.remove(link)
                slot.default_value=amount
master=ob.data
tags=np.load(w/'bound.npz')['tag']
cloak=np.isin(tags,'Collar Inner Cloak Piping Ankh'.split())
def isolate(keep):
    copy=master.copy()
    bm=bmesh.new()
    bm.from_mesh(copy)
    ns=np.array([i.vector[:] for i in copy.corner_normals]).reshape(-1,3)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep[f.index]],context='FACES')
    bm.to_mesh(copy)
    bm.free()
    copy.normals_split_custom_set(ns[np.repeat(keep,3)].tolist())
    return copy
def view(key):
    ob.data=master
    ob.hide_render=key in ('gua','pfem','pman')
    company_parts=[company(key+s) for s in ('','_head')] if ob.hide_render else []
    action=next((k for k in ('Attack','Cast') if key.startswith(k)),'Standing')
    arm.animation_data.action=bpy.data.actions[action]
    arm.animation_data.action_slot=arm.animation_data.action.slots[0]
    f={'Attack':32,'Cast':33,'Standing':0}[action]
    sc.frame_set(f//2,subframe=.5*(f%2))
    pb=arm.pose.bones['Staff']
    staff.matrix_world=pb.matrix@pb.bone.matrix_local.to_3x3().inverted().to_4x4()
    staff.hide_render=True
    tier=key[0] if '_' in key and key[0] in 'abc' else 'a'
    ob.data.materials[0]=bpy.data.materials['cle_'+tier]
    center=(0,0,.91)
    span,width,height=1.96,760,1180
    elevation=distance=angle=0
    if key.startswith('head_'):
        i=int(key[-2:])
        angle,s,x,y,depth=bust[i]
        t=math.radians(angle)
        scale=1.578/1.75
        center=(Vector((0,-.018,1.75-(627-y)/s/1000))+Vector((math.cos(t),math.sin(t),0))*(627-x)/s/1000)*scale
        span,width,height=1.254/s*scale,1254,1254
        ob.data=isolate(np.load(w/'bound.npz')['head']|(tags=='Neck'))
    elif key.startswith('eye'):
        _,distance,angle=key.split('_')
        staff.hide_render=angle=='80'  # The near crossbar occludes the face in this portrait.
        distance,angle=float(distance),float(angle)
        center=(0,-.018,1.445)
        span=.40*distance/2
        width,height=334,388
    elif key in ('gua','pfem','pman','line'):
        if key=='line':
            staff.hide_render=False
            center=(.105,0,.91)
        else:
            for obj in company_parts:
                obj.scale=(dict(gua=107.27,pfem=106.6034,pman=101.19956)[key]/110,)*3
    elif key.startswith(('a_', 'b_', 'c_')):
        side=key[2:]
        angle=dict(front=0,turn=-40,back=180,side=-90,rear=-135,hem=149,inside=21,slit=53)[side]
        center=(.108,-.02,.806) if side in ('front','back') else (.115,.054,.806)
        span,width,height=1.745,768,1152
        if side=='hem':
            center,span,width,height,elevation=(0,.13,.183),.446,984,518,4
        elif side=='slit':
            center,span,width,height,elevation=(0,-.061,.571),.712,724,810,-7
        elif side=='inside':
            ob.data=isolate(cloak)
            center,span,width,height,elevation=(0,.08,.729),1.46,650,1010,-8
        else:staff.hide_render=False
    elif action!='Standing':
        side=key.split('_')[1]
        angle=dict(front=0,side=90,back=180,under=145,pit=-20)[side]
        if side in ('under','pit'):
            ob.data=isolate(~cloak)
            center,span,width,height,elevation=(0,0,1.085),1.135,924,840,-14
        else:
            staff.hide_render=False
            center=(.012,-.38 if side=='side' else 0,.875)
            span,width,height=1.9,850,978
    elif key.startswith('staff'):
        ob.hide_render=True
        staff.hide_render=False
        staff.matrix_world=Matrix.Rotation(math.radians(30.363),4,'Z')
        angle,center,span,width,height={
            'staff':(4,(0,0,-.281),1.67,166,1350),
            'staff_top':(18,(0,0,.40),.28,582,820),
            'staff_wood':(10,(0,0,-.381),.216,322,650),
            'staff_foot':(15,(0,0,-1.03),.14,290,541)
        }[key]
    else:
        staff.hide_render=key!='hand_L'
        angle,center,span,width,height,elevation={
           'belt':(8,(0,-.094,.893),.272,916,612,6),
           'hand_L':(32,(.477,-.139,1.09),.21,840,670,8),
           'hand_R':(-61,(-.302,-.090,.797),.294,680,826,7),
           'bib':(13,(0,-.052,1.272),.319,997,544,6),
           'boots':(26,(0,-.063,.105),.345,946,600,14)
        }[key]
    c=Vector(center)
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    cam.data.type='PERSP' if distance else 'ORTHO'
    cam.data.ortho_scale=span
    cam.data.lens=24*(distance or 1)/span
    cam.location=c+d*(distance or 4)
    cam.location.z=176/110 if distance else c.z+4*math.tan(math.radians(elevation))
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    for box,(across,depth,z) in zip(lights,[(-1,1.27,2.38),(1.2,1.54,1.64),(.76,-1,2.32),
                                        (-.58,.95,.32),(.10,1.2,1.92),(-1.35,-.4,1.14)]):
        offset=-1.082 if key.startswith('staff') else 0
        box.location=u*across+d*depth+Vector((0,0,z+offset))
        box.rotation_euler=(Vector((0,0,1.17+offset))-box.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.cycles.samples=160 if height==1254 else 128
    sc.render.filepath=str(folder/(key+'.png'))
    bpy.ops.render.render(write_still=True)
    for obj in company_parts:obj.hide_render=True
if __name__=='__main__':
    for key in keys:
        if key not in ('s4','s4b'):view(key)
