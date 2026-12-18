"""Light the packed materials in Cycles in the matching master cameras."""
import sys,bpy,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from landmarks import cameras
bpy.ops.wm.open_mainfile(filepath=str(P/'work/pfem_astra.blend'))
sc=bpy.context.scene
ob,=[o for o in sc.objects if o.type=='MESH']
sc.render.engine='CYCLES'
sc.cycles.samples=10
sc.cycles.max_bounces=2
sc.cycles.use_denoising=True
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.90
sc.world=bpy.data.worlds.new("Sky")
sc.world.color=(.087,.091,.105)
sc.render.resolution_percentage=100
cam=bpy.data.objects.new('Review',bpy.data.cameras.new("Orthographic"))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.type='ORTHO'
lights=[]
for power,size in [(114,1.34),(40,2.3),(83,1.55),(11,1.85),(2,.33),(13,.8)]:
    data=bpy.data.lights.new('Softbox','AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    o=bpy.data.objects.new('Light',data)
    sc.collection.objects.link(o)
    lights.append(o)
def view(key):
    tier=key[0]
    i=int(key[1:])
    ob.data.materials[0]=bpy.data.materials['pfem_'+tier]
    center=Vector((0,0,.83))
    h,w=1536,1024
    span=1.75
    if i<6: angle=(32,0,180,90,-90,-40)[i]
    elif i<10:
        angle,height,crown,axis=cameras[i]
        h=w=1254
        span=1254*.232/height
        center.z=1.66-(627-crown)*span/h
    else:
        angle,pt,span,w,h={10:(-40,(0,-.187,.91),.37,888,888),
                            11:(0,(0,-.205,.918),.35,840,840),
                            12:(180,(0,.07,1.343),.437,756,1060),
                            13:(0,(0,-.035,1.194),.53,960,760),
                            14:(0,(0,0,.83),1.75,160,240)}[i]
        center=Vector(pt)
    if i in (5,10,11,14):
        ob.parent.animation_data.action=bpy.data.actions['Standing']
        ob.parent.animation_data.action_slot=bpy.data.actions['Standing'].slots[0]
        sc.frame_set(0)
    elif ob.parent.animation_data.action:
        ob.parent.animation_data.action=None
        for b in ob.parent.pose.bones: b.matrix_basis.identity()
        sc.frame_set(0)
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    if 6<=i<10: center+=u*(627-axis)*span/h
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    cam.location=center+d*4
    cam.rotation_euler=(math.pi/2,0,t)
    cam.data.ortho_scale=span
    for o,(x,y,z) in zip(lights,[(-1.18,1.38,1.65),(1.6,1.5,.4),(.85,-1.45,1.32),(-.35,1.75,-1.05),(-.23,.9,.45),(.29,.75,-.53)]):
        o.location=center+d*y+u*x+Vector((0,0,z))
        o.hide_render=o==lights[-1] and span<1.6
        target=Vector((0,0,.09)) if o==lights[-1] else center
        o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(P/f'work/lit_{key}.png')
    bpy.ops.render.render(write_still=True)
for name in sys.argv[sys.argv.index('--')+1:]: view(name)
