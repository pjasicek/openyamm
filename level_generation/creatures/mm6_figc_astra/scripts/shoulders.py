"""Close inspection under the same studio lighting as the texture review."""
import numpy as np
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'
poses=[('Standing',0)]+[('Attack',f) for f in (20,40,47,51,55,61,72)]+[('Hit',11),('Death',19),('Death',30),('Dead',0)]
def render(sc,cam,ob,gear,lights,archive,keys):
    import bpy
    from mathutils import Vector,Matrix
    directory=w/'s8'
    raw=directory/'crops'
    raw.mkdir(exist_ok=True)
    for i,stem in enumerate(('figc','figc_head')):
        ob.data.materials[i]=bpy.data.materials[stem+'_b']
    for obj,stem in zip(gear,['Shield','Axe']):
        obj.data.materials[0]=bpy.data.materials[stem+'_b']
    data=w/'s7' if archive else directory
    m=np.load(data/'motion.npz')
    chest=list(m['names']).index('B_Spine2')
    sc.render.use_persistent_data=True
    sc.cycles.samples=2
    sc.render.resolution_y=sc.render.resolution_x=736
    cam.data.type='ORTHO'
    cam.data.ortho_scale=.374
    def pose(k,f):
        action=bpy.data.actions[k]
        anim=ob.parent.animation_data
        anim.action=action
        anim.action_slot=action.slots[0]
        time=f/2
        sc.frame_set(int(time),subframe=time%1)
        q=np.load(data/(k+'_skin.npy'),mmap_mode='r')[f].astype(float)/1000
        start=len(m['v'])
        for obj in gear:
            end=start+len(obj.data.vertices)
            v=np.load(w/('view_'+obj.name+'.npz'))['posed']
            target=q[start:end]
            a,b=v.mean(0),target.mean(0)
            u,_,vh=np.linalg.svd((target-b).T@(v-a))
            R=u@vh
            assert np.max(abs((v-a)@R.T+b-target))<.00001
            obj.matrix_world=Matrix.Translation(b-R@a)@Matrix(R).to_4x4()
            start=end
        assert start==len(q)
        return q,m[k+'R'][f,chest]
    def shoot(name,center,d,u,up,distance):
        file=raw/(name+'.png')
        if file.exists() and file.stat().st_mtime>max((w/'s7/work' if archive else w).joinpath('figc_astra.blend').stat().st_mtime,Path(__file__).stat().st_mtime):
            return
        c=Vector(center)
        cam.location=c+Vector(d)*distance
        cam.rotation_euler=Matrix((u,up,d)).transposed().to_euler()
        for light,(x,y,z) in zip(lights,[(-1,1.27,1.21),(1.2,1.54,.47),(.76,-1,1.15),
                                          (-.58,.95,-.85),(.10,1.2,.75),(-1.35,-.4,-.03)]):
            light.location=c+Vector(x*u+y*d+z*up)
            light.rotation_euler=(c-light.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(file)
        bpy.ops.render.render(write_still=True)
    sc.cycles.samples=3
    cam.data.type='PERSP'
    sc.render.resolution_y=740
    sc.render.resolution_x=960
    if keys==['compare']:
        # Player looks along +Y. Shift the sensor down to include the low finish.
        sc.render.resolution_y=1280
        sc.render.resolution_x=976
        cam.data.lens=8
        cam.data.shift_y=-.252
        d=np.array([0.,-1.,0.])
        u=np.array([1.,0.,0.])
        c=np.array([0.,0.,1.397])
        for f in (48,51,54,58,63,72):
            pose('Attack',f)
            if f==58:
                # Carry both rigid props with their sockets for the exact 0.970 s subframe.
                def socket(obj):return ob.parent.pose.bones[obj.name].matrix.copy()
                offsets=[socket(o).inverted()@o.matrix_world for o in gear]
                sc.frame_set(29,subframe=.1)
                for obj,offset in zip(gear,offsets):obj.matrix_world=socket(obj)@offset
            shoot((archive or 'new')+str(f),c,d,u,np.cross(d,u),1.50)
        return
    sc.cycles.samples=2
    sc.render.resolution_x=1100
    sc.render.resolution_y=544
    cam.data.lens=24*2.2/.50
    for i in map(int,keys):
        k,f=poses[i]
        q,R=pose(k,f)
        c=q[4975:5223].mean(0)
        a=np.deg2rad([-18,30,-15,14,0,-12,-30,43,23,-25,0,-12][i])
        d=np.array([np.sin(a),-np.cos(a),.04])
        d/=np.linalg.norm(d)
        u=np.array([np.cos(a),np.sin(a),0])
        if k in ('Dead','Death'):d,u=R@d,R@u
        shoot('plate'+str(i),c,d,u,np.cross(d,u),2.2)
