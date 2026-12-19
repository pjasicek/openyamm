"""Use the house LOD builder with the two sets locked together along the neck."""
from pathlib import Path
import numpy as np,sys
import pymeshlab
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
w=P/'work'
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
    dot=np.einsum('ijkd,id->ijk',original[ids[faces]],face)
    choice=(dot-2500*dist[faces]).argmax(axis=2)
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
lod.write_glb(w/'near.glb',doc,binary)

def simplify(points,faces,target,curvature_weight=0):
    # The only free edge of each welded set is the common neck ring.
    # Preserve it even on the last reduction. Weight the small fingers separately.
    hand=(abs(points[:,0])>.43)&(points[:,1]<1.07)
    q=np.where(hand,3.5,1.)
    # glTF splits positions at chart and normal seams. Carry the original index explicitly.
    ms=pymeshlab.MeshSet()
    ids=np.column_stack([np.arange(len(points),dtype=float),np.zeros(len(points))])
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=points,face_matrix=faces.astype(np.int32),v_scalar_array=q,v_tex_coords_matrix=ids))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=round(target),qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        preservetopology=True,qualityweight=bool(hand.any()))
    index=ms.current_mesh().vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(points[index],ms.current_mesh().vertex_matrix(),rtol=0,atol=1e-8)
    result=index[ms.current_mesh().face_matrix()]
    if not hand.any():
        longest=np.linalg.norm(points[result]-points[np.roll(result,1,1)],axis=2).max()
        print('Longest head edge, m',longest,flush=True)
        assert longest<.09
    return result

lod.collapse=simplify
sys.argv=['build_lods.py',str(w/'near.glb'),'Peasant',str(w/'reduced.glb'),'2:0.25,3:0.15']
lod.main()
