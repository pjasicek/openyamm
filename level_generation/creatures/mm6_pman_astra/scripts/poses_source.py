from inputs import *
from scipy.spatial.transform import Rotation
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
roles=dict(Standing=90,Walking=35,Jog=23,Fidget=96,Hit=15,Death=44,Dead=1)
sides=['L','R']
digits=['Thumb','Index','Middle','Ring','Pinky']
def full(name):return 'B_'+name.replace(' ','_')
if __name__=='__main__':
    old=Model(Glb(paths[1]))
    town=Model(Glb(paths[0]))
    core=['Pelvis','Spine','Spine1','Spine2','Neck','Head']
    for side in sides:
        core += [side+' '+k for k in ('Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0')]
    oldnames=[n.get('name') for n in old.glb.json['nodes']]
    indices=[oldnames.index(full(k)) for k in core]
    mm9=[1,1,2,3,5,6,16,17,18,19,28,29,30,31,8,9,10,11,24,25,26,27]
    def pose(m,action,t):
        w=m.world(m.sample(action,t) if action else {})
        a=C@w[indices if m is old else mm9,:3,:]
        a[:,:,3]*=1000
        if m is town:a[0,:,3]=(a[10,:,3]+a[18,:,3])*.5
        return a
    data=dict(core=core,rest=pose(old,None,0))
    for role,frames in roles.items():
        if role=='Dead':continue
        model,clip=(town,'die1') if role=='Death' else (old,role)
        duration=model.clip_times(clip)[-1]
        q=np.array([pose(model,clip,t) for t in np.linspace(0,duration,frames*2+1)])
        data[role]=q
        print(role,np.round(duration,5))
        if 'dump' in sys.argv:
            for j in np.linspace(0,frames*2,9).astype(int):
                a=q[j]
                rs=Rotation.from_matrix(a[[0,3,5,12],:,:3]@data['rest'][[0,3,5,12],:,:3].transpose(0,2,1)).as_euler('xyz',degrees=True)
                print(j//2,*[list(map(round,p)) for p in (a[0,:,3],*rs,a[11,:,3],a[12,:,3],a[8,:,3]-a[7,:,3],a[9,:,3]-a[8,:,3])])
    np.savez(work/'source.npz',**data)
