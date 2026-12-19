"""Generate frame and half-frame keys. The play rate stays 30 fps in Blender."""
from stance import *
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
heads=np.stack(list(map(H.get,keys)))
def skin(X,R):
    q=np.zeros_like(V,dtype=float)
    for j,w in zip(idx.T,weights.T):
        q+=(X[j]+mv(R[j],V-heads[j]))*w[:,None]
    return q

def bake(role):
    if role=='Dead':
        return np.tile(out['DeathX'][-1]*1000,(3,1,1)),np.tile(out['DeathR'][-1],(3,1,1,1))
    X,R=map(np.stack,zip(*(Pose(role,a,i/2).result() for i,a in enumerate(source[role]))))
    if role in ('Standing','Walking','Jog'):
        X[-1]=X[0]
        R[-1]=R[0]
    else:
        for i in range(len(X)):
            alpha=ease(i/4)*ease((len(X)-1-i)/4) if role!='Death' else ease(i/8)
            if alpha==1:continue
            base=out['StandingR'][0]
            X[i]=mix(out['StandingX'][0]*1000,X[i],alpha)
            R[i]=rot(alpha*log(R[i]@trans(base)))@base
    return X,R
if __name__=='__main__':
    out=dict(names=list(map(full,keys)),parent=parent,h=heads/1000,basis=axes,weights=W)
    for role in roles:
        X,R=bake(role)
        assert np.allclose(np.linalg.det(R),1,atol=.00001)
        v=np.stack([skin(x,r) for x,r in zip(X,R)])
        floor=v[:,:,2].min(1)
        X[:,:,2]-=floor[:,None]
        v[:,:,2]-=floor[:,None]
        out[role+'X']=X/1000
        out[role+'R']=R
        print(role,len(X),'floor correction',floor.min().round(1),floor.max().round(1),'height',v[:,:,2].max().round(1),flush=True)
        np.save(work/(role+'_skin.npy'),v.astype('f'))
    np.savez(work/'motion.npz',**out)
