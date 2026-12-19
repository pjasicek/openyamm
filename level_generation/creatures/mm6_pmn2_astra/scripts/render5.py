"""Light the standing exports with a high outdoor key and sky. Use the actual decoded BC maps."""
import bpy,math
from mathutils import Vector

def surfaces(sc,lights,cam,w):
    for ob in lights:ob.hide_render=True
    sun=bpy.data.lights.new('Morning','SUN')
    sun.energy=2.35
    sun.angle=.34
    ob=bpy.data.objects.new('Morning',sun)
    sc.collection.objects.link(ob)
    ob.rotation_euler=Vector((.58,.65,-.84)).to_track_quat('-Z','Y').to_euler()
    # A broad camera-side fill approximates the game's outdoor ambient light.
    fill=bpy.data.lights.new('Sky fill','AREA')
    fill.energy=29
    fill.shape='DISK'
    fill.size=3.0
    source=bpy.data.objects.new('Sky fill',fill)
    sc.collection.objects.link(source)
    source.location=Vector((.85,-1.62,1.58))
    source.rotation_euler=(Vector((0,0,1.12))-source.location).to_track_quat('-Z','Y').to_euler()
    sc.world.color=(.67,.70,.74)
    sc.view_settings.view_transform='Standard'
    sc.view_settings.exposure=.04
    sc.cycles.samples=64
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=1
    sc.cycles.filter_width=1.1
    sc.cycles.use_adaptive_sampling=False
    root=w/'shots'
    root.mkdir(exist_ok=True)
    body,head=sc.objects['Mage'].data.materials
    if body.name.startswith('MageHead'):body,head=head,body
    def load(mat,key,filename):
        shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        node=shader.inputs[key].links[0].from_node
        if key=='Normal':node=node.inputs['Color'].links[0].from_node
        node.image=bpy.data.images.load(str(w/(filename+'.png')),check_existing=True)
        if key=='Normal':node.image.colorspace_settings.name='Non-Color'
    def shoot(key,angle,dist,center,x,y,f,height):
        direction=Vector((math.sin(math.radians(angle)),-math.cos(math.radians(angle)),0))
        cam.location=Vector(center)+dist*direction
        cam.location.z=height
        cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.resolution_x=x
        sc.render.resolution_y=y
        cam.data.lens=f*24/y
        sc.render.filepath=str(root/(key+'.png'))
        bpy.ops.render.render(write_still=True)
    focal=540/math.tan(math.radians(26))
    for run,tiers in [('before','AC'),('cooked','ABCD')]:
        load(head,'Base Color',run+'_head')
        load(body,'Normal',run+'_normal')
        for t in tiers:
            load(body,'Base Color',run+'_'+t)
            if t in 'AC':
                for d in [1,2]:
                    shoot(f'{run}{t}_{d}',0,d,(0,-.139,1.306),436,572,focal,1.425)
            if run=='before':continue
            for angle in [0,34]:
                shoot(f'{t}_{angle}',angle,3.32,(-.13,0,.92),426,580,938,1.761)
            for d in [4,6,8]:
                for a in [0,1]:
                    shoot(f'{t}_{d}_{a}',a,d,(-.135,0,.91),round(1496/d),round(2224/d),focal,1.761)
