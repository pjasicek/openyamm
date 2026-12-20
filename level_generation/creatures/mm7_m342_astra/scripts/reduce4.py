"""One position index per original bind vertex, for all trials and the final LOD bake."""
from pathlib import Path
import numpy as np,sys,json
import pymeshlab
P=Path(__file__).resolve().parents[1]
w=P/'work/s4'
d=np.load(P/'work/bound.npz')
V,T,head,tags=d['v'],d['tri'],d['head'],d['tag']
plans=[[(3260,1340),(3660,1540),(4010,1790)],[(1390,510),(1730,670),(1930,870)],[(740,260),(930,320),(1120,380)]]
def simplify(level,ishead,count):
    k=head==ishead
    faces=T[k]
    part=tags[k]
    fixed=faces[:0]
    if not ishead:
        clasp=(part=='Brass')&(V[faces,0].max(1)<.05)
        if level==1:
            keep=np.isin(part,['Cord','Grommet','Bore','Inset'])|clasp
            fixed=faces[keep]
            faces=faces[~keep]
        else:
            # Close the leather socket under the buckle. The frame transfers in the bake.
            links={(a,b) for row in faces[clasp] for a,b in zip(row,np.roll(row,-1))}
            rim={a:b for a,b in links if (b,a) not in links}
            assert len(rim)==4
            a=min(rim)
            b=rim[a]
            c=rim[b]
            faces=np.vstack([faces[~clasp],[a,b,c],[a,c,rim[c]]])
    used,local=np.unique(faces,return_inverse=True)
    points=V[used]
    x,y,z=points.T
    def inpart(s):return np.isin(used,T[np.isin(tags,s.split())])
    if ishead:
        q=np.select([inpart('Eye Iris Pupil Lash Lip Brow'),inpart('Hoop'),y<-.054,z>1.635],
                    [90 if level<3 else 14,40 if level==1 else 6,14,6],1.)
    else:
        q=np.select([inpart('Hand Nail'),inpart('Shoe Sole'),inpart('Grip Sheath Brass'),
                     inpart('Belt'),inpart('Skirt Return Ruffle'),inpart('Band Cuff')],
                     [13,10,16,6,6,8],3.)
        q[inpart('Skin Sleeve')]=10.
    ms=pymeshlab.MeshSet()
    uv=np.column_stack([np.arange(len(points),dtype=float),np.zeros(len(points))])
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=points,face_matrix=local.reshape(-1,3).astype(np.int32),
                               v_scalar_array=q,v_tex_coords_matrix=uv))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=count-len(fixed),qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        autoclean=False,preservetopology=True,qualityweight=True)
    index=ms.current_mesh().vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(points[index],ms.current_mesh().vertex_matrix(),rtol=0,atol=1e-8)
    return np.vstack((fixed,used[index[ms.current_mesh().face_matrix()]]))
def trials():
    for l,row in enumerate(plans,1):
        for j,(b,h) in enumerate(row):
            a=simplify(l,False,b)
            c=simplify(l,True,h)
            f=np.vstack((a,c))
            e={(i,k) for r in f for i,k in zip(r,np.roll(r,1))}
            print(l,j,len(a),len(c),len(e)-3*len(f),sum((k,i) not in e for i,k in e),flush=True)
            assert len(e)==3*len(f) and all((k,i) in e for i,k in e)
            np.savez(w/f'trial_{l}_{j}.npz',body=a,head=c)
def reduce():
    sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
    import build_lods as lod
    from scipy.spatial import cKDTree
    chosen=[1,1,1]
    def selected(points,faces,level,weight):
        level=round(level)
        part='body' if len(faces)==7442 else 'head'
        t=np.load(w/f'trial_{level}_{chosen[level-1]}.npz')[part]
        dist,idx=cKDTree(points).query(V[:,[0,2,1]]*[1,1,-1])
        assert dist[t].max()<2e-7
        return idx[t]
    lod.collapse=selected
    original=lod.decimate_primitive
    def pick(doc,binary,p,level,weight):
        return original(doc,binary,p,level/len(lod.source_faces(doc,binary,p)),weight)
    lod.decimate_primitive=pick
    sys.argv=['build_lods.py',str(w/'tiers.glb'),'M342',str(w/'reduced.glb'),'1:1,2:2,3:3']
    lod.main()
if __name__=='__main__':
    if 'trials' in sys.argv:trials()
    else:reduce()
