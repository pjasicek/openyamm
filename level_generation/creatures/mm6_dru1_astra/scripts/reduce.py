"""Plan the three index sets on the accepted surface. Keep both sides of each garment in register."""
from pathlib import Path
import numpy as np,sys,json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import pymeshlab
P=Path(__file__).resolve().parents[1]
w=P/'work'
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
s=np.load(w/'s4b/surface.npz')
V,T,G=s['v'],s['tri'],s['tag']
section=json.loads((w/'sections.json').read_text())
_,piece=connected_components(coo_matrix((np.ones(T.size),(T.ravel(),np.roll(T,1,1).ravel()))),directed=False)
main=piece[T[:,0]]==piece[0]
head=np.zeros(len(T),bool)
head[np.load(w/'head_uv.npz')['which']]=True
neck=np.intersect1d(T[~head],T[head])
assert len(neck)==16

def shell(name,rows,cols):
    grid=np.array(section[name])[:,rows][:,:,cols]
    if name=='Cloak':
        # Keep the contact columns of the shoulder seat. Switch to crest and valley columns below it.
        seat=[[0,1,2,4,5,6,7,8,10,12,13,14,15,16,18,19,20],
              [0,1,2,6,8,10,12,14,18,19,20],[0,1,2,6,8,12,14,18,19,20]][level-1]
        stop=7 if level==3 else 6
        grid[:,:stop]=np.array(section[name])[:,:stop,seat]
    other=dict(zip(*grid.reshape(2,-1)))
    faces=[]
    rails=np.array(section["rails"])
    if name=="Cloak":
        for outer,inner in rails:other.update(zip(outer,inner))
    for upper,lower in zip(grid[0],grid[0,1:]):
        for a,b,c,d in zip(upper,upper[1:],lower,lower[1:]):
            if name=='Cloak' and a in rails[0,0,:-1] and c in rails[0,0]:
                mid=rails[0,0,list(rails[0,0]).index(a)+1]
                faces.extend([[a,b,d],[a,d,mid],[mid,d,c]])
            elif name=='Cloak' and b in rails[1,0,:-1] and d in rails[1,0]:
                mid=rails[1,0,list(rails[1,0]).index(b)+1]
                faces.extend([[a,b,mid],[a,mid,d],[a,d,c]])
            elif name=='Panel' and len(cols)==3 and a in grid[0,0]:
                mid=a+1
                other[mid]=other[a]+1
                faces.extend([[a,mid,c],[mid,b,d],[mid,d,c]])
            else:faces.extend([[a,b,d],[a,d,c]])
    if name=='Panel':faces=[f[::-1] for f in faces]
    edges={(a,b) for f in faces for a,b in zip(f,f[1:]+f[:1])}
    result=faces+[[other[j] for j in f[::-1]] for f in faces]
    for a,b in sorted(edges):
        if (b,a) in edges:continue
        if name=='Cloak' and a in rails[1,0] and b in rails[1,0]:
            result.extend([[b,a,other[b]],[a,other[a],other[b]]])
        else:result.extend([[b,a,other[a]],[b,other[a],other[b]]])
    return np.array(result)

def simplify(faces,budget):
    ids,local=np.unique(faces,return_inverse=True)
    quality=np.ones(len(V))
    for tags,value in [(('Nail','Hand'),.55),(('Leg','Boot','Arm','Belt'),1.8),
                       (('Cuff','Armlet','Bracer'),2.3),(('Eye','Iris','Brow'),2.),
                       (('Hair',),1.25)]:
        quality[T[np.isin(G,tags)]]=value
    if level>=2:
        quality[(V[:,2]>1.31)&(V[:,2]<1.38)&(abs(V[:,0])>.105)]=14.
        if level==2:quality[(V[:,2]>1.26)&(V[:,2]<1.36)&(V[:,1]>.018)&(abs(V[:,0])>.09)]=42.
        quality[(V[:,2]>.9)&(V[:,2]<1.0)&(V[:,1]<-.075)]=5
    ms=pymeshlab.MeshSet()
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=V[ids],face_matrix=local.reshape(-1,3).astype(np.int32),
        v_scalar_array=quality[ids],v_tex_coords_matrix=np.column_stack([ids,np.zeros(len(ids))])))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=budget,qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        preservetopology=True,qualityweight=True)
    mesh=ms.current_mesh()
    index=mesh.vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(V[index],mesh.vertex_matrix(),rtol=0,atol=1e-8)
    return index[mesh.face_matrix()]

def closed(faces):
    edges=np.column_stack([faces.ravel(),np.roll(faces,1,1).ravel()])
    u,count=np.unique(edges,axis=0,return_counts=True)
    assert u.shape==edges.shape,u[count>1]
    assert np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1].min()==2
    a,b,c=V[faces].transpose(1,0,2)
    assert (np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-10).all()
    assert np.sum(a*np.cross(b,c))>0

for level in (1,2,3):
    i=level-1
    cape=shell('Cloak',list(range(10)),
        [[0,1,3,4,6,7,8,9,10,11,12,13,14,16,17,19,20],[0,1,3,7,8,10,12,13,17,19,20],[0,1,3,7,8,12,13,17,19,20]][i])
    if level==1:
        grid=np.array(section['Cloak'])
        remap=np.arange(len(V))
        for col in (9,11):
            remap[grid[:,6:8,col]]=grid[:,6:8,2*col-10]
        cape=remap[cape]
        cape=cape[(cape!=np.roll(cape,1,1)).all(1)]
    if level==3:
        # Keep the contact columns at the shoulders and heels. Thin the broad back.
        grid=np.array(section['Cloak'])
        remap=np.arange(len(V))
        for row in (1,3,7):
            remap[grid[:,row,6:15]]=grid[:,row+1,6:15]
        cape=remap[cape]
        cape=cape[(cape!=np.roll(cape,1,1)).all(1)]
    hood=shell('Hood',[[0,1,2,3,4,5,6,8,10,11],[0,1,3,5,7,9,11],[0,2,4,6,9,11]][i],
        [[0,1,3,5,7,9,11,13,14],[0,2,4,7,10,12,14],[0,3,7,11,14]][i])
    panel=shell('Panel',[list(range(7)),[0,1,2,3,4,6],[0,1,2,4,6]][i],[list(range(5)),[0,2,4],[0,2,4]][i])
    for f in (cape,hood,panel):closed(f)
    face=simplify(T[head],[1550,540,202][i])
    core=simplify(T[main&~head],[2420,1030,568][i])
    closed(np.vstack((face,core)))
    assert np.array_equal(neck,np.intersect1d(face,core))
    medal=simplify(T[piece[T[:,0]]==piece[3376]],[42,20,10][i])
    closed(medal)
    body=np.vstack([core,medal,cape,hood,panel])
    print(level,len(body)+len(face),[len(x) for x in (core,face,medal,cape,hood,panel)],flush=True)
    np.savez(w/f'plan{level}.npz',body=body,head=face,core=core,cloak=cape,hood=hood,panel=panel)

if '--plan' in sys.argv:sys.exit(0)
# Feed the planned source triangles to the house LOD corner/UV and normal transfer.
from unwrap_lods import unwrap
import copy
folder=w/'bake4'
folder.mkdir(exist_ok=True)
doc,binary=lod.read_glb(w/'s4b/stage3_candidate.glb')
binary=bytearray(binary)
meshes=doc['meshes']
base=meshes[0]
base['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
for level in (1,2,3):
    mesh=dict(name=f'Druidess_LOD{level}',primitives=[])
    plan=np.load(w/f'plan{level}.npz')
    atlas={}
    for i,part in enumerate(('body','head')):
        src=base['primitives'][i]
        f=plan[part]
        target=V[f][:,:,[0,2,1]]*[1,1,-1]
        def indexed(points,faces,*args):
            distance,ids=cKDTree(points).query(target)
            assert distance.max()<1.e-6
            return ids
        lod.collapse=indexed
        pr=lod.subset_primitive(doc,binary,src,*lod.decimate_primitive(doc,binary,src,1))
        mesh['primitives'].append(pr)
        pos=lod.floats(doc,binary,pr['attributes']['POSITION'])
        tri=lod.source_faces(doc,binary,pr)
        assert np.allclose(pos[tri],target,atol=1.e-6)
        size=[768,512,256][level-1]>>i
        atlas[f'p{i}_size']=size
        atlas[f'p{i}_uv']=unwrap(pos,tri,size)
    np.savez(folder/f'lod{level}.npz',**atlas)
    meshes.append(mesh)
for level,mesh in enumerate(meshes[:]):
    shadow=lod.merge_body_shadow(doc,binary,mesh)
    pr=shadow['primitives'][0]
    pr['extensions']=copy.deepcopy(mesh['primitives'][0]['extensions'])
    if level:lod.tuck_shadow(doc,binary,shadow,base,level)
    else:
        pos=lod.floats(doc,binary,pr['attributes']['POSITION'])
        doc['accessors'][pr['attributes']['POSITION']].update(min=pos.min(0).tolist(),max=pos.max(0).tolist())
    meshes.append(shadow)
lod.write_glb(w/'geometry4.glb',doc,bytes(lod.compact(doc,binary)))
