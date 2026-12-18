from mesh import *
from cameras import bust,roll
from mathutils import Matrix
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
work=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
ob=bpy.context.active_object
sc=bpy.context.scene
sc.render.engine='CYCLES'
preview='full' not in args
sc.cycles.samples=3 if preview else 4
sc.cycles.max_bounces=2
sc.cycles.use_denoising=True
for m in ob.data.materials:
    tree=m.node_tree
    ao=tree.nodes.new('ShaderNodeAmbientOcclusion')
    ao.location=(-330,230)
    ao.samples=4
    ao.inputs['Distance'].default_value=.028
    ao.inputs['Color'].default_value=m.diffuse_color
    tree.links.new(ao.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
sc.render.film_transparent=True
sc.world=bpy.data.worlds.new("Fill")
sc.world.color=(.085,)*3
sc.view_settings.view_transform='AgX'
sc.view_settings.exposure=-.85
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_percentage=100
cam=bpy.data.objects.new('Review',bpy.data.cameras.new("Orthographic"))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.type='ORTHO'
lights=[]
for power,size in [(370,1.3),(61,2.1),(320,1.4),(27,1.6),(14,.42),(11,.125)]:
    data=bpy.data.lights.new('Softbox','AREA')
    data.energy=power*.36
    data.shape='DISK'
    data.size=size
    o=bpy.data.objects.new('Light',data)
    sc.collection.objects.link(o)
    lights.append(o)
def view(name,angle,centre,span,res=720,width=None,axes=None):
    sc.render.resolution_x=sc.render.resolution_y=res
    if width: sc.render.resolution_x=width
    t=radians(angle)
    d=Vector((sin(t),-cos(t),0))
    u=Vector((cos(t),sin(t),0))
    centre=Vector(centre)
    # Individual cameras match the framing and tilt of the supplied studies.
    tilt=radians({'00':-3.97,'01':-3.1,'02':-2.85,'03':.2,'04':6.8}.get(name[:2],0))
    d=d*cos(tilt)+Vector((0,0,sin(tilt)))
    cam.location=centre+d*4
    cam.rotation_euler=(pi/2-tilt,0,t)
    cam.data.type='ORTHO'
    cam.data.shift_x=cam.data.shift_y=0
    if name[:2] in ('00','01','02','03','04'):
        cam.rotation_euler.rotate_axis('Z',radians({'00':-1.38,'01':-.52,'02':-.21,'03':-1.95,'04':-2.75}[name[:2]]))
        if name[:2] in ('02','03','04'):
            dist={'02':4.7,'03':4.65,'04':6.2}[name[:2]]
            cam.data.type='PERSP'
            cam.location=centre+d*dist
            cam.data.lens=cam.data.sensor_width*dist/span
    if name.startswith('head_game_'):
        cam.data.type='PERSP'
        cam.location=centre+d*2
        cam.location.z=176/105.6564
        cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=cam.data.sensor_width*(centre-cam.location).length/span
    if name[:2].isdigit() and int(name[:2]) in roll:
        cam.rotation_euler.rotate_axis('Z',radians(roll[int(name[:2])]))
    up=d.cross(u)
    cam.data.clip_start=.1
    cam.data.clip_end=12
    if axes:
        d,up=axes
        u=up.cross(d).normalized()
        up=d.cross(u)
        cam.location=centre+d*4
        cam.rotation_euler=Matrix((u,up,d)).transposed().to_euler()
        cam.data.clip_start=3.83
        cam.data.clip_end=4.16
    cam.data.ortho_scale=span
    for o,(x,y,z) in zip(lights,[(-1.42,.89,1.63),(1.6,1.5,.4),(.85,-1.45,1.32),(-.35,1.75,-1.05),(.26,.59,-.76),(-.17,.85,.25)]):
        if axes and o==lights[0]:
            x,y,z=-1.23,.5,.75
        if axes and o==lights[-1]:
            x,y,z=-.84,.96,.8
        o.location=centre+d*y+u*x+up*z
        target=centre if o!=lights[-2] else Vector((0,0,.09))
        o.hide_render=(o==lights[-2] and span<1) or (o==lights[-1] and span>1)
        o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(work/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def figures():
    for p in sorted((P/'references_hd').glob('[0-9][0-9]_*.png')):
        i=int(p.name[:2])
        if i==5 or p.name[:2] not in args:continue
        if i<5:
            view(p.stem,[-22.34,-5.2,184.3,86.3,-73.2][i],(0,0,.825),1.81,900 if preview else 1200,600 if preview else 800)
        else:
            angle,s,c,h=bust[i]
            u=Vector((cos(radians(angle)),sin(radians(angle)),0))
            aim=Vector((0,-.018,1.6497-(627-h)/s/1000))+u*(627-c)/s/1000
            view(p.stem,angle,aim,1.254/s,628 if preview else 1254)
    if 'details' in args:
        view('cap',0,(0,0,1.622),.273,720,axes=(Vector((0,-.18,.984)).normalized(),Vector((0,1,0))))
        view('apron',72,(.09,-.18,.539),.39,720)
        view('bow',157,(0,.11,1.03),.255,720)
