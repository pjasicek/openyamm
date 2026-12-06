"""Refine only the LOD2 membrane outline against the accepted finer surface in several flight poses."""
from common import *
from surface import *
from switches import unit,render,rgba,score
from glb import Glb as Raw
from scipy import ndimage
from scipy.sparse import coo_matrix,eye,vstack
from scipy.sparse.linalg import lsqr
import itertools
from scipy.spatial import cKDTree
g=Raw(OUT);cg=Model(Glb(P/'work/stage/roots/after/worlds/mm6/models/mm6_bat.glb'))
mesh=surfaces(cg);a=mesh[2]
v,ii,iv=np.unique(a.xyz,axis=0,return_index=True,return_inverse=True)
edges=np.unique(np.sort(iv[a.tri[:,[0,1,1,2,2,0]].reshape(-1,2)],axis=1),axis=0)
# The chest, face, feet, inner web and all triangles/UVs keep their approved form.
enabled=np.flatnonzero(abs(v[:,0])>.15)
free=np.full(len(v),-1);free[enabled]=np.arange(len(enabled))
taps=np.linspace(0,1,7)
edge=np.repeat(edges,len(taps),axis=0);w=np.tile(taps,len(edges))
cases=[]
for t in [0,.12,.24,.375,.49,.62]:
    pal=palette(cg,'Fly',t)
    mat=np.einsum('nk,nkij->nij',a.w[ii],pal[a.j[ii]])[:,:3]
    src1=mesh[1].skin(pal);src0=mesh[0].skin(pal)
    box=[]
    for j,matrix in enumerate(pal):
        base=mesh[0].xyz[((mesh[0].j==j)&(mesh[0].w>0)).any(1)]
        corners=np.array(list(itertools.product(*zip(base.min(0),base.max(0)))))
        box.extend(corners@matrix[:3,:3].T+matrix[:3,3])
    lo,hi=np.min(box,axis=0),np.max(box,axis=0);mid=(lo+hi)*.5;diam=np.linalg.norm(hi-lo)
    for view in [[.78,.16,.75],[-.78,.16,.75],[-.25,-.85,.45],[.15,.84,.38],[.1,.1,1],[-.8,-.25,-.65]]:
        view=unit(np.array(view));right=unit(np.cross([0,1,0],view));up=np.cross(view,right)
        px=210;dist=diam*(.5+700/px)
        mask,_,s=render(mesh[1],src1,view,mid,diam,px,dist)
        silhouette=np.where(mask,-ndimage.distance_transform_edt(mask)+.5,ndimage.distance_transform_edt(~mask)-.5)
        grad=np.gradient(silhouette);cases.append((mat,view,right,up,mid,diam,dist,s,silhouette,grad))
delta=np.zeros_like(v)
def difference(mat,view,right,up,mid,diam,dist,s,img,grad):
    verts=np.einsum('nij,nj->ni',mat[:,:,:3],v+delta)+mat[:,:,3]
    mask,_,_=render(a,verts[iv],view,mid,diam,210,dist)
    rim=mask ^ ndimage.binary_erosion(mask)
    rim=ndimage.binary_dilation(rim,iterations=2)
    d=verts[edge[:,0]]*(1-w[:,None])+verts[edge[:,1]]*w[:,None]-mid
    z=dist-d@view
    xy=np.stack((d@right,-d@up),axis=1)*(2100/z[:,None])+s*1.5
    x,y=np.round(xy.T-.5).astype(int);x=x.clip(0,len(rim)-1);y=y.clip(0,len(rim)-1)
    use=rim[y,x] & (np.abs(img[y,x])<18)
    coeffx=2100/z[:,None]*(right+(d@right/z)[:,None]*view)
    coeffy=-2100/z[:,None]*(up+(d@up/z)[:,None]*view)
    cov=(grad[1][y,x,None]*coeffx+grad[0][y,x,None]*coeffy)[use]
    return edge[use],w[use],cov,-img[y[use],x[use]]
for k in range(3):
    vals=[];rhs=[];cols=[];rows=[];n=0
    for case in cases:
        ed,wt,cov,b=difference(*case)
        mat=case[0]
        for j,fraction in [(0,1-wt),(1,wt)]:
            ix=ed[:,j];keep=free[ix]>=0
            c=np.einsum('ni,nij->nj',cov[keep],mat[ix[keep],:,:3])*fraction[keep,None]
            vals.extend(c.ravel());rows.extend(np.repeat(n+np.flatnonzero(keep),3));cols.extend((free[ix[keep],None]*3+np.arange(3)).ravel())
        rhs.extend(b);n+=len(b)
    A=coo_matrix((vals,(rows,cols)),shape=(n,len(enabled)*3)).tocsr()
    # Rest-position regularizer discourages shifting well-matched parts on one view's evidence.
    d=lsqr(vstack([A,eye(len(enabled)*3)*850]),np.r_[rhs,-850*delta[enabled].ravel()],iter_lim=70)[0].reshape(-1,3)
    delta[enabled]+=.72*d;mag=np.linalg.norm(delta,axis=1);delta*=np.minimum(1,.009/np.maximum(mag,1e-12))[:,None]
print('Membrane correction mm',np.percentile(np.linalg.norm(delta[enabled],axis=1)*1000,[50,95,100]),flush=True)
# Keep all seam copies and the corresponding opaque shadow vertices in register.
for level in [2,6]:
    pr=g.doc['meshes'][level]['primitives'][0];idx=pr['attributes']['POSITION'];old=g.accessor(idx)
    dst,owner=cKDTree(v).query(old);assert np.max(dst)<.016
    g.set_accessor(idx,old+delta[owner])
g.save(P/'work/far-fit.glb')
np.savez(P/'work/far-fit.npz',position=v,delta=delta)
