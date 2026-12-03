"""Generate skinned viewpoints for progressive colour and shadow edge reduction."""
import ctypes
from numpy.ctypeslib import ndpointer
from scipy.spatial import cKDTree
from common import np,P

def simplifier(src,rig,lod):
    poses={}
    xyz=np.c_[src['POSITION'],np.ones(len(src['POSITION']))]
    ids=src['JOINTS_0'].astype(int);wt=src['WEIGHTS_0']
    for clip,t in [('Standing',0),('Walking',.32),('Attack',1.164),('Dead',0)]:
        palette=rig.world(rig.sample(clip,t))[rig.joints]@rig.inverse_binds
        poses[clip]=np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',wt/wt.sum(1,keepdims=True),palette[ids]),xyz)[:,:3]

    def collapse(points,faces,target,unused):
        size={1:192,2:160,3:112}[lod]
        _,near=cKDTree(src['POSITION']).query(points)
        views=[]
        for clip,angles in [('Standing',[(0,.15),(45,.28),(90,.15),(153,.1),(237,.12),(295,.24)]),
                            ('Walking',[(70,.18),(15,.12)]),('Attack',[(42,.18)]),('Dead',[(30,.28)])]:
            pos=poses[clip][near]
            for angle,rise in angles:
                a=np.deg2rad(angle)
                camera=np.array([np.sin(a),rise,np.cos(a)])
                camera/=np.linalg.norm(camera)
                right=np.array([np.cos(a),0,-np.sin(a)])
                uv=pos@np.stack([right,np.cross(camera,right)]).T
                views.append((uv-(uv.min(0)+uv.max(0))/2)*((size-8)/np.ptp(uv,axis=0).max())+size/2)
        lib=ctypes.CDLL(str(P/'work/review1-simplify.so')).reduce_ghost
        i32=ndpointer(np.int32,flags='C_CONTIGUOUS');dbl=ndpointer(np.float64,flags='C_CONTIGUOUS')
        n=ctypes.c_int
        lib.argtypes=[n,dbl,n,i32,n,n,n,dbl,i32];lib.restype=n
        f=np.ascontiguousarray(faces,dtype=np.int32);out=np.empty_like(f)
        count=lib(len(points),np.ascontiguousarray(points,dtype=float),len(f),f,int(round(target)),len(views),size,
                  np.ascontiguousarray(views,dtype=float),out)
        assert count<=round(target)
        kept=out[:count].astype(np.int64)
        # Shared decimation drops every component with one or two faces. A single open
        # triangular tatter still draws, unlike a closed back-to-back pair.
        from hands import components
        selected=components(points,kept)[kept[:,0]]
        loose=[]
        for group in np.unique(selected):
            patch=kept[selected==group]
            if len(patch)<=2 and len(np.unique(patch))!=2 and (len(patch)==1 or len(np.unique(patch))>3):
                loose.extend(near[patch])
        collapse.loose=np.array(loose,dtype=int).reshape(-1,3)
        return kept
    return collapse
