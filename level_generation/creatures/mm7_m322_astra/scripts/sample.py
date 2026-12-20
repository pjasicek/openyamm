"""Evaluate the exported skin, including a separate, unmodified GLB on Sword."""
from motion import *
model=Model(Glb(target))
prop=Model(Glb(R/'assets_source/worlds/mm7/models/mm7_m322_staff.glb'))
pr,=model.primitives
assert list(model.clips)==list(roles) and len(model.joints)==len(keys)
indices=pr['triangles']
lookup=np.zeros(len(v),int)
lookup[T]=indices
assert np.max(abs(pr['positions'][lookup]@conv.T*1000-v))<.001
assert (np.count_nonzero(pr['weights'],axis=1)<=4).all()
def evaluated(k,t,turn=None):
    world=model.world(model.sample(k,t) if k else {})
    if turn:
        yaw,pitch=turn
        half=conv.T@blend(I,rz(yaw)@rx(-pitch),.5)@conv
        for key in ('B_Neck','B_Head'):
            i=J[key]
            world[i,:3,:3]=half@world[i,:3,:3]
            if key=='B_Neck':
                j=J['B_Head']
                world[j,:3,3]=world[i,:3,3]+half@(world[j,:3,3]-world[i,:3,3])
    (q,tri),=model.skinned_positions(world)
    q=q@conv.T*1000
    assert np.max(abs(q[indices]-q[lookup[T]]))<.001
    r=conv@world[:len(keys),:3,:3]@frames.transpose(0,2,1)
    x=world[:len(keys),:3,3]@conv.T*1000
    staff_xyz,_=mesh(prop,world[J['Sword']]@prop.world({}))
    return r,x,np.vstack((q[lookup],staff_xyz*1000))
turns=[(a,b) for u,l in [(45,25),(60,35)] for a in (-u,0,u) for b in (-l,0,l) if a or b]
if __name__=='__main__':
    quick='quick' in sys.argv
    combined=np.vstack((T,staff_tri+len(v)))
    np.savez(W/'tris.npz',tri=combined,tags=np.r_[tags,np.full(len(staff_tri),'Staff')])
    batch={}
    for role,(_,n) in roles.items():
        assert abs(model.clip_times(role)[-1]-n/30)<.001
        steps=np.unique(np.r_[np.arange(0,n*2,8 if quick else 1),n*2])
        r,x,q=map(np.array,zip(*(evaluated(role,i/60) for i in steps)))
        print(role,len(q),'floor',span(q[:,:len(v),2].min(1)),'staff',span(q[:,len(v):,2].min(1)),flush=True)
        batch[role+'R']=r
        batch[role+'X']=x
        np.save(W/(role+'_combined.npy'),q.astype('f'))
    np.savez(W/'sampled.npz',**batch)
    np.save(W/'Look_combined.npy',np.array([evaluated('Standing',0,t)[2] for t in turns],np.float32))
