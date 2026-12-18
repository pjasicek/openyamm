from pathlib import Path
import sys
import json
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from portrait import *
from landmarks import cameras
args=sys.argv[sys.argv.index('--')+1:]
work=P/'work'/'quick' if args in (['gate'],['bust'],['hands']) else P/'work'
work.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
neck=portrait()
from dress import *
left,right,waist=torso(neck)
shoe(skirt(waist))
from arms import arms,digits,lengths,h,normal,across,base
arms(left,right)
ob=build()
from check import topology,check_digits
stats=topology(ob.data)
stats['material_triangles']=dict(Counter(parts[t.polygon_index] for t in ob.data.loop_triangles))
stats['digit_branch_sizes']=check_digits(ob.data,digits)
stats['landmarks_mm']={k:list(V[i]) for k,i in marks.items()}
stats['landmark_vertices']=marks
stats['finger_mm']=lengths
stats['finger_ratios']=[round(x/lengths[2],4) for x in lengths]
print('Fingers',lengths,stats['finger_ratios'])
(work/'mesh.json').write_text(json.dumps(stats,indent=2))
sc=bpy.context.scene
if not args or 'batch1' in args or 'model' in args:
    bpy.context.preferences.filepaths.save_version=0
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True
            space.region_3d.view_distance=2.5
            space.region_3d.view_location=(0,0,.83)
            space.region_3d.view_rotation=Vector((.4,-1,.04)).to_track_quat('Z','Y')
            space.region_3d.view_perspective='ORTHO'
    assert not ob.data.uv_layers and not bpy.data.armatures
    from arms import paths
    (work/'rings.json').write_text(json.dumps(paths))
    me=ob.data
    np.savez(work/'surface.npz',v=np.array(V)/1000,e=[e.key for e in me.edges],
             tri=[list(t.vertices) for t in me.loop_triangles],
             tag=[parts[t.polygon_index] for t in me.loop_triangles],
             tone=[me.materials[t.material_index].diffuse_color[0] for t in me.loop_triangles])
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/model.blend'))
sc.render.engine='CYCLES'
sc.cycles.samples=8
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
for power,size in [(305,1.48),(96,2.1),(320,1.4),(48,1.6),(14,.42),(11,.125)]:
    data=bpy.data.lights.new('Softbox','AREA')
    data.energy=power*.36
    data.shape='DISK'
    data.size=size
    o=bpy.data.objects.new('Light',data) 
    sc.collection.objects.link(o)
    lights.append(o)
def view(name,angle,centre,span,res=720,width=None):
    sc.render.resolution_x=sc.render.resolution_y=res
    if width: sc.render.resolution_x=width
    t=radians(angle)
    d=Vector((sin(t),-cos(t),0))
    u=Vector((cos(t),sin(t),0))
    centre=Vector(centre)
    cam.location=centre+d*4
    cam.rotation_euler=(pi/2,0,t)
    up=Vector((0,0,1))
    if name[:2] in ('10','11','12','13','14','15'):
        from mathutils import Matrix
        sign=1 if name.endswith('left') else -1
        d=(normal if 'hand' in name else -normal if 'palm' in name else -across).copy()
        down=h.copy()
        d.x*=sign
        down.x*=sign
        up=-down
        u=d.cross(down)
        cam.location=centre+d*4
        cam.rotation_euler=Matrix((u,-down,d)).transposed().to_euler()
        cam.data.clip_start=3.88
        cam.data.clip_end=4.12
    cam.data.ortho_scale=span
    for o,(x,y,z) in zip(lights,[(-1.18,1.38,1.65),(1.6,1.5,.4),(.85,-1.45,1.32),(-.35,1.75,-1.05),(.26,.59,-.76),(-.17,.85,.25)]):
        if name[:2] in ('10','11','12','13','14','15') and o==lights[0]:
            x,y,z=-1.85,.64,1.02
        o.location=centre+d*y+u*x+up*z
        target=centre if o!=lights[-2] else Vector((0,0,.09))
        o.hide_render=(o==lights[-2] and span<1) or (o==lights[-1] and span>1)
        o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(work/(name+'.png'))
    bpy.ops.render.render(write_still=True)
for name,angle in [('front',0),('turn',38),('profile',90)]:
    if name in args:
        view(name,angle,(0,0,1.54),.27,800)
for name,angle in [('body',0),('side',90),('rear',180),('quarter',35)]:
    if name in args:
        view(name,angle,(0,0,.83),1.75,1000)
if 'hand' in args:
    view('hand',56,(.428,-.012,.84),.24)

names=[p.stem for p in sorted((P/'references_hd').glob('[0-9][0-9]_*.png'))]
quick=args in (['gate'],['bust'],['hands'])
if quick:
    sc.cycles.samples=6
if not args or args[0].startswith('batch') or quick:
    if args==['gate']:
        sc.cycles.samples=1
        sc.cycles.use_denoising=False
    # Limit the size of one headless job on the shared machine.
    batch=args[0] if args and args[0].startswith('batch') else None
    def included(index):
        return not batch or batch==f'batch{1+index//2}'
    for i,a in enumerate((32,0,180,90,-90,-40)):
        if args==['gate'] and i in (0,5): continue
        if not included(i) or (quick and 'gate' not in args): continue
        view(names[i],a,(0,0,.83),1.75,1152 if quick else 1536,768 if quick else 1024)
    for i,(angle,height,crown,centre) in cameras.items():
        if not included(i) or (quick and 'bust' not in args): continue
        s=.232/height
        u=Vector((cos(radians(angle)),sin(radians(angle)),0))
        aim=Vector((0,0,1.66-(627-crown)*s))+u*(627-centre)*s
        view(names[i],angle,aim,1254*s,752 if quick else 1254)
    if not quick or 'hands' in args:
        for index,(kind,angle) in enumerate([('hand',53),('palm',-127),('side',-37)]):
            if not included(10+2*index): continue
            for j,(side,sign) in enumerate([('left',1),('right',-1)]):
                view(f'{10+index*2+j}_{kind}_{side}',sign*angle,(sign*.434,-.02,.843),.238,620 if quick else 900)
