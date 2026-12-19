from mesh import *
from cameras import bust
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
sc.cycles.samples=2 if preview else 4
sc.cycles.max_bounces=2
sc.cycles.use_denoising=True
for m in ob.data.materials:
    tree=m.node_tree
    ao=tree.nodes.new('ShaderNodeAmbientOcclusion')
    ao.location=(-330,230)
    ao.samples=6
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
    data.energy=power*.23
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
    # A slight downward look reveals the toe boxes in the three-quarter study.
    tilt=radians({'00':1.5,'01':5,'02':1,'03':8,'04':4.6}.get(name[:2],0))
    d=d*cos(tilt)+Vector((0,0,sin(tilt)))
    cam.location=centre+d*4
    cam.rotation_euler=(pi/2-tilt,0,t)
    cam.data.type='ORTHO'
    cam.data.shift_x=cam.data.shift_y=0
    if name[:2] in ('00','04'):
        cam.data.type='PERSP'
        dist=3.333 if name[:2]=='00' else 7.04
        cam.location=centre+d*dist
        cam.data.lens=cam.data.sensor_width*dist/span
    if name[:2] in ('00','01','03','04'):
        cam.rotation_euler.rotate_axis('Z',radians({'00':-2,'01':-.5,'03':-1.5,'04':-.75}[name[:2]]))
    up=d.cross(u)
    cam.data.clip_start=.1
    cam.data.clip_end=10
    if axes:
        d,up=axes
        u=up.cross(d).normalized()
        up=d.cross(u)
        cam.location=centre+d*4
        cam.rotation_euler=Matrix((u,up,d)).transposed().to_euler()
        cam.data.clip_start=3.85
        cam.data.clip_end=4.15
    cam.data.ortho_scale=span
    for o,(x,y,z) in zip(lights,[(-1.26,.78,1.76),(1.42,1.37,.68),(1.05,-1.19,1.18),(-.35,1.75,-1.05),(.26,.59,-.76),(-.17,.85,.25)]):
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
    master=ob.data
    if 'collar' in args:
        view('collar',-24,(0,0,1.528),.53,800 if preview else 1152)
    for p in sorted((P/'references_hd').glob('*.png')):
        i=int(p.name[:2])
        if args and p.name[:2] not in args:continue
        if i<5:
            view(p.stem,[27,0,180,89.6,-94][i],(0,0,.875),1.99,864 if preview else 1152,592 if preview else 784)
        else:
            angle,s,c,h,depth=bust[i]
            u=Vector((cos(radians(angle)),sin(radians(angle)),0))
            aim=Vector((0,-.018,1.75-(627-h)/s/1000))+u*(627-c)/s/1000
            # The supplied portraits have a horizontal studio bust cut, above the shoulders.
            ob.data=master.copy()
            bm=bmesh.new()
            bm.from_mesh(ob.data)
            normals=[n.vector.copy() for n in master.corner_normals]
            source=bm.loops.layers.int.new("source_corner")
            for f in bm.faces:
                for loop,index in zip(f.loops,master.polygons[f.index].loop_indices):loop[source]=index
            bmesh.ops.delete(bm,geom=[f for f in bm.faces if parts[f.index] not in
                            ('Face','Ear','Hair','Neck','Lip','Lash','Brow','Pupil','Limbus','Eye','Iris')],context='FACES')
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                    plane_co=(0,0,1.75-depth*.001),plane_no=(0,0,1),clear_inner=True)
            corner=[normals[loop[source]] for f in bm.faces for loop in f.loops]
            bm.to_mesh(ob.data)
            ob.data.normals_split_custom_set(corner)
            bm.free()
            if not preview:sc.cycles.samples=5
            view(p.stem,angle,aim,1.254/s,550 if preview else 896)
            ob.data=master
