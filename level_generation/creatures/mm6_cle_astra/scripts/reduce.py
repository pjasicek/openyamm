"""Use the house LOD builder with the two sets locked together along the neck."""
from pathlib import Path
import numpy as np,sys
import pymeshlab
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
w=P/'work'
# A simplified edge can cut through the pole even if its endpoints both clear it.
# Project the violating chord out along its closest radius with minimum total movement.
# The grasp is rigid in this rest frame throughout the clips.
from bind import H,basis,scale,dot,unit
from grip import clearance
def fit(pts,faces):
    v,idx=np.unique(pts,axis=0,return_inverse=True)
    t=idx[faces]
    q=(v[:,[0,2,1]]*[1000,-1000,1000]-H['Staff']*scale)@basis
    around=(abs(q[:,0])<65)&(np.linalg.norm(q[:,1:],axis=1)<66)
    faces=t[around[t].all(1)]
    if not len(faces):return pts
    e=np.unique(np.sort(np.vstack((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]])),axis=1),axis=0)
    p=q[:,1:].copy()
    a,b=e.T
    for _ in range(90):
        d=p[b]-p[a]
        u=np.clip(-dot(p[a],d)/np.maximum(1e-10,dot(d,d)),0,1)
        proj=p[a]+u[:,None]*d
        r=np.linalg.norm(proj,axis=1)
        k=np.argmin(r)
        if r[k]>15.59:break
        weights=np.array([1-u[k],u[k]])
        p[e[k]]+=np.outer(weights/(weights@weights),unit(proj[k])*(15.625-r[k]))
    before=np.cross(q[faces[:,1]]-q[faces[:,0]],q[faces[:,2]]-q[faces[:,0]])
    delta=p-q[:,1:]
    q[:,1:]=p
    after=np.cross(q[faces[:,1]]-q[faces[:,0]],q[faces[:,2]]-q[faces[:,0]])
    assert clearance(q+[0,-15.5125-15.06,94],faces,15.5125).min()>.05
    assert dot(unit(before),unit(after)).min()>FOLD
    return pts+((delta@basis[:,1:].T)[:,[0,2,1]]*[1,1,-1]*.001)[idx]

def fit_grip(doc,buf,pr):
    i=pr['attributes']['POSITION']
    pts=lod.floats(doc,buf,i)
    fitted=fit(pts,lod.source_faces(doc,buf,pr))
    if fitted is pts:return
    acc=dict(doc['accessors'][i],min=fitted.min(0).tolist(),max=fitted.max(0).tolist())
    pr['attributes']['POSITION']=lod.append_accessor(doc,buf,acc,fitted.astype('<f').tobytes())

def collapse(points,faces,target,boundary=True):
    ids,index=np.unique(faces,return_inverse=True)
    return ids[decimate(points[ids],index.reshape(-1,3),target,boundary)]

def decimate(points,faces,target,boundary):
    # The only free edge of each welded set is the common neck ring.
    # Preserve it even on the last reduction. Weight the small fingers separately.
    hand=(abs(points[:,0])>.237)&(points[:,1]<.84)&(points[:,1]>.61)
    q=np.where(hand,3.5,1.)
    # glTF splits positions at chart and normal seams. Carry the original index explicitly.
    ms=pymeshlab.MeshSet()
    ids=np.column_stack([np.arange(len(points),dtype=float),np.zeros(len(points))])
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=points,face_matrix=faces.astype(np.int32),v_scalar_array=q,v_tex_coords_matrix=ids))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=round(target),qualitythr=.3,
        preserveboundary=boundary,optimalplacement=False,preservenormal=True,planarquadric=True,
        preservetopology=True,qualityweight=bool(hand.any()))
    index=ms.current_mesh().vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(points[index],ms.current_mesh().vertex_matrix(),rtol=0,atol=1e-8)
    result=index[ms.current_mesh().face_matrix()]
    if points[:,1].min()>1.30 and boundary:
        longest=np.linalg.norm(points[result]-points[np.roll(result,1,1)],axis=2).max()
        print('Longest head edge, m',longest,flush=True)
        assert longest<LONGEST
    return result

# Share of the cloth kept per layer and of the head's budget, by body target. far6.py sets its own.
def cloth_share(target):return .34 if target>2000 else .21
def head_budget(target):return target
def fist_budget(target):return 0
def grasp(pts):
    """Bind positions in the staff's frame, mm: along the pole, then across it."""
    return (pts[:,[0,2,1]]*[1000,-1000,1000]-H['Staff']*scale)@basis
def symbol_budget(count,target):return count
MIN_BODY=750
LONGEST=.09   # m, head edge
FOLD=.7       # cosine, how far fitting the fist may turn a face

def simplify(points,faces,target,curvature_weight=0):
    if points[:,1].min()>1.30:return collapse(points,faces,head_budget(target))
    import json
    d=np.load(w/'bound4.npz')
    sections=json.loads((w/'sections.json').read_text())
    dist,idx=cKDTree(d['v'][:,[0,2,1]]*[1,1,-1]).query(points)
    assert max(dist)<1e-6
    reverse=np.full(len(d['v']),-1)
    reverse[idx]=np.arange(len(idx))
    opposite=np.full(len(points),-1)
    for k,j in sections['pairs'].items():opposite[reverse[int(k)]]=reverse[j]
    outside=opposite>=0
    garment=outside.copy()
    garment[opposite[outside]]=True
    assert np.all(garment[faces].all(1)==garment[faces].any(1))
    # Decimate one layer of each garment. Mirror its connectivity on the
    # lining, then sew the surviving boundary to its corresponding inner edge.
    outer=faces[outside[faces].all(1)]
    fraction=cloth_share(target)
    shell=collapse(points,outer,len(outer)*fraction,False)
    ed=np.concatenate([shell[:,[j,(j+1)%3]] for j in range(3)])
    _,i,count=np.unique(np.sort(ed,axis=1),axis=0,return_index=True,return_counts=True)
    assert count.max()==2
    a,b=ed[i[count==1]].T
    lining=opposite[shell[:,::-1]]
    hem=np.vstack([np.c_[b,a,opposite[a]],np.c_[b,opposite[a],opposite[b]]])
    cloth=np.vstack([shell,lining,hem])
    cross=np.isin(idx,np.unique(d['tri'][d['tag']=='Ankh']))
    symbol=faces[cross[faces].all(1)]
    if symbol_budget(len(symbol),target)<len(symbol):symbol=collapse(points,symbol,symbol_budget(len(symbol),target),False)
    body=faces[~(garment|cross)[faces].any(1)]
    remaining=target-len(cloth)-len(symbol)
    print('double layer',len(cloth),'ankh',len(symbol),'body',round(remaining))
    assert remaining>MIN_BODY
    budget=fist_budget(target)
    if budget:
        # Keep the closed fist from a finer level, then take the rest of the cut from the other skin.
        body=collapse(points,body,budget)
        q=grasp(points)
        near=(abs(q[:,0])<65)&(np.linalg.norm(q[:,1:],axis=1)<66)
        kept=near[body].all(1)
        print('fist',kept.sum(),'of',len(body))
        remaining-=kept.sum()
        assert remaining>MIN_BODY
        return np.vstack([cloth,symbol,body[kept],collapse(points,body[~kept],remaining)])
    return np.vstack([cloth,symbol,collapse(points,body,remaining)])

subset=lod.subset_primitive
def fitted_primitive(doc,buf,*args):
    pr=subset(doc,buf,*args)
    fit_grip(doc,buf,pr)
    return pr
lod.subset_primitive=fitted_primitive
lod.collapse=simplify

if __name__=='__main__':
    # Blender's seam weld discards authored corner normals along the turned hems.
    # Match on both the bind position and UV to distinguish the inner and outer faces.
    doc,binary=lod.read_glb(w/'mapped.glb')
    binary=bytearray(binary)
    base=doc['meshes'][0]
    near=doc['meshes'][base['extras']['openyamm_lods'][0]]
    for src,dst in zip(base['primitives'],near['primitives']):
        def key(pr):
            return np.hstack([lod.floats(doc,binary,pr['attributes'][k]) for k in ('POSITION','TEXCOORD_0')])
        original=lod.floats(doc,binary,src['attributes']['NORMAL'])
        index=dst['attributes']['NORMAL']
        norm=lod.floats(doc,binary,index).copy()
        faces=lod.source_faces(doc,binary,dst)
        points=key(dst)
        tri=points[faces,:3]
        face=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        face/=np.linalg.norm(face,axis=1,keepdims=True)
        dist,ids=cKDTree(key(src)).query(points,k=8)
        # A vertex on the hem can need two distinct normals in the same UV chart.
        # Split the surviving corners where the face directions choose different sides.
        agreement=np.einsum('ijkd,id->ijk',original[ids[faces]],face)
        choice=(agreement-2500*dist[faces]).argmax(axis=2)
        selected=np.take_along_axis(ids[faces],choice[...,None],axis=2)[...,0]
        selected[dist[faces,0]>.014]=-1
        pairs,indices=np.unique(np.stack((faces,selected),axis=-1).reshape(-1,2),axis=0,return_inverse=True)
        vertices,source=pairs.T
        chosen=norm[vertices]
        keep=source>=0
        chosen[keep]=original[source[keep]]
        for semantic,idx in dst['attributes'].items():
            acc=dict(doc['accessors'][idx],count=len(vertices))
            packed=chosen.astype('<f') if semantic=='NORMAL' else lod.rows(doc,binary,idx)[vertices]
            dst['attributes'][semantic]=lod.append_accessor(doc,binary,acc,packed.tobytes())
        assert len(pairs)<65536
        acc=dict(componentType=5123,type='SCALAR',count=indices.size)
        dst['indices']=lod.append_accessor(doc,binary,acc,indices.astype('<u2').tobytes())
    fit_grip(doc,binary,near['primitives'][0])
    lod.write_glb(w/'near.glb',doc,binary)
    sys.argv=['build_lods.py',str(w/'near.glb'),'Cleric',str(w/'reduced.glb'),'2:0.35,3:0.20']
    lod.main()
