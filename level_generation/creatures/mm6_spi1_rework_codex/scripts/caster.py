"""Fit the two walls of the abdomen and the thorax shadow to the thin painted surfaces that they track."""
from common import *
from surface import *
from glb import Glb as Editor
from scipy.spatial import cKDTree
from scipy import sparse
from scipy.sparse.linalg import lsqr
sys.path.insert(0,str(P.parent/'audit_mm678_20261111/lod_audit'))
from lod_static import closest
src,dst=map(Path,sys.argv[1:]);ed=Editor(src);model=Model(Glb(src));meshes=surfaces(model)
names=np.array([model.glb.json['nodes'][n]['name'] for n in model.joints]);bind=surfaces(Model(Glb(OLD)))
rng=np.random.default_rng(42)
for lev in (2,3):
    sh=meshes[lev+4];old=bind[lev+4]
    names3=names[sh.j[sh.tri[:,0],0]]
    faces=sh.tri[np.isin(names3,['Thorax','Abdomen','Fang_L','Fang_R'])]
    # Restore the pre-contraction positions of only these shells. Adjacent walls leave little clearance between them.
    _,idx=np.unique(old.xyz,axis=0,return_inverse=True);idx=idx.ravel()
    which=np.unique(idx[faces]);ids=np.isin(idx,which);local=np.searchsorted(which,idx[faces])
    base=np.array([old.xyz[idx==i][0] for i in which]);verts=base.copy()
    rays=rng.dirichlet([1.3,1.3,1.3],(len(local),15));bary=rays.reshape(-1,3)
    tr=np.repeat(local,15,axis=0)
    fine=[]
    for cm in meshes[:lev+1]:
        fn=names[cm.j[cm.tri[:,0],0]]
        fs=cm.tri[np.isin(fn,['Thorax','Abdomen','Fang_L','Fang_R'])]
        ts=cm.xyz[fs]
        normals=np.cross(ts[:,1]-ts[:,0],ts[:,2]-ts[:,0]);normals/=np.maximum(1e-14,np.linalg.norm(normals,axis=1,keepdims=True))
        fine.append((ts,cKDTree(ts.mean(1)),normals))
    # Fit the triangle interiors too. Each triangle retains its original three skin influences and topology.
    for turn in range(5):
        points=(verts[tr]*bary[:,:,None]).sum(1);mats=[];tar=[]
        for ti,(ts,tree,normals) in enumerate(fine):
            distances,closest_bary=[],[]
            for start in range(0,len(tr),1500):
                pt=points[start:start+1500];_,cand=tree.query(pt,k=13)
                d,w=closest(pt,ts[cand,0],ts[cand,1],ts[cand,2]);j=d.argmin(1)
                k=np.arange(len(pt));f=cand[k,j]
                nearest=(w[k,j,:,None]*ts[f]).sum(1);n=normals[f]
                distances.append(np.einsum('ij,ij->i',pt-nearest,n));closest_bary.append(n)
            signed=np.concatenate(distances);n=np.vstack(closest_bary)
            weight=np.where(signed>0,1.6,.6)
            A=(bary[:,:,None]*n[:,None]*weight[:,None,None]).reshape(-1,9)
            ix=(tr[:,:,None]*3+np.arange(3)[None,None]).reshape(-1,9)
            mats.append(sparse.coo_matrix((A.ravel(),(np.repeat(np.arange(len(tr)),9),ix.ravel())),shape=(len(tr),len(verts)*3)))
            tar.append(-weight*(signed+.0006))
        mats.append(sparse.eye(len(verts)*3)*1.8);tar.append((base-verts).ravel()*1.8)
        d=lsqr(sparse.vstack(mats),np.concatenate(tar),iter_lim=40)[0].reshape(-1,3)
        delta=verts+.7*d-base
        verts=base+delta*np.minimum(1,.018/np.maximum(np.linalg.norm(delta,axis=1,keepdims=True),1e-12))
    out=sh.xyz.copy();out[ids]=verts[np.searchsorted(which,idx[ids])]
    ed.set_accessor(ed.doc['meshes'][4+lev]['primitives'][0]['attributes']['POSITION'],out)
ed.save(dst)
