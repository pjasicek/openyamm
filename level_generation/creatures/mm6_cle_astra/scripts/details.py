"""Eight azimuths and clip strips. Cameras rotate with the wrist to expose the finger profiles."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from lit import *
motion=np.load(w/'motion.npz')
def aim(side,f,az,small):
    idx=motion['names'].tolist().index(side+'Hand')
    x=motion[action+'X'][f,idx]
    m=motion[action+'R'][f,idx]
    sc.frame_set(f//2,subframe=.5*(f%2))
    pb=arm.pose.bones['Staff']
    staff.matrix_world=pb.matrix@pb.bone.matrix_local.to_3x3().inverted().to_4x4()
    staff.hide_render=side=='Right'
    a=np.deg2rad(az)
    # The third axis points along the fingers. Local -X is the long axis of the shaft.
    h=np.array([.048,-.262,-.964])
    h/=np.linalg.norm(h)
    n=np.cross(h,[.26,.97,.04])
    n/=np.linalg.norm(n)
    left=side=='Left'
    B=m@np.diag([1 if left else -1,1,1])@np.stack([np.cross(n,h),n,h],1)
    c=Vector(x+B@([0,-.021,.052] if left else [0,-.026,.073]))
    d=Vector(B@[0,-np.sin(a),np.cos(a)])
    up=Vector(-B[:,0])
    right=up.cross(d)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=.20 if left else .232
    cam.matrix_world=Matrix((right,up,d)).transposed().to_4x4()
    if small:
        # Keep the shaft's actual tilt and the free wrist's roll in world space.
        world=Vector((0,0,1))
        if abs(d.dot(world))<.96:
            right=world.cross(d).normalized()
            cam.matrix_world=Matrix((right,d.cross(right),d)).transposed().to_4x4()
    cam.location=c+d*.65
    cam.data.clip_start=.01
    for box,(u,v,z) in zip(lights,[(-1,1.27,1.21),(1.2,1.54,.47),(.76,-1,1.15),
                                (-.58,.95,-.85),(.10,1.2,.75),(-1.35,-.4,-.03)]):
        box.location=c+right*u+d*v+up*z
        box.rotation_euler=(c-box.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=sc.render.resolution_y=170 if small else 346
    sc.cycles.samples=72 if small else 64
    key=f'{action}_{side}_{f}' if small else f'{side}_{az}'
    sc.render.filepath=str(folder/(key+'.png'))
    bpy.ops.render.render(write_still=True)

for side in ('Left','Right'):
    is_left=side=='Left'
    keep=np.isin(tags,['Hand','Nail'])&((np.load(w/'bound.npz')['tri'][:,0]<5250)==is_left)
    ob.data=isolate(keep)
    for action,samples in json.loads((P/'review/s4/gate.json').read_text())['clips'].items():
        arm.animation_data.action=bpy.data.actions[action]
        arm.animation_data.action_slot=arm.animation_data.action.slots[0]
        if action=='Standing':
            if 'only' not in keys:
                for az in range(0,360,45): aim(side,0,az,False)
        if 'strips' in keys:
            if action=='Standing':
                ob.data=isolate(np.isin(tags,['Hand','Nail','Cuff','Arm','Sleeve','Binding'])&((np.load(w/'bound.npz')['tri'][:,0]<5250)==is_left)&(np.load(w/'bound.npz')['tri'][:,0]>=4488))
            frames=np.rint(np.linspace(0,samples['poses']-1,5)).astype(int)
            if action=='Cast':frames[2]=33
            if action=='Attack':frames[2]=32
            for f,az in zip(frames,[90,43,75,305,270]):aim(side,f,az,True)
