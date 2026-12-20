"""Use the house LOD builder with a locked neck seam and hand protection."""
from pathlib import Path
import numpy as np,sys
import pymeshlab
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
w=P/'work/s4'
def simplify(points,faces,target,curvature_weight=0):
    body=points[:,1].min()<.1
    used,local=np.unique(faces,return_inverse=True)
    faces=local.reshape(-1,3)
    points=points[used]
    x,y,z=points.T
    if body:
        part=tags[~head]
        def region(names):
            return np.isin(np.arange(len(points)),faces[np.isin(part,names.split())])
        near=target>2100
        # Favour the swept guard and chape, hands, shoulder stripes and white facings.
        # The small brass domes can flatten as the bake carries their colour.
        q=np.select([region('Steel Leather Hanger'),region('Facing'),region('Hand Nail Cuff'),
                     region('Roll Stripe'),region('Lace'),region('Belt Brass'),y<.14],
                    [10.,8.,5.,4.,.7,1.,2.] if near else [11.,10.,3.,5.,.35,.8,2.],1.)
        if target<1000:
            hem=region('Skirt Binding')&(y>.84)&(y<.93)&(z>.06)
            q[hem]=30
            q[region('Hand Nail')]=8
    else:
        eyes=(z>.09)&(y>1.578)&(y<1.606)&(abs(x)<.049)
        lips=(abs(x)<.027)&(z>.117)&(abs(y-1.527)<.009)
        q=np.select([eyes,lips,y>1.688,z>.071],[110.,65.,90.,22.],1.)
    # glTF splits positions at chart and normal seams. Carry the original index explicitly.
    ms=pymeshlab.MeshSet()
    ids=np.column_stack([np.arange(len(points),dtype=float),np.zeros(len(points))])
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=points,face_matrix=faces.astype(np.int32),v_scalar_array=q,v_tex_coords_matrix=ids))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=round(target),qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        autoclean=False,preservetopology=True,qualityweight=True)
    index=ms.current_mesh().vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(points[index],ms.current_mesh().vertex_matrix(),rtol=0,atol=1e-8)
    result=index[ms.current_mesh().face_matrix()]
    return used[result]

mesh=np.load(P/'work/bound.npz')
tags=mesh['tag']
head=mesh['head']
assert sum(tags=='Brass')==564
lod.collapse=simplify
original=lod.decimate_primitive
def reduce(doc,binary,p,level,weight):
    n=len(lod.source_faces(doc,binary,p))
    target={6950:[3000,1330,726],5048:[1500,570,290]}[n][int(level)-1]
    return original(doc,binary,p,target/n,weight)
lod.decimate_primitive=reduce
subset=lod.subset_primitive
def smooth_far(doc,binary,p,corners,added):
    q=subset(doc,binary,p,corners,added)
    count=corners.size//3
    if count>=1500:return q
    # The simplified coat spans several LOD0 hard edges. Share one area-weighted
    # normal across the split UV corners at each retained point of the coat.
    attr=q['attributes']
    v=lod.floats(doc,binary,attr['POSITION'])
    t=lod.source_faces(doc,binary,q)
    keys,index=np.unique(v,axis=0,return_inverse=True)
    index=index.ravel()
    face=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    smooth=np.zeros_like(keys)
    for col in t.T:np.add.at(smooth,index[col],face)
    smooth/=np.maximum(1e-12,np.linalg.norm(smooth,axis=1,keepdims=True))
    ac=doc['accessors'][attr['NORMAL']]
    offset=doc['bufferViews'][ac['bufferView']].get('byteOffset',0)+ac.get('byteOffset',0)
    normal=np.frombuffer(binary,dtype='<f4',count=len(v)*3,offset=offset).reshape(-1,3)
    if count in (570,290):
        # A collapsed eyelid should shade like the surrounding socket.
        x,h,z=v.T
        eye=(z>.078)&(h>1.568)&(h<1.608)&(abs(x)<.055)
        roundness=np.stack([x/.092,(h-1.587)/.17,np.ones_like(z)],1)
        roundness/=np.linalg.norm(roundness,axis=1,keepdims=True)
        assert eye.any()
        normal[eye]=roundness[eye]
        # The coarse lip surfaces span the inner seam. Keep the muzzle rounded
        # and carry the parting line in the projected albedo instead.
        mouth=(z>.104)&(abs(h-1.526)<.026)&(abs(x)<.036)
        n=np.stack([x/.057,(h-1.528)/.08,np.ones_like(z)],1)
        normal[mouth]=n[mouth]/np.linalg.norm(n[mouth],axis=1,keepdims=True)
        return q
    coat=(v[:,1]>.85)&(v[:,1]<1.428)&(abs(v[:,0])<.245)
    if count==1330:
        coat=(v[:,1]>1.09)&(v[:,1]<1.395)&(abs(v[:,0])<.263)
    assert coat.sum()>50 and np.all(np.linalg.norm(smooth[index[coat]],axis=1)>.999)
    normal[coat]=smooth[index[coat]]
    x,h,z=v.T
    lace=(z>.10)&(abs(x)<.031)&(h>1.2)&(h<1.375)
    normal[lace]=[0,.1644,.9864]
    return q
lod.subset_primitive=smooth_far
sys.argv=['build_lods.py',str(w/'tiers.glb'),'M362',str(w/'reduced.glb'),'1:1,2:2,3:3']
lod.main()
