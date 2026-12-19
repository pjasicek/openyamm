"""Use the house LOD builder with a locked neck seam and hand protection."""
from pathlib import Path
import numpy as np,sys
import pymeshlab
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
w=P/'work/s4'
def simplify(points,faces,target,curvature_weight=0):
    # The only free edge of each welded set is the common neck ring.
    # Preserve it even on the last reduction. Weight the small fingers separately.
    hand=(abs(points[:,0])>.31)&(points[:,1]<1.32)
    # Narrow ropes disappear first if scored only on geometric error.
    # Weight the folds over both shoulders at distance.
    x,y,z=points.T
    belt=(abs(x)<.205)&(y>.85)&(y<1.09)&(z>.11)
    mantle=(y>1.31)&(y<1.53)&(abs(x)<.35)
    q=np.select([belt,mantle,hand],[9.,3.,3.5],1.)
    # glTF splits positions at chart and normal seams. Carry the original index explicitly.
    ms=pymeshlab.MeshSet()
    ids=np.column_stack([np.arange(len(points),dtype=float),np.zeros(len(points))])
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=points,face_matrix=faces.astype(np.int32),v_scalar_array=q,v_tex_coords_matrix=ids))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=round(target),qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        autoclean=False,preservetopology=True,qualityweight=bool(hand.any()))
    index=ms.current_mesh().vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(points[index],ms.current_mesh().vertex_matrix(),rtol=0,atol=1e-8)
    result=index[ms.current_mesh().face_matrix()]
    if points[:,1].min()>1.4:
        longest=np.linalg.norm(points[result]-points[np.roll(result,1,1)],axis=2).max()
        print('Longest head edge, m',longest,flush=True)
        assert longest<.09
    return result

# LOD1 samples the original maps. Keep every chart edge and hard normal split fixed.
# The shared reducer welds across those edges for the two levels with fresh UVs.
reduce_far=lod.decimate_primitive
def reduce(doc,binary,p,ratio,weight):
    if ratio<.5:return reduce_far(doc,binary,p,ratio,weight)
    points=lod.floats(doc,binary,p['attributes']['POSITION']).astype(float)
    faces=lod.source_faces(doc,binary,p)
    kept=simplify(points,faces,len(faces)*ratio)
    def border(tri):
        edges=np.stack((tri,np.roll(tri,1,1)),-1).reshape(-1,2)
        pairs,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        return pairs[counts==1]
    assert np.array_equal(border(faces),border(kept))
    return kept,[]

lod.decimate_primitive=reduce
lod.collapse=simplify

for name,plan in [('Mage','1:0.59,2:0.32,3:0.21'),('Staff','1:0.65,2:0.27,3:0.16')]:
    sys.argv=['build_lods.py',str(w/(name+'.glb')),name,str(w/(name+'_lods.glb')),plan]
    lod.main()
