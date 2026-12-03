"""Transfer each shroud corner through a continuous chart of the original far atlas."""
from common import *
from far_geometry import read,write
from review1_cowl import surfaces
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from merge_head_material import compact

def bary(tri,points):
    a=tri[...,1,:]-tri[...,0,:];b=tri[...,2,:]-tri[...,0,:];d=points-tri[...,0,:]
    dot=lambda x,y:(x*y).sum(-1)
    aa,ab,bb,ad,bd=dot(a,a),dot(a,b),dot(b,b),dot(a,d),dot(b,d)
    det=np.maximum(aa*bb-ab*ab,1e-20)
    u=(bb*ad-ab*bd)/det;v=(aa*bd-ab*ad)/det
    w=np.maximum(np.stack([1-u-v,u,v],axis=-1),0)
    return w/w.sum(-1,keepdims=True)
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-14)
def charts(dst,df,src,sf):
    v=src['POSITION'];pts=v[sf].astype(float);uv=src['TEXCOORD_0'][sf]
    _,weld=np.unique(np.c_[v,src['TEXCOORD_0']],axis=0,return_inverse=True)
    t=weld[sf]
    graph=coo_matrix((np.ones(t.size),(t.ravel(),np.roll(t,1,axis=1).ravel())),shape=(weld.max()+1,)*2)
    _,labels=connected_components(graph,directed=False);islands=labels[t[:,0]]
    def normals(x):return unit(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]))
    q=dst['POSITION'][df].astype(float);cn=normals(q);sn=normals(pts)
    nearest=cKDTree(np.c_[pts.mean(1),.065*sn]).query(np.c_[q.mean(1),.065*cn],k=min(len(sf),24))[1].reshape(len(q),-1)
    w=bary(pts[nearest],q.mean(1)[:,None])
    distance=np.linalg.norm((w[...,None]*pts[nearest]).sum(2)-q.mean(1)[:,None],axis=-1)
    score=distance+.04*(1-(sn[nearest]*cn[:,None]).sum(2))
    match=nearest[np.arange(len(q)),score.argmin(1)];chart=islands[match]
    out=np.empty(q.shape[:2]+(2,))
    for key in np.unique(chart):
        faces=np.flatnonzero(islands==key);selected=chart==key
        points,inv=np.unique(q[selected].reshape(-1,3),axis=0,return_inverse=True)
        cand=faces[cKDTree(pts[faces].mean(1)).query(points,k=min(24,len(faces)))[1].reshape(len(points),-1)]
        coords=bary(pts[cand],points[:,None,:])
        near=(coords[...,None]*pts[cand]).sum(2)
        j=np.linalg.norm(near-points[:,None],axis=-1).argmin(1);ii=np.arange(len(j))
        mapped=(coords[ii,j,:,None]*uv[cand[ii,j]]).sum(1)
        out[selected]=mapped[inv].reshape(-1,3,2)
    return out

def apply(g,source):
    m=Model(g);names=np.array([g.json['nodes'][i]['name'] for i in m.joints])
    for mi in [2,3,6,7]:
        pr,a,f=read(g,g.json['meshes'][mi]);old,src,sf=read(source,source.json['meshes'][mi])
        def body(attrs,faces):
            ids=attrs['JOINTS_0'].astype(int);dom=names[ids[np.arange(len(ids)),attrs['WEIGHTS_0'].argmax(1)]]
            return ~np.array([any(k in n for k in ('Forearm','Hand','Finger')) for n in dom])[faces].all(1)
        surf,ref=surfaces(a,f),surfaces(src,sf)
        surf['body']=body(a,f)&~np.logical_or.reduce(list(surf.values()))
        ref['body']=body(src,sf)&~np.logical_or.reduce(list(ref.values()))
        uv=a['TEXCOORD_0'][f].copy()
        for part,select in surf.items():
            if part=='skull' and mi%4==3:continue
            uv[select]=charts(a,f[select],src,sf[ref[part]])
        arrays={k:uv.reshape(-1,2) if k=='TEXCOORD_0' else x[f.ravel()] for k,x in a.items()}
        _,keep,idx=np.unique(np.concatenate(list(arrays.values()),axis=1),axis=0,return_index=True,return_inverse=True)
        for k,x in arrays.items():pr['attributes'][k]=write(g,pr['attributes'][k],x[keep])
        pr['indices']=write(g,pr['indices'],idx.reshape(-1,1))
if __name__=='__main__':
    g=Glb(OUT);apply(g,Glb(P/'work/before_review1/mm7_m242.glb'))
    g.json,g.bin=compact(g.json,g.bin);g.json['buffers'][0]['byteLength']=len(g.bin)
    g.write(Path(sys.argv[1]))
