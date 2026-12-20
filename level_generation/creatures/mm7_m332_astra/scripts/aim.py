"""Superimpose the two game look rotations on the standing and walking clips."""
from bind import *
angles=[(yaw,pitch) for pitch in (-35,-25,0,25,35) for yaw in (-60,-45,0,45,60)]
halves=rot(.5*log(np.array([rot([0,0,np.radians(y)])@rot([np.radians(-p),0,0]) for y,p in angles])))
def turns(x,r):
    # Reuse the weighted joint contributions across all 25 look directions.
    v=mv(r[idx],V[:,None]-heads[idx])+x[idx]
    aimed=np.zeros((len(angles),len(V),3))
    neck,head=map(keys.index,('Neck','Head'))
    for mask,pivot in [(idx==neck,neck),(idx==head,head)]:
        w=weights*mask
        q=np.einsum('ij,ijk->ik',w,v-x[pivot])
        out=q@trans(halves)+x[pivot]*w.sum(1)[:,None]
        if pivot==head:
            anchor=x[neck]*w.sum(1)[:,None]
            out=(out-anchor)@trans(halves)+anchor
        aimed+=out
    aimed+=np.einsum('ij,ijk->ik',weights*((idx<neck)|(idx>head)),v)
    assert np.max(abs(aimed[angles.index((0,0))]-skin(x,r)))<1e-4
    return aimed

if __name__=='__main__':
    import sys
    step=int(sys.argv[1]) if len(sys.argv)>1 else 1
    samples=[]
    asset=model('new')
    primitive,=asset.primitives
    assert np.array_equal(primitive['joints'],idx)
    assert np.allclose(primitive['weights'],weights) and np.allclose(1000*primitive['positions']@C.T,V)
    assert np.array_equal(primitive['triangles'],T)
    weights[:]=primitive['weights']
    rigid_ids=sorted(rigid)
    assert np.all(weights[rigid_ids,0]==1) and np.all(idx[rigid_ids,0]==keys.index('Head'))
    error=0
    for role in ('Standing','Walking'):
        for i in range(0,roles[role]*2+1,step):
            world=asset.world(asset.sample(role,i/60))
            bones=world[asset.joints]
            x=bones[:,:3,3]@C.T*1000
            r=C@bones[:,:3,:3]@trans(axes)
            q,_=asset.skinned_positions(world)[0]
            assert abs(1000*q@C.T-skin(x,r)).max()<.01
            samples.append((role,i,x,r))
    out=np.lib.format.open_memmap(work/'Look_skin.npy',mode='w+',dtype='f4',
                                  shape=(len(angles)*len(samples),len(V),3))
    rows=[]
    for role,i,x,r in samples:
        out[len(rows):len(rows)+len(angles)]=turns(x,r)
        aimed=out[len(rows):len(rows)+len(angles),rigid_ids]
        expected=(x[6]-x[5])@trans(halves)+x[5]
        base=(V[rigid_ids]-H['Head'])@r[6].T
        delta=aimed-(base@trans(halves@halves)+expected.reshape(-1,1,3))
        error=max(error,float(np.linalg.norm(delta,axis=-1).max()))
        rows.extend((role,i/2,*k) for k in angles)
    assert error<.1
    print(len(rows),'additive turns on exported skin. Max rigid error mm',error,flush=True)
    (P/'review/aim.json').write_text(json.dumps(dict(samples=len(rows),turns=angles,rigid_vertices=len(rigid_ids),max_error_mm=error)))
    (work/'angles.json').write_text(json.dumps(rows))
