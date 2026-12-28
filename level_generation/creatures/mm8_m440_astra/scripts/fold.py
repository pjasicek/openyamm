"""Slide the weighted front flap over the buckle and let its folds settle against the paunch."""
from view import Model,P,np
pivot=np.array([0.,.882,.218])
lift=np.array([0.,0.,.05])
travel=.155

def settle(t,p,r,base,front,fold):
    from scipy.spatial.transform import Rotation
    def ease(start,end):
        s=np.clip((t-start)/(end-start),0,1)
        return s*s*(3-2*s)
    swing=ease(.57,1.18)
    local=r[:,0].transpose(0,2,1)@r[:,front]
    angles=Rotation.from_matrix(local).as_euler('xyz',degrees=True)
    angles+=(np.array([-143.,0.,0.])-angles)*swing[:,None]
    r[:,front]=r[:,0]@Rotation.from_euler('xyz',angles,degrees=True).as_matrix()
    # Pivot at the sewn edge as the knees throw the cloth back.
    lever=pivot-base[front]
    p[:,front]+=ease(.57,.91)[:,None]*((r[:,0]-r[:,front])@lever)+swing[:,None]*(r[:,0]@lift)
    p[:,fold]=p[:,front]
    p[:,fold,1]-=travel*ease(.82,1.21)
    r[:,fold]=r[:,front]

def surface(m):
    f=m.f[m.f.max(1)<m.count]
    f=f[np.isin(m.parts[f],['Belt','Buckle','Harness','Barrel','Rivets']).any(1)]
    return m.pose('Dead',0)[0][f]

def rest_mesh(level,folder):
    m=Model(folder,level,textures=False)
    label='M440'+('_LOD'+str(level) if level else '')
    d=np.load(P/f'work/{label}.npz')
    order=np.load((folder if folder.name=='b' else P/'work')/(label+'_order.npy'))
    m.parts=d['parts'][order]
    v=m.pose('Dead',0)[0][:m.count]*1000
    mask=d['parts']=='Apron'
    rev=np.full(len(mask),-1)
    rev[order]=np.arange(len(order))
    rev=rev[mask]
    assert (rev>=0).all()
    ids=np.full(len(mask),-1)
    ids[mask]=np.arange(mask.sum())
    faces=ids[d['f'][mask[d['f']].all(1)]]
    s=surface(m)*1000
    pull=(m.w[rev]*(m.j[rev]==list(m.names).index('FrontFold'))).sum(1)
    return v[rev],faces,s,pull

def contact_points(fabric,support,seam=-754):
    # Project onto the floor. Clearance is affine on each triangle intersection.
    # Its minimum occurs at a clipped edge endpoint of one of the two faces.
    lo,hi=support.min(1),support.max(1)
    pairs=(fabric.max(1)[:,None,[0,2]]>=lo[:,[0,2]]).all(2)&(fabric.min(1)[:,None,[0,2]]<=hi[:,[0,2]]).all(2)
    a,b=np.where(pairs&(fabric[:,:,2].min(1)[:,None]<=seam)&(hi[:,1]>400))
    def endpoints(p,q,swapped):
        # Clip each directed edge of p against q and the edge of the buckle.
        axes=q[:,1:,[0,2]]-q[:,:1,[0,2]]
        coords=(p[:,:,[0,2]]-q[:,:1,[0,2]])@np.linalg.pinv(axes)
        bary=np.concatenate([1-coords.sum(2,keepdims=True),coords],2)
        coeff=np.concatenate([bary,(seam-p[:,:,2:3])],2)
        delta=np.roll(coeff,-1,1)-coeff
        cross=-coeff/np.where(delta!=0,delta,1)
        low=np.maximum(0,np.where(delta>0,cross,-np.inf).max(2))
        high=np.minimum(1,np.where(delta<0,cross,np.inf).min(2))
        valid=(low<=high)&~((delta==0)&(coeff<0)).any(2)&(abs(np.linalg.det(axes))>1.e-9)[:,None]
        i,k=np.where(valid)
        for t in (low[valid,None],high[valid,None]):
            weight=(1-t)*np.eye(3)[k]+t*np.eye(3)[(k+1)%3]
            other=np.einsum('ij,ijk->ik',weight,bary[i])
            u,v=(other,weight) if swapped else (weight,other)
            gap=(u*fabric[a[i],:,1]-v*support[b[i],:,1]).sum(1)
            yield a[i],u,gap
    return tuple(map(np.concatenate,zip(*endpoints(fabric[a],support[b],False),*endpoints(support[b],fabric[a],True))))

def weights(d,front,fold,level):
    from scipy.optimize import linprog
    from scipy.sparse import csr_matrix
    j,w=d['j'],d['w']
    i,col=np.where((j==front)&(w>0))
    if not len(i):return
    assert (d['parts'][i]=='Apron').all() and not w[i,-1].any()
    # The original FrontFold channel pulls straight down in the held pose.
    # Reduce that pull only where a triangle would intersect the fitted kit.
    v,f,s,pull=rest_mesh(level,P/'work/b')
    row,u,gap=contact_points(v[f],s)
    active=gap<.85
    # Pair front and lining vertices through their common rest X and Y.
    points=d['v'][d['parts']=='Apron']
    _,pair=np.unique(points[:,:2],axis=0,return_inverse=True)
    pair=pair.ravel()
    assert (np.bincount(pair)==2).all()
    limit=np.full(len(points)//2,travel*1000)
    np.minimum.at(limit,pair,pull*travel*1000)
    matrix=csr_matrix((u[active].ravel(),(np.repeat(np.arange(active.sum()),3),pair[f[row[active]]].ravel())),
                      shape=(active.sum(),len(limit)))
    fit=linprog(np.ones(len(limit)),-matrix,gap[active]-.85,bounds=np.c_[np.zeros_like(limit),limit])
    assert fit.success and np.min(gap[active]+matrix@fit.x)>.849
    result=pull-fit.x[pair]/(travel*1000)
    used=np.flatnonzero(d['parts']=='Apron')
    amount=np.clip(result[np.searchsorted(used,i)],0,w[i,col])
    j[i,-1]=fold
    w[i,-1]=amount
    w[i,col]-=amount
