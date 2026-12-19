from mesh import *
from mathutils import Matrix
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
work=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
ob=bpy.context.active_object
sc=bpy.context.scene
sc.render.engine='CYCLES'
preview=not set(args)&{'full','review'}
sc.cycles.samples=3 if preview else 4
sc.cycles.max_bounces=2
sc.cycles.use_denoising=True
for m in ob.data.materials:
    tree=m.node_tree
    ao=tree.nodes.new('ShaderNodeAmbientOcclusion')
    ao.location=(-330,230)
    ao.samples=3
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
    cam.location=centre+d*4
    cam.rotation_euler=(pi/2,0,t)
    up=d.cross(u)
    cam.data.clip_start=.1
    cam.data.clip_end=10
    if axes:
        d,up=axes
        u=up.cross(d).normalized()
        up=d.cross(u)
        cam.location=centre+d*4
        cam.rotation_euler=Matrix((u,up,d)).transposed().to_euler()
        if name.startswith(('open_', 'fist_')):
            cam.data.clip_start=3.85
            cam.data.clip_end=4.15
    cam.data.ortho_scale=span
    for o,(x,y,z) in zip(lights,[(-1.42,.89,1.63),(1.6,1.5,.4),(.85,-1.45,1.32),(-.35,1.75,-1.05),(.26,.59,-.76),(-.17,.85,.25)]):
        if span<.3 and o==lights[0]:
            x,y,z=-1.23,.5,.75
        if span<.3 and o==lights[-1]:
            x,y,z=-.84,.96,.8
        o.location=centre+d*y+u*x+up*z
        target=centre if o!=lights[-2] else Vector((0,0,.09))
        o.hide_render=(o==lights[-2] and span<1) or (o==lights[-1] and span>1)
        o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    dest=work/'revised' if 'revised' in args else work
    dest.mkdir(exist_ok=True)
    sc.render.filepath=str(dest/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def figures(head_end,plate_start,plate_end):
    from cameras import camera
    if 'details' in args or 'full' in args:
        for name,angle,centre,span in (
            ('shoulder',63,(.21,0,1.37),.50),('sword',65,(.19,.04,.759),1.01),
            ('knee',32,(.18,0,.50),.45),('straps',142,(.17,.03,.53),.53),
            ('sabaton',48,(.231,-.053,.114),.351)):
            if 'revised' not in args or name in ('shoulder','knee','sabaton'):view(name,angle,centre,span,900)
    full=ob.data
    selected={int(a) for a in args if a.isdigit()}
    for path in sorted((P/'references_hd').glob('*.png')):
        i=int(path.name[:2])
        if 'full' not in args and ('portraits' if i>=6 else 'figures') not in args:continue
        if selected and i not in selected:continue
        if i>=6 and ob.data==full:
            ob.data=full.copy()
            bm=bmesh.new()
            bm.from_mesh(ob.data)
            discard=[f for f in bm.faces if f.index>=head_end and parts[f.index]!='Collar'
                     and not plate_start<=f.index<plate_end]
            bmesh.ops.delete(bm,geom=discard,context='FACES')
            bm.to_mesh(ob.data)
            bm.free()
        c,m,p,s=camera(i)
        w,h=(1254,1254) if i>=6 else (1024,1536)
        centre=(c+([w/2,h/2]-p)@m/s)/1000
        right,up=Vector(m[0]),-Vector(m[1])
        view(path.stem,0,centre,h/s/1000,h,w,axes=(right.cross(up),up))
    ob.data=full

    if 'grey' in args or 'full' in args:
        ob.data=full.copy()
        for f in ob.data.polygons:f.material_index=full.materials.find('Steel')
        for side,angle in zip(('front','side','back'),(0,90,180)):
            view('clay_grey_'+side,angle,(0,0,.92),1.92,1536,1024)
        ob.data=full
