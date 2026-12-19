"""Refit the existing three plate rows to the two curved flexion lines of each shoe."""
import numpy as np

def height(v,t,points):
    a,b,c=v[t].transpose(1,0,2)
    d=np.stack([b-a,c-a],1)
    w=np.einsum('ijk,jkl->ijl',points[:,None,:2]-a[:,:2],np.linalg.pinv(d[:,:,:2]))
    ok=(w.min(2)>-1e-6)&(w.sum(2)<1.000001)
    return np.where(ok,a[:,2]+(w*d[:,:,2]).sum(2),-np.inf).max(1)

def fit(v,t,tags,normals):
    underside=np.array([16,18,20,22,24,26,27,28,29,31,33,35,37,39,41])
    moved=[]
    for sign in [1,-1]:
        side=v[t[:,0],0]*sign>0
        shoe=t[side&(tags=='Shoe')]
        first=shoe.min()+8
        start=t[side&(tags=='Inlay')].max()+1
        plate=v[start:start+42]
        keel=v[first+np.array([[19,10,11],[35,20,21],[51,36,37]])]
        keel[2]+=(keel[1]-keel[2])*.51
        u=np.linspace(-.93,.93,5)[None,:,None]
        rows=keel[:,1:2]+abs(u)*(np.where(u<0,keel[:,:1],keel[:,2:])-keel[:,1:2])
        rows[0,:,0]=(197+u.ravel()*28)*sign
        rows[0,:,1]=-95+4*u.ravel()**2
        inner=rows.reshape(-1,3)
        inner[:,2]=height(v,shoe,inner)+1.1
        inner[[3,4,8,9],2]+=.38

        plate[underside]=inner
        plate[:15]=inner+[0,-.8,3.8]
        rim=np.setdiff1d(np.arange(15,42),underside)
        edge=plate[rim]
        edge[:,:2]=inner[[0,1,2,3,4,5,9,10,11,12,13,14],:2]
        edge[:,:2]+=[sign,1]*np.array([[-2,1.4],[0,1.4],[0,1.4],[0,1.4],[2,1.4],[-2,0],[2,0],[-2,-3],[0,-3],[0,-3],[0,-3],[2,-3]])
        edge[:,2]=height(v,shoe,edge)+5.3
        plate[rim]=edge
        moved.extend(range(start,start+42))
        bottom=t[side&(tags=='Return')&(t.min(1)>=start)&(t.max(1)<start+42)]
        w=np.array([[i,j,20-i-j] for i in range(21) for j in range(21-i)])/20.
        q=(w@v[bottom]).reshape(-1,3)
        d=q[:,2]-height(v,shoe,q)
        assert 0<d.min()<=d.max()<2
        if __name__=='__main__':print(sign,d.min(),d.max())
    for tag in ('Steel','Gold','Return'):
        rows=np.isin(t[:,0],moved)&(tags==tag)
        a,b,c=v[t[rows]].transpose(1,0,2)
        n=np.zeros_like(v)
        for k in range(3):np.add.at(n,t[rows,k],np.cross(b-a,c-a))
        q=n[t[rows]]
        normals[rows]=q/np.linalg.norm(q,axis=2,keepdims=True)
    return moved
if __name__=='__main__':
    from skeleton import V,T,surface,bindNormals,skin,pairs,heads,axes,I
    fit(V,T,surface['tags'],bindNormals)
    print(pairs(skin(heads,np.broadcast_to(I,axes.shape)))[:10])
