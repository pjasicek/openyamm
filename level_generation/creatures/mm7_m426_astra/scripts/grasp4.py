"""Direct cuts of the left hand. Reject chords cutting through the 12 mm wand shaft."""
from preview import *
def distance(tris):
    a=tris[:,:,:2]
    b=np.roll(a,-1,axis=1)-a
    sides=a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0]
    inside=(sides.min(1)>0)|(sides.max(1)<0)
    fraction=np.clip(-(a*b).sum(-1)/np.maximum(1e-10,(b*b).sum(-1)),0,1)
    return np.where(inside,0,np.linalg.norm(a+b*fraction[...,None],axis=-1).min(1))
def reduce_hand(v,t,target):
    # Collapses choose one existing endpoint and never change the wrist ring.
    e=np.sort(np.vstack([t[:,[i,(i+1)%3]] for i in range(3)]),axis=1)
    edges,count=np.unique(e,axis=0,return_counts=True)
    fixed=set(edges[count==1].ravel())
    while len(t)>target:
        e=np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]))
        a,b=np.vstack((e,e[:,::-1])).T
        a,b=np.unique(np.c_[a,b],axis=0).T
        incident={k:[] for k in np.unique(t)}
        for j,tri in enumerate(t):
            for k in tri:incident[k].append(j)
        def normal(p):return np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        fn=normal(v[t])
        area=norm(fn)
        q=np.zeros((len(v),3,3))
        np.add.at(q,t,(fn[:,:,None]*fn[:,None,:]/np.maximum(1.e-6,area[:,None,None]))[:,None])
        d=v[a]-v[b]
        costs=(d*d).sum(1)*.5+np.einsum('ij,ijk,ik->i',d,q[a],d)
        used=set()
        keep=np.ones(len(t),bool)
        for k in np.argsort(costs):
            x,y=a[k],b[k]
            if x in fixed or x in used or y in used:continue
            local=np.array(incident[x])
            neighbors=set(t[local].ravel())
            if len(neighbors&set(t[incident[y]].ravel()))!=4:continue
            shared=(t[local]==y).any(1)
            ids=local[~shared]
            new=t[ids].copy()
            new[new==x]=y
            n=normal(v[new])
            if ((n*fn[ids]).sum(1)<.1*area[ids]*norm(n)+1.e-6).any():continue
            if distance(v[new]).min()<10.65:continue
            t[ids]=new
            keep[local[shared]]=False
            used.update(neighbors)
            if np.count_nonzero(keep)<=target:break
        assert not keep.all(),len(t)
        t=t[keep]
    return t
def cut_grasp(level,target):
    v=(bind-sec['base']-grip_offset)@staff_axes
    a=T[np.load(work/'parts.npy')=='fist']
    assert distance(v[a]).min()>10.65
    t=reduce_hand(v,a.copy(),target)
    print(level,len(t),distance(v[t]).min(),flush=True)
    return t
if __name__=='__main__':
    for l,target in enumerate((256,104,64),1):
        path=work/f'cuts{l}.npz'
        a=dict(np.load(path))
        a['fist']=cut_grasp(l,target)
        np.savez(path,**a)
