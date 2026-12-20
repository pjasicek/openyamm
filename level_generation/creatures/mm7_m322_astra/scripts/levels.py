"""Keep the original corners along near UV borders. The two far sets get new, filtered maps."""
from pathlib import Path
import copy,sys
import numpy as np
import pymeshlab
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
w=P/'work'
doc,buf=lod.read_glb(w/'lod0.glb')
buf=bytearray(buf)
base,=doc['meshes']
base['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
budgets=[(3020,1480),(1370,530),(748,252)]

def collapse(v,f,target,curvature_weight=0):
    # Keep the seam between the head and body fixed, even on LOD3.
    x,y,z=v.T
    hand=(abs(x)>.31)&(y<.953)&(y>.76)
    detail=(y>1.55)&(y<1.665)&(z>.044)
    ear=(abs(x)>.065)&(y>1.58)&(y<1.66)
    importance=np.select([hand,detail,ear,y<.035],[3.3,1.8,2.4,1.6],1.)
    ms=pymeshlab.MeshSet()
    ids=np.column_stack([np.arange(len(v),dtype=float),np.zeros(len(v))])
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=np.ascontiguousarray(v),face_matrix=f.astype(np.int32),
                               v_tex_coords_matrix=ids,v_scalar_array=importance))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=round(target),qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        preservetopology=True,qualityweight=True)
    mesh=ms.current_mesh()
    idx=mesh.vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.max(abs(mesh.vertex_matrix()-v[idx]))<1e-8
    return idx[mesh.face_matrix()]

def near(prim,target):
    def attr(k):return lod.floats(doc,buf,prim['attributes'][k])
    pos,uv,norm=map(attr,['POSITION','TEXCOORD_0','NORMAL'])
    a,inv=np.unique(np.c_[pos,uv],axis=0,return_inverse=True)
    f=inv[lod.source_faces(doc,buf,prim)]
    v=a[:,:3]
    # MeshLab welds exactly coincident UV splits on import. Give them distinct
    # sub-micron coordinates during collapse, then index the original corners.
    separated=v.copy()
    separated[:,0]+=np.arange(len(v))*1e-10
    locked=np.zeros(len(v),bool)
    for _ in range(10):
        pin=locked[f].any(1)
        ids,local=np.unique(f[~pin],return_inverse=True)
        reduced=ids[collapse(separated[ids],local.reshape(-1,3),target-pin.sum())]
        reduced=np.vstack((reduced,f[pin]))
        coords=a[reduced,3:]
        signed=np.linalg.det(coords[:,1:]-coords[:,:1])
        if (signed<0).all():break
        locked[reduced[signed>=0]]=True
    assert (signed<0).all()
    print('near',len(reduced),'flipped',sum(signed>=0),'pinned',pin.sum())
    # Choose the matching side of a split normal at cuffs and narrow panel edges.
    cross=np.cross(v[reduced[:,1]]-v[reduced[:,0]],v[reduced[:,2]]-v[reduced[:,0]])
    members=[[] for _ in a]
    for j,k in enumerate(inv): members[k].append(j)
    return np.array([[max(members[c],key=lambda j:n@norm[j]) for c in face] for n,face in zip(cross,reduced)])

lod.collapse=collapse
for level,budget in enumerate(budgets,1):
    meshes=[]
    for p,count in zip(base['primitives'],budget):
        if level==1:
            corners,extra=near(p,count),[]
        else:
            corners,extra=lod.decimate_primitive(doc,buf,p,count/len(lod.source_faces(doc,buf,p)))
        pr=lod.subset_primitive(doc,buf,p,corners,extra)
        meshes.append(pr)
    doc['meshes'].append(dict(name=f'Elf_LOD{level}',primitives=meshes))
for level,mesh in enumerate(doc['meshes'][:4]):
    shadow=lod.merge_body_shadow(doc,buf,mesh)
    pr,=shadow['primitives']
    pr['extensions']=copy.deepcopy(mesh['primitives'][0]['extensions'])
    if level:lod.tuck_shadow(doc,buf,shadow,base,level)
    pos=lod.floats(doc,buf,pr['attributes']['POSITION'])
    doc['accessors'][pr['attributes']['POSITION']].update(min=pos.min(0).tolist(),max=pos.max(0).tolist())
    doc['meshes'].append(shadow)
    _,inv=np.unique(pos,axis=0,return_inverse=True)
    tri=inv[lod.source_faces(doc,buf,pr)]
    edges=np.stack((tri,np.roll(tri,1,1)),axis=-1).reshape(-1,2)
    print('level',level,len(tri),'triangles')
    assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
    assert len(np.unique(edges,axis=0))==len(edges)
lod.write_glb(w/'reduced.glb',doc,bytes(lod.compact(doc,buf)))
