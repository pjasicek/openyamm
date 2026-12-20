"""Superimpose the two game look rotations on the standing and walking clips."""
from bind import *
angles=[(yaw,pitch) for pitch in (-20,-15,-10,0,10,15,20) for yaw in (-45,-30,-15,0,15,30,45)]
halves=rot(.5*log(np.array([rot([0,0,np.radians(y)])@rot([np.radians(-p),0,0]) for y,p in angles])))
def turns(x,r):
    # Reuse the weighted joint contributions across all 49 look directions.
    v=mv(r[idx],V[:,None]-heads[idx])+x[idx]
    aimed=np.zeros((len(angles),len(V),3))
    neck,head=map(keys.index,('Neck','Head'))
    follows_neck=(idx==neck)|(np.array(parent)[idx]==neck)
    follows_head=idx==head
    for mask,pivot in [(follows_neck&~follows_head,neck),(follows_head,head)]:
        w=weights*mask
        q=np.einsum('ij,ijk->ik',w,v-x[pivot])
        out=q@trans(halves)+x[pivot]*w.sum(1)[:,None]
        if pivot==head:
            anchor=x[neck]*w.sum(1)[:,None]
            out=(out-anchor)@trans(halves)+anchor
        aimed+=out
    aimed+=np.einsum('ij,ijk->ik',weights*~follows_neck,v)
    assert np.max(abs(aimed[24]-skin(x,r)))<1e-4
    return aimed


if __name__=='__main__':
    from strips import render,page
    samples=[]
    checks=[]
    rows=[]
    for role in ('Standing','Walk2'):
        d=np.load(work/(role+'_poses.npz'))
        X,R=d['X'],d['R']
        full_grid=np.linspace(0,len(X)-1,5,endpoint=False).astype(int)
        for i,(x,r) in enumerate(zip(X*1000,R)):
            poses=turns(x,r)
            for u,(yaw,pitch) in enumerate(angles):
                if i not in full_grid and (abs(yaw)!=45 or abs(pitch)!=20):continue
                q=poses[u]
                a=np.array(sorted(face))
                source=poses[24,a]
                test=q[a]
                centered=source-source.mean(0)
                U,S,B=np.linalg.svd(centered.T@(test-test.mean(0)))
                err=np.linalg.norm(centered@U@B-test+test.mean(0),axis=1).max()
                lower=np.array([k for k in hair if V[k,2]<1302])
                travel=np.linalg.norm(q[lower]-poses[24,lower],axis=1).max()
                assert err<.1 and travel<.01
                samples.append(q.astype(np.float32))
                checks.append([role,int(i),yaw,pitch,err,travel])
            if not s6 and not i and role=='Standing':
                for a,pitch in [(0,0),(180,0),(90,20),(90,-20)]:
                    rows.append([render(q,T,a,242,300,655,(0,0,1410),0,True) for q in poses[(np.array(angles)[:,1]==pitch)&(np.abs(np.array(angles)[:,0])!=15)]])
    if s6:
        out=out/'s6'
        work=work/'s6'
    else:
        page('turns',rows,[f'M342   /   view {a}°   /   pitch {p}°   /   yaw −45, −30, 0, 30, 45°' for a,p in [(0,0),(180,0),(90,20),(90,-20)]])
    (out/'turns.json').write_text(json.dumps(checks))
    np.save(work/'Look_skin.npy',np.asarray(samples,np.float32))
