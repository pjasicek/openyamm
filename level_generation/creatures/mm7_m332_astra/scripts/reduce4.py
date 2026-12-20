"""Use the house LOD builder with a locked neck seam and hand protection."""
from pathlib import Path
import json
import numpy as np,sys
import pymeshlab
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
w=P/'work/s4'

mesh=np.load(P/'work/bound.npz')
tags=mesh['tag']
head=mesh['head']

def simplify(points,faces,target,curvature_weight=0):
    body=len(faces)==6874
    part=tags[head!=body]
    assert len(part)==len(faces)
    fixed=faces[:0]
    x,y,z=points.T
    def member(names):
        return np.isin(np.arange(len(points)),faces[np.isin(part,names.split())])
    if body:
        q=np.select([member('Lace'),member('Nail Hand'),member('Grip Sheath'),
                     member('Brass'),member('Sole Shoe'),member('Belt Band Wrap'),member('Arm')],
                    [7.,18.,7.,4.,5.,2.,3.],1.)
    else:
        eyes=member('Iris Eye Lash Limbus Pupil')
        q=np.select([member('Ear')&(abs(x)>.093),member('Tie End'),eyes,member('Lip'),
                     (z>.07)&(y>1.515),member('Ear'),member('Tail'),y>1.73],
                    [350.,24.,100.,44.,18.,9.,5.,14.],1.)
    # Keep a transverse ring near each joint that flexes through the landing.
    if body and target==1320:q[(y>.16)&(y<.33)]*=6
    if body and target<900:q[member('Arm')&(y>1.10)]*=3
    if not body and target==300:q[member('Tail Tie')&(y>1.46)]*=9
    if body:
        # The two middle reductions cut across the top of the right deltoid.
        # Keep the same high point on each side so the stance stays level.
        rim=json.loads((P/'work/sections.json').read_text())['arms'][1][2][1]
        source=np.empty(len(mesh['v']),int)
        source[mesh['tri'][~head]]=faces
        before,peak,after=source[[rim[-1],rim[0],rim[1]]]
        cords=faces[part=='Lace']
        rim=np.isin(faces,cords).any(1)
        if target>2000:
            fixed=faces[rim]
            faces=faces[~rim]
        else:
            # At 180 and 72 px the cords are subpixel. Close their twenty
            # insets and project the crossed strips into the new colour map.
            edges={(a,b) for row in cords for a,b in zip(row,np.roll(row,-1))}
            loops={a:b for a,b in edges if (b,a) not in edges}
            assert len(loops)==80
            caps=[]
            while loops:
                a=min(loops)
                b=loops.pop(a)
                c=loops.pop(b)
                d=loops.pop(c)
                assert loops.pop(d)==a
                caps.extend([[a,b,c],[a,c,d]])
            faces=np.vstack([faces[part!='Lace'],caps])
    used,local=np.unique(faces,return_inverse=True)
    faces=local.reshape(-1,3)
    points=points[used]
    q=q[used]
    # glTF splits positions at chart and normal seams. Carry the original index explicitly.
    ms=pymeshlab.MeshSet()
    ids=np.column_stack([np.arange(len(points),dtype=float),np.zeros(len(points))])
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=points,face_matrix=faces.astype(np.int32),v_scalar_array=q,v_tex_coords_matrix=ids))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=round(target)-len(fixed),qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        autoclean=False,preservetopology=True,qualityweight=True)
    index=ms.current_mesh().vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(points[index],ms.current_mesh().vertex_matrix(),rtol=0,atol=1e-8)
    result=index[ms.current_mesh().face_matrix()]
    result=np.vstack([fixed,used[result]])
    if body and peak not in result:
        across=np.where((result==before).any(1)&(result==after).any(1))[0]
        assert len(across)==2
        halves=result[across].copy()
        halves[halves==before]=peak
        result[across]=np.where(result[across]==after,peak,result[across])
        result=np.vstack((result,halves))
    return result

lod.collapse=simplify
original=lod.decimate_primitive
def reduce(doc,binary,p,level,weight):
    n=len(lod.source_faces(doc,binary,p))
    target={6874:[3000,1320,734],5062:[1500,580,300]}[n][int(level)-1]
    return original(doc,binary,p,target/n,weight)
lod.decimate_primitive=reduce
sys.argv=['build_lods.py',str(w/'tiers.glb'),'Elf',str(w/'reduced.glb'),'1:1,2:2,3:3']
lod.main()
from scipy.spatial import cKDTree
doc,buf=lod.read_glb(w/'reduced.glb')
tree=cKDTree(mesh['v'])
for l in (1,2,3):
    joined=[]
    for p in doc['meshes'][l]['primitives']:
        pos=lod.floats(doc,buf,p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
        dist,ids=tree.query(pos)
        assert dist.max()<1e-6
        joined.append(ids[lod.source_faces(doc,buf,p)])
    f=np.vstack(joined)
    e=np.stack([f,np.roll(f,1,1)],-1).reshape(-1,2)
    assert np.all(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2)
    assert len(np.unique(e,axis=0))==len(e)
    np.save(w/f'level{l}.npy',f)
