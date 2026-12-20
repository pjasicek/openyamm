"""Stage 7. Rest edits in the original welded vertex numbering, in Blender millimetres."""
from clay import W,P,T,unit,np,Glb
from scipy.spatial import cKDTree

src=W/'original_s6'
review=P/'review/s7'
data=np.load(W/'motion.npz')
rest=data['v']*1000
assert np.array_equal(T,data['tri'])
tree=cKDTree(rest)
# Taper the ear socket down to the mandibular angle and return under the hair.
anchors={
    786:(64,51,1604),799:(54,16,1586),800:(55.4,30,1587),
    801:(56.2,50,1588),942:(51.3,53.6,1579),943:(44,58,1577),944:(35,65,1580.5),
    945:(26,72,1581),946:(18.5,76,1581),947:(10,81,1582),
    953:(51,64,1568),952:(39,72,1568),951:(25,78,1568),950:(13,82.5,1570),
    1201:(51.3,20,1574),1202:(49,37,1574),1203:(45.2,52.4,1572.1),1204:(37.3,59.1,1571.7),
    1205:(29.1,65,1571.4),1206:(20,70.5,1571.3),1207:(10.5,74,1571),1208:(0,75.5,1571),
    954:(62,51,1571),955:(69.5,49,1570),956:(74,52,1570)
}
moved=rest.copy()
for i,xyz in anchors.items():
    mirror=np.array([-1,1,1])
    dist,j=tree.query(rest[i]*mirror)
    assert dist<3,(i,dist)
    moved[i],moved[j]=xyz,xyz*mirror
changed=(moved!=rest).any(1)
assert (data['weights'][changed,5]==1).all()
assert (rest[changed,1]>0).all() and (rest[changed,2]>1560).all()

def geometric(v,t):
    a,b,c=v[t].transpose(1,0,2)
    return unit(np.cross(b-a,c-a))

def angles(v):
    normal=geometric(v,T)
    result=np.zeros_like(v)
    for i,j,k in [T.T,np.roll(T,1,1).T,np.roll(T,2,1).T]:
        dot=(unit(v[j]-v[i])*unit(v[k]-v[i])).sum(1)
        np.add.at(result,i,normal*np.arccos(dot.clip(-1,1))[:,None])
    return unit(result)

original=np.load(W/'corner.npy')
new=angles(moved)
delta=new-angles(rest)
normals=unit(original+delta[T])
# Round the skin side where the hair folds back. This ring shares normals with the hair.
for i,guide in [(801,[.88,-.2,-.43]),(942,[.72,-.12,-.68]),(943,[.54,.21,-.81])]:
    j=tree.query(rest[i]*mirror)[1]
    new[i]=unit(np.array(guide))
    new[j]=new[i]*mirror
normals[changed[T]]=new[T][changed[T]]

def put(g,index,values):
    a=g.json['accessors'][index]
    buf=g.json['bufferViews'][a['bufferView']]
    assert a['componentType']==5126 and a['type']=='VEC3' and 'byteStride' not in buf
    offset=buf.get('byteOffset',0)+a.get('byteOffset',0)
    np.frombuffer(g.bin,'<f4',count=values.size,offset=offset)[:]=values.ravel()
    if 'min' in a:
        a.update(min=values.min(0).tolist(),max=values.max(0).tolist())

def sculpt(g):
    # The caster is the original unwrapped head appended to the body, with its own inset.
    # Preserve that inset through the move, including the split vertex copies.
    ref=Glb(src/'work/transfer6.glb')
    for level,mesh in enumerate(g.json['meshes']):
        pr=mesh['primitives'][-1]
        attr=pr['attributes']
        p,n=[g.accessor(attr[k]) for k in ('POSITION','NORMAL')]
        raw=p
        if level>=4:
            h=ref.json['meshes'][level-4]['primitives'][1]['attributes']
            raw=ref.accessor(h['POSITION'])
            assert np.array_equal(n[-len(raw):],ref.accessor(h['NORMAL']))
        dist,ids=tree.query(raw[:,[0,2,1]]*[1000,-1000,1000])
        assert dist.max()<.001
        offset=len(p)-len(raw)
        out=p.copy()
        sel=changed[ids]
        # At LOD2/3 one long triangle spans the entire nape. Retain clearance at full yaw.
        scale=np.ones((len(ids),1))
        if level%4>=2:
            scale[np.isin(ids,[944,tree.query(rest[944]*mirror)[1]])]=.55
        shift=(moved-rest)[ids]*scale
        out[offset:][sel]+=shift[sel][:,[0,2,1]]*[.001,.001,-.001]
        active=sel | (abs(delta[ids]).max(1)>1.e-7)
        dirs=n[offset:][:,[0,2,1]]*[1,-1,1]
        dirs[~sel]=unit(dirs[~sel]+delta[ids[~sel]])
        dirs[sel]=unit(dirs[sel]+scale[sel]*(new[ids[sel]]-dirs[sel]))
        n[offset:][active]=dirs[active][:,[0,2,1]]*[1,1,-1]
        t=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        dot=(geometric(p,t)*geometric(out,t)).sum(1)
        assert dot.min()>0,(level,dot.min())
        put(g,attr['POSITION'],out)
        put(g,attr['NORMAL'],n)
    return g

if __name__=='__main__':
    from repaint_glb import repack
    review.mkdir(exist_ok=True)
    np.savez(W/'jaw7.npz',v=moved/1000,n=normals)
    for old,name in [('lod0','lod0'),('transfer6','transfer7')]:
        target=W/(name+'.glb')
        repack(src/f'work/{old}.glb',target)
        sculpt(Glb(target)).write(target)
