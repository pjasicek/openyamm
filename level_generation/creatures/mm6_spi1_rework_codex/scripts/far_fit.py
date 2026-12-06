"""Refit the existing far vertices to the adjacent finer outline, retaining triangle indices, weights and UV seams."""
from common import *
from surface import *
from glb import Glb as Editor
from switches import r,unit
from scipy import ndimage
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation
src,dst=map(Path,sys.argv[1:]);ed=Editor(src);model=Model(Glb(src));sur=surfaces(model)
poses=[palette(model,c,t) for c,t in [('Standing',0),('Walk2',.075),('Attack',.25),('Attack',.442),('Dead',0)]]
views=[[0,.12,1],[.78,.28,.75],[-1,.1,.05],[-.65,.32,.78],[.62,.45,-.8],[.05,.60,-1],[.9,.42,-.3]]
def raster(pos,tr,proj,centre):
    size=420;scale=330
    xy=(pos-centre)@proj.T
    pixels=np.ascontiguousarray(np.c_[size*.5+xy[:,:2]*scale,3+xy[:,2]])
    ids=np.full((size,size),-1,'i');weights=np.zeros((size,size,2),'f');depth=np.zeros((size,size),'f')
    r(size,len(tr),*[x.ctypes.data for x in (tr,pixels,ids,weights,depth)],True)
    mask=ids>=0
    return mask,mask^ndimage.binary_erosion(mask),ids,weights
def unitrows(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
def tri_normals(p,f):return np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
def attr(level,k):return ed.doc['meshes'][level]['primitives'][0]['attributes'][k]
for level in [2,3]:
    mesh=sur[level];fine=sur[level-1];tr=np.ascontiguousarray(mesh.tri,dtype='i')
    base,rev=np.unique(mesh.xyz,axis=0,return_inverse=True);rev=rev.ravel();idx=rev[tr];pos=base.copy()
    samples=[]
    for pal in poses:
        fv=fine.skin(pal);centre=(fv.min(0)+fv.max(0))/2
        skin=(pal[mesh.j]*mesh.w[:,:,None,None]).sum(1)
        for view in views+([views[1],views[1],views[2]] if pal is poses[2] else []):
            v=unit(np.array(view));right=unit(np.cross([0,1,0],v));up=np.cross(v,right)
            proj=np.array([right,-up,-v]);mask,border,*_=raster(fv,fine.tri,proj,centre)
            nearest=ndimage.distance_transform_edt(~border,return_distances=False,return_indices=True)
            samples.append((skin,proj,centre,nearest))
    edges=np.unique(np.sort(np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]),axis=1),axis=0)
    edges=np.vstack([edges,edges[:,::-1]])
    for step in range(13):
        lhs=np.zeros((len(base),3,3));rhs=np.zeros_like(base)
        for skin,proj,centre,near in samples:
            world=np.einsum('vij,vj->vi',skin[:,:3,:3],pos[rev])+skin[:,:3,3]
            mask,edge,ids,w=raster(world,tr,proj,centre);y,x=np.where(edge);f=ids[y,x]
            to=np.c_[near[1,y,x]-x,near[0,y,x]-y]/330
            mat=np.einsum('ai,vij->vaj',proj[:2],skin[:,:3,:3])
            bary=np.c_[w[y,x],1-w[y,x].sum(1)]
            for j in range(3):
                m=mat[tr[f,j]];J=bary[:,j,None,None]*m
                np.add.at(lhs,idx[f,j],J.transpose(0,2,1)@m)
                np.add.at(rhs,idx[f,j],np.einsum('nai,na->ni',J,to))
        delt=pos-base
        smooth=np.zeros_like(base);np.add.at(smooth,edges[:,0],delt[edges[:,1]]-delt[edges[:,0]])
        counts=np.bincount(edges[:,0],minlength=len(base)).clip(1)
        stepvec=np.linalg.solve(lhs+np.eye(3)[None]*4,(rhs-2*delt+2*smooth/counts[:,None])[:,:,None])[:,:,0]
        goal=pos+.75*stepvec-base
        pos=base+goal*np.minimum(1,.019/np.maximum(np.linalg.norm(goal,axis=1,keepdims=True),1e-9))
    # Back off locally if an especially short original edge would fold over.
    n0=tri_normals(base,idx)
    for k in range(16):
        n1=tri_normals(pos,idx);bad=((n0*n1).sum(1)<.25*(n0*n0).sum(1))&((n0*n0).sum(1)>1e-18)
        if not bad.any():break
        j=np.unique(idx[bad]);pos[j]=(base[j]+pos[j])/2
    n1=tri_normals(pos,idx)
    # Rotate the source's split vertex normals by the local change in face normals.
    nn=[]
    for n in (n0,n1):
        vert=np.zeros_like(base)
        for c in range(3):np.add.at(vert,idx[:,c],n)
        nn.append(unitrows(vert))
    cross=np.cross(*nn);ang=np.arctan2(np.linalg.norm(cross,axis=1),(nn[0]*nn[1]).sum(1))
    normal=ed.accessor(attr(level,'NORMAL'));rot=Rotation.from_rotvec(unitrows(cross)*ang[:,None])
    ed.set_accessor(attr(level,'NORMAL'),rot[rev].apply(normal))
    ed.set_accessor(attr(level,'POSITION'),pos[rev])
    mesh.xyz=pos[rev];mesh.h=np.c_[mesh.xyz,np.ones(len(mesh.xyz))]
    print('level',level,'max fit mm',1000*np.linalg.norm(pos-base,axis=1).max(),flush=True)
    # Preserve the existing caster's correspondence, then shrink each welded shell towards its own interior.
    shadow=sur[level+4];vertices,sv=np.unique(shadow.xyz,axis=0,return_inverse=True);sv=sv.ravel()
    tri=sv[shadow.tri]
    graph=coo_matrix((np.ones(tri.size),(tri.ravel(),np.roll(tri,1,axis=1).ravel())),shape=(len(vertices),len(vertices)))
    count,piece=connected_components(graph,directed=False)
    dp=pos-base
    vertices+=dp[cKDTree(base).query(vertices)[1]]
    for group in range(count):
        ids=np.flatnonzero(piece==group)
        if len(ids)<4:continue
        pts=vertices[ids];center=pts.mean(0);local=pts-center
        axis=np.linalg.svd(local,full_matrices=False)[2];d=local@axis.T
        span=np.ptp(d,axis=0)
        # Keep pointed ends attached to the floor while taking coarse faces inside their finer shells.
        widths=np.minimum(.29,(.010 if level==2 else .016)/np.maximum(span*.5,.001))
        vertices[ids]=center+(d*(1-widths))@axis
    ed.set_accessor(attr(level+4,'POSITION'),vertices[sv])
ed.save(dst)
