"""Reduce the shroud at each switch distance while retaining every articulated claw triangle."""
from common import *
from far_geometry import read, write, extremal
from scipy.spatial import ConvexHull,cKDTree
sys.path.insert(0,str(C/'lod_repair_claude/scripts'))
from build_lods import decimate_primitive, subset_primitive
from merge_head_material import compact
import build_lods
from review1_projection import simplifier

def wrist(a,f):
    verts=np.unique(f)
    picked=verts[extremal(a['POSITION'][verts],8)]
    v=a['POSITION'][picked];h=ConvexHull(v);t=h.simplices.copy()
    flip=(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])*h.equations[:,:3]).sum(1)<0
    t[flip]=t[flip][:,[0,2,1]]
    # Each source carpal retains its paint on the outward side of the merged palm.
    faces=picked[t]
    for i,face in enumerate(faces):
        for j,k in enumerate(face):
            same=verts[np.linalg.norm(a['POSITION'][verts]-a['POSITION'][k],axis=1)<1e-6]
            faces[i,j]=same[np.argmax(a['NORMAL'][same]@h.equations[i,:3])]
    return faces
import hashlib

BASE=P/'work/before_review1/mm7_m242.glb'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build():
    assert digest(BASE)=='a58d8dc2b7387a362fd3c0c325cf6fa1f1f752759dc7a4e1049a4f3ec588b870'
    g=Glb(BASE)
    rig=Model(g)
    names=np.array([g.json['nodes'][i]['name'] for i in rig.joints])
    audit={}
    for mi in [1,2,3,5,6,7]:
        mesh=g.json['meshes'][mi]
        lod=mi%4
        pr,a,f=read(g,mesh)
        joints=a['JOINTS_0'].astype(int)
        dom=names[joints[np.arange(len(joints)),a['WEIGHTS_0'].argmax(1)]]
        limb=np.array([any(k in n for k in ('Forearm','Hand','Finger')) for n in dom])[f].all(1)
        protected=[f[limb]]
        if lod>=2:
            palm=np.isin(dom,['B_L_Hand','B_R_Hand'])[f].all(1)&limb
            protected=[f[limb&~palm]]+[wrist(a,f[palm&(dom[f[:,0]]==f'B_{s}_Hand')]) for s in 'LR']
        protected=np.concatenate(protected)
        source,src,fs=read(g,g.json['meshes'][mi-1])
        js=src['JOINTS_0'].astype(int)
        drives=names[js[np.arange(len(js)),src['WEIGHTS_0'].argmax(1)]]
        arm=np.array([any(k in n for k in ('Forearm','Hand','Finger')) for n in drives])[fs].all(1)
        body=dict(source)
        body['indices']=write(g,source['indices'],fs[~arm].reshape(-1,1))
        cap={1:3292,2:1674,3:669}[lod]
        build_lods.collapse=simplifier(src,rig,lod)
        corners,added=decimate_primitive(g.json,g.bin,body,(cap-len(protected))/(~arm).sum())
        loose=build_lods.collapse.loose
        # Restore only patches the shared vertex-connectivity pass actually removed.
        sample=src['POSITION'][loose].round(5)
        coarse=src['POSITION'][np.where(corners>=0,corners,np.array([a[0] for a in added]+[0])[
            np.maximum(0,-1-corners)])].round(5)
        present={tuple(sorted(map(tuple,t))) for t in coarse}
        loose=np.array([face for face,t in zip(loose,sample) if tuple(sorted(map(tuple,t))) not in present],dtype=int).reshape(-1,3)
        reduced=subset_primitive(g.json,g.bin,source,np.concatenate([corners,loose]),added)
        _,attrs,small=read(g,dict(primitives=[reduced]))
        from review1_paint import reproject
        uv=reproject(attrs,small,a,f[~limb]) if lod>1 else attrs['TEXCOORD_0'][small.ravel()]
        arrays={}
        protected_uv=a['TEXCOORD_0'][protected].copy()
        if lod>=2:
            for side in 'LR':
                hand=f'B_{side}_Hand'
                rows=(dom[protected]==hand).all(1)
                source_palm=(dom[f]==hand).all(1)
                # Take all three texels from one original carpal island for each merged hull face.
                nearest=cKDTree(a['POSITION'][f[source_palm]].mean(1)).query(a['POSITION'][protected[rows]].mean(1))[1]
                protected_uv[rows]=a['TEXCOORD_0'][f[source_palm][nearest]]
        for k,raw in a.items():
            first=uv if k=='TEXCOORD_0' else attrs[k][small.ravel()]
            arrays[k]=np.concatenate([first,protected_uv.reshape(-1,2) if k=='TEXCOORD_0' else raw[protected.ravel()]])
        _,keep,idx=np.unique(np.concatenate([v.reshape(len(v),-1) for v in arrays.values()],axis=1),axis=0,return_index=True,return_inverse=True)
        for k,raw in arrays.items():pr['attributes'][k]=write(g,pr['attributes'][k],raw[keep])
        count=len(small)+len(protected)
        pr['indices']=write(g,pr['indices'],idx.reshape(-1,1))
        assert count<=cap
        audit[mesh['name']]=dict(before=len(f),body=len(small),protected_arm=len(protected),cap=cap)
    g.json,g.bin=compact(g.json,g.bin)
    g.json['buffers'][0]['byteLength']=len(g.bin)
    g.write(OUT)
    save('review1-lods.json',dict(rollback=digest(BASE),output=digest(OUT),meshes=audit))
if __name__=='__main__':build()
