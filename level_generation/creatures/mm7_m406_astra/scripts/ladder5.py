"""Replay the MeshLab patches, mirroring each front collapse into the lining."""
from sets5 import *
b=np.load(D/'sets.npz')
log=json.loads((D/'collapses.json').read_text())
names=['face','coif','helmet','shirt','panels','hips','arms','armour','plate','boots']
cuts={
    'safe':[520,214,106,96,44,0,52,350,380,72],
    '9500':[524,242,110,142,72,0,168,410,476,90],
    '8500':8670,'7500':7500}
def trial(tag,limits,probe=False):
    stress=isinstance(limits,int)
    if stress:
        sequence=json.loads((D/'stress.json').read_text())
        remaining=dict.fromkeys(names,10000)
    else:
        remaining=dict(zip(names,limits))
        sequence=log
        if tag=='safe' and not probe:
            sequence=[q for q in log if q[2]!='face']+json.loads((D/'portrait.json').read_text())
            remaining.update(face=496,arms=68,plate=400,boots=78,panels=48)
    original=np.arange(len(v))
    dest=original.copy()
    for i,j,name,cost in sequence:
        if stress and 2*np.count_nonzero(dest==original)-4<=limits:break
        if remaining[name]<=0:continue
        assert dest[i]==i and dest[j]==j
        dest[dest==i]=j
        if name=='panels':
            assert min(lining[i],lining[j])>=0
            dest[dest==lining[i]]=lining[j]
        remaining[name]-=4 if name=='panels' else 2
    protected=b['exact'] if stress else b['keep']
    if tag=='safe' and not probe:
        protected=np.load(D/'locked.npy')
        # Restore whole collapse clusters touching a newly locked face.
        restore=np.isin(dest,dest[verts(protected&~b['keep'])]) & (dest!=np.arange(len(v)))
        # The two narrow rolled greave edges lose their highlights when joined to a flat.
        rolls=[i for leg in s['legs'] for row,indices in leg.items() if int(row) in (778,779,788,790,941,944) for i in indices]
        restore|=np.isin(dest,dest[rolls])
        outside=np.flatnonzero(lining>=0)
        restore[lining[outside]]|=restore[outside]
        restore[outside]|=restore[lining[outside]]
        dest[restore]=np.flatnonzero(restore)
    new=dest[T]
    sel=(new!=np.roll(new,1,1)).all(1)
    assert np.array_equal(new[protected],T[protected]) and np.all(dest[b['pins']]==np.flatnonzero(b['pins']))
    tri=new[sel]
    base=np.arange(T.size).reshape(-1,3)
    c=np.empty(len(v),int)
    c[T]=base
    corners=np.where(new==T,base,c[new])[sel]
    assert np.array_equal(T.ravel()[corners],tri)
    src,ix=np.unique(tri,return_inverse=True)
    assert np.isin(b['seams'],src).all() and np.isin(np.flatnonzero(b['floor']|b['hand']),src).all()
    e=np.stack((tri,np.roll(tri,1,1)),2).reshape(-1,2)
    assert (np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2).all()
    assert len(np.unique(e,axis=0))==len(e)
    assert len(tri)==2*len(src)-4
    assert {tuple(sorted(t)) for t in lining[new[sel&outer]]}=={tuple(sorted(t)) for t in new[sel&inner]}
    np.savez(D/f'mesh_{tag}.npz',verts=a['verts'][src],faces=ix.reshape(-1,3),wuv=a['wuv'].reshape(-1,2)[corners],
             src_index=src,corners=corners,region=b['region'][sel],sel=sel)
    print(tag,len(tri),flush=True)
if __name__=='__main__':
    import sys
    for tag,limits in cuts.items():trial(tag,limits,'probe' in sys.argv)
