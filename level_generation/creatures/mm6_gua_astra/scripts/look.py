"""Reproduce ActorModelAim.h and ModelInstance.cpp on the standing keys."""
from motion import *
m=np.load(work/'motion.npz')
def aim(X,R,yaw,pitch,apply=skin):
    share=blend(I,rot([0,0,np.deg2rad(yaw)])@rot([-np.deg2rad(pitch),0,0]),.5)
    X,R=X.copy(),R.copy()
    for label in ('Neck','Head'):
        j=keys.index(label)
        point=X[j].copy()
        children=set()
        for i,k in enumerate(keys):
            if i==j or parent[i] in children:
                children.add(i)
                R[i]=share@R[i]
                X[i]=point+share@(X[i]-point)
        assert not any('Arm' in keys[i] for i in children)
    return apply(X,R)
if __name__=='__main__':
    data=[]
    for yaw,pitch in [(-60,0),(60,0),(0,35),(0,-35),(-60,35),(-60,-35),(60,35),(60,-35)]:
        for i in range(len(m['StandingX'])):
            data.append(aim(m['StandingX'][i]*1000,m['StandingR'][i],yaw,pitch))
    np.save(work/'Look_skin.npy',data)
    np.save(work/'Look_prop.npy',np.tile(np.load(work/'Standing_prop.npy'),(8,1,1)))
