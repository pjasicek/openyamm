"""One closed simplification per part. Original vertex locations and skin, fresh UVs for rebaking."""
from layout import *
from scipy.spatial import cKDTree,ConvexHull
import xatlas, pymeshlab as ml
# Nominal triangle budgets for colour 1-3 and silhouettes 0-3. Entries marked with * count per side.
parts={
    '*hand':[334,104,48,68,58,32,14], '*sleeve':[166,82,44,74,60,34,16],
    '*brace':[56,24,16,16,16,10,8], '*armhole':[98,46,22,18,16,0,0],
    '*leg':[128,62,34,62,46,28,16], '*boot':[112,80,44,76,62,36,16],
    '*cuff':[76,38,20,34,32,20,12], '*sole':[52,0,0,0,0,0,0],
    'seat':[68,40,22,36,26,16,12], 'belt':[82,44,28,34,30,18,10],
    'shirt':[72,34,20,26,18,0,0], 'vest':[190,88,44,84,66,46,26],
    'edge':[238,112,64,70,44,28,0], 'throat':[28,14,8,12,10,8,0],
    'hook':[248,116,66,108,88,56,40], 'cap':[46,0,0,0,0,0,0],
    'beard':[332,140,80,92,76,48,32], 'burn':[72,32,16,0,0,0,0],
    'nape':[58,28,14,26,18,10,0], 'face':[230,112,60,78,66,44,28],
    'ear':[100,42,20,24,16,0,0], 'nose':[100,42,24,26,18,12,8],
    'brow':[64,0,0,0,0,0,0], 'lid':[96,0,0,0,0,0,0],
    'eye':[64,0,0,0,0,0,0], 'buckle':[62,0,0,0,0,0,0]
}
def fleece(src):
    # Keep both corners of the hem and the full collar. Traverse each section in the source winding.
    stations=[0,2,4,6,8,10,12,14,16,20,24,28,32,36,40,44] if level==2 else [0,3,6,8,10,13,16,20,24,28,32,36,40,44]
    a=src.reshape(48,6)[stations,::2]
    b=np.roll(a,-1,1)
    c=np.roll(a,-1,0)
    d=np.roll(b,-1,0)
    return np.stack([a,c,b,b,c,d],axis=2).reshape(-1,3)
def solid(rings):
    # Quadric collapse across the coat's lining inverts the back. Keep the outside loops and close the ends.
    a,c=rings[:-1],rings[1:]
    b,d=np.roll(a,-1,1),np.roll(c,-1,1)
    wall=np.stack([a,b,c,b,d,c],axis=2).reshape(-1,3)
    caps=[[r[0],r[j],r[j+1]] for r in [rings[0,::-1],rings[-1]] for j in range(1,len(r)-1)]
    return np.vstack([wall,caps])
def reduce(part,count):
    src=np.flatnonzero(labels==part)
    tri=f[labels[f[:,0]]==part]
    if part=='vest' and level in (2,3):
        rows,cols=([0,2,5,8],[0,2,4,6,8,10,12,14,16]) if level==2 else ([0,5,8],[0,3,5,8,11,13,16])
        return solid(src.reshape(9,26)[rows][:,cols])
    if part=='shirt' and level in (2,3):
        return solid(src.reshape(7,14)[[0,2,4]][:,::2 if level==2 else 3])
    if part.endswith('leg') and level<=3:
        rows,cols=[([0,2,4,7,8,10],10),([0,2,5,8,10],7),([0,2,7,10],6)][level-1]
        return solid(src.reshape(11,14)[rows][:,np.rint(np.arange(cols)*14/cols).astype(int)])
    if part=='edge' and level in (2,3):return fleece(src)
    if level>=4 and part=='vest':
        # A continuous core casts the shadow even when the coat opens at the belt.
        src=np.flatnonzero(np.isin(labels,['vest','throat','belt','shirt','seat','edge']))
        hull=ConvexHull(v[src])
        tri=src[hull.simplices]
        a,b,c=v[tri].transpose(1,0,2)
        flip=(np.cross(b-a,c-a)*hull.equations[:,:3]).sum(1)<0
        tri[flip]=tri[flip,::-1]
    assert len(tri)>0
    ms=ml.MeshSet()
    ms.add_mesh(ml.Mesh(v[src],np.searchsorted(src,tri).astype(np.int32)))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=count,preservetopology=True,
              preservenormal=True,optimalplacement=False,qualitythr=.38,autoclean=True)
    m=ms.current_mesh()
    dist,nearest=cKDTree(v[src]).query(m.vertex_matrix())
    assert dist.max()<.000001
    q=src[nearest[m.face_matrix()]]
    edges,c=np.unique(np.sort(q[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)),axis=0,return_counts=True)
    if not (c==2).all():print(part,'unpaired edges',np.sum(c!=2))
    assert np.min(np.linalg.norm(np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]]),axis=1))>1.e-10
    return q
def atlas(tri,size):
    ii,local=np.unique(tri,return_inverse=True)
    a=xatlas.Atlas()
    a.add_mesh(v[ii].astype('f'),local.reshape(-1,3).astype('uint32'))
    pack=xatlas.PackOptions()
    pack.resolution=size; pack.padding=2
    a.generate(pack_options=pack)
    mapping,idx,uv=a[0]
    assert np.array_equal(ii[mapping[idx]],tri)
    uv=uv[idx].astype(float)
    assert np.abs(np.linalg.det(uv[:,1:]-uv[:,:1])).min()>1e-12
    return uv
labels=tags.copy()
for side in 'RL':labels[np.char.startswith(tags,side+'digit')|(tags==side+'palm')]=side+'hand'
head=np.isin(np.arange(len(v)),np.unique(frozen('head')[0]))
for level in [3,2,1,4,5,6,7]:
    dest=W/'frozen'/f'far{level}.npz'
    if dest.exists():
        print('level',level,'cached',len(np.load(dest)['f']))
        continue
    print('level',level,flush=True)
    ratio=[.89,.9,.91,.9,.92,.97,1][level-1]
    result=[]
    for part,budget in parts.items():
        amount=budget[level-1]
        if level>=4:
            if part in ('throat','belt','shirt','seat','edge'):continue
            if part=='vest':amount=[238,180,102,52][level-4]
            if part=='face':amount+=8
            if part=='*sleeve':amount+=4
        if not amount:continue
        for key in (['R'+part[1:],'L'+part[1:]] if part.startswith('*') else [part]):
            q=reduce(key,round(amount*ratio/2)*2)
            result.append(q)
            print(key,len(q),end=' ')
    tri=np.vstack(result)
    print('total',len(tri),flush=True)
    save={'f':tri}
    if level<4:
        size=[0,1024,512,256][level]
        for name in order:
            q=tri[head[tri[:,0]]==(name=='head')]
            save[name]=q
            save[name+'_uv']=atlas(q,size)
    np.savez(dest,**save)
