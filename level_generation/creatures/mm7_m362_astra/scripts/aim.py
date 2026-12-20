"""Superimpose the two game look rotations on the standing and walking clips."""
from bind import *
angles=[(yaw,pitch) for pitch in [-35,-20,-10,0,10,20,35] for yaw in range(-60,61,15)]
halves=rot(.5*log(np.array([rot([0,0,np.radians(y)])@rot([np.radians(-p),0,0]) for y,p in angles])))
def turns(x,r):
    # Reuse the weighted joint contributions across all 63 look directions.
    v=mv(r[idx],V[:,None]-heads[idx])+x[idx]
    aimed=np.zeros((len(angles),len(V),3))
    neck,head,end=map(keys.index,('Neck','Head','Belt hanger'))
    for mask,pivot in [(idx==neck,neck),((idx>=head)&(idx<end),head)]:
        w=weights*mask
        q=np.einsum('ij,ijk->ik',w,v-x[pivot])
        out=q@trans(halves)+x[pivot]*w.sum(1)[:,None]
        if pivot==head:
            anchor=x[neck]*w.sum(1)[:,None]
            out=(out-anchor)@trans(halves)+anchor
        aimed+=out
    aimed+=np.einsum('ij,ijk->ik',weights*((idx<neck)|(idx>=end)),v)
    assert np.max(abs(aimed[len(angles)//2]-skin(x,r)))<1e-4
    return aimed

if __name__=='__main__':
    import sys
    step=int(sys.argv[1]) if len(sys.argv)>1 else 1
    samples=[]
    for role in ('Standing','Walking'):
        d=np.load(work/(role+'_poses.npz'))
        samples.extend((role,i,x*1000,r) for i,(x,r) in enumerate(zip(d['X'],d['R'])) if i%step==0)
    out=np.lib.format.open_memmap(work/'Look_skin.npy',mode='w+',dtype='f4',
                                  shape=(len(angles)*len(samples),len(V),3))
    rows=[]
    for role,i,x,r in samples:
        out[len(rows):len(rows)+len(angles)]=turns(x,r)
        rows.extend((role,i/2,*k) for k in angles)
    (work/'angles.json').write_text(json.dumps(rows))
