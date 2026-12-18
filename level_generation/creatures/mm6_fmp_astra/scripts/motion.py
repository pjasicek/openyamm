"""Generate frame and half-frame keys. The play rate stays 30 fps in Blender."""
from pose import *
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
heads=np.stack(list(map(H.get,keys)))
def skin(X,R):
    q=np.zeros_like(V,dtype=float)
    for j,w in zip(idx.T,weights.T):
        q+=(X[j]+mv(R[j],V-heads[j]))*w[:,None]
    return q

from scipy.spatial import cKDTree
def relax(X,R,role):
    # Solve clearance against densely sampled skirt facets. Verify with the exact BVH on the baked result.
    hands=np.array(list(parts('Hand','Nail')))
    patch=T[np.isin(tags,['Skirt','Apron','Apron edge'])&(V[T,2].min(1)<980)&(V[T,2].max(1)>556)]
    uv=np.array([(a,b,9-a-b) for a in range(10) for b in range(10-a)])/9
    for x,r in zip(X,R):
        q=skin(x,r)
        tris=q[patch]
        grid=(uv@tris).reshape(-1,3)
        tree=cKDTree(grid)
        for s,side in enumerate(sides):
            ids=hands[V[hands,0]*(1-2*s)>0]
            p=q[ids].copy()
            delta=np.zeros(3)
            for _ in range(3):
                d,k=tree.query(p)
                j=np.argmin(d)
                nearest=grid[k[j]]
                n=unit(nearest*[1,1.3,0])
                if (p[j]-nearest)@n>2:n=unit(p[j]-nearest)
                distance=(p[j]-nearest)@n
                target=dict(Standing=24,Walking=25).get(role,34) if role!='Jog' else max(distance,27)
                step=(target-distance)*n
                step[2]*=.24
                delta+=step
                p+=step
                if abs(distance-target)<.7:break
            for b,key in enumerate(keys):
                if not key.startswith(side+' '):continue
                label=key[2:]
                if label in ['Hand','Twist'] or any(label.startswith(d) for d in digits):
                    x[b]+=delta
                elif label=='Forearm':x[b,1:]+=delta[1:]*.19
            # Set the sleeve axis from the deltoid and wrist. Spread the lateral
            # correction along the sleeve so the elbow flexes in the sagittal plane.
            a=arm0+s*size
            start=q[a+48:a+64].mean(0)
            rings=np.arange(a+80,a+188).reshape(-1,12)
            centers=q[rings].mean(1)
            joints=[keys.index(side+' '+label) for label in ('UpperArmMid','Forearm','Twist','Hand')]
            group=W[rings].mean(1)[:,joints]
            centers+=group[:,2:].sum(1)[:,None]*delta
            cuff=centers[-1]
            t=(start[2]-centers[:,2])/(start[2]-cuff[2])
            goal=start[0]+t*(cuff[0]-start[0])
            goal[:3]-=(1-2*s)*np.array([5,2,1])
            if role=='Walking':
                # Maintain forward flexion as the hand swings past the wider skirt.
                u=centers[3]-start
                f=cuff-centers[3]
                bend=np.arctan2(u[1],-u[2])-np.arctan2(f[1],-f[2])
                shift=max(0,np.radians(12)-bend)/(1/(-u[2])+1/(-f[2]))
                x[joints[:3],1]+=shift*np.array([.65,1.45,.42])
            x[joints[:3],0]+=np.linalg.lstsq(group[:,:3],goal-centers[:,0],rcond=None)[0]
    return X,R

def bake(role):
    if role=='Dead':
        return np.tile(out['DeathX'][-1]*1000,(3,1,1)),np.tile(out['DeathR'][-1],(3,1,1,1))
    X,R=map(np.stack,zip(*(Pose(role,a,i/2).result() for i,a in enumerate(source[role]))))
    if role in ('Standing','Walking','Jog'):
        relax(X,R,role)
        X[-1]=X[0]
        R[-1]=R[0]
    else:
        if role=='Fidget':relax(X,R,role)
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
        assert np.all(np.linalg.det(R)>0)
        v=np.stack([skin(x,r) for x,r in zip(X,R)])
        floor=v[:,:,2].min(1)
        X[:,:,2]-=floor[:,None]
        v[:,:,2]-=floor[:,None]
        out[role+'X']=X/1000
        out[role+'R']=R
        print(role,len(X),'floor correction',floor.min().round(1),floor.max().round(1),'height',v[:,:,2].max().round(1),flush=True)
        np.save(work/(role+'_skin.npy'),v.astype('f'))
    np.savez(work/'motion.npz',**out)
