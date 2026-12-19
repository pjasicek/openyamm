"""Generate frame and half-frame keys. The play rate stays 30 fps in Blender."""
from carry import *
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
heads=np.stack(list(map(H.get,keys)))
def skin(X,R):
    q=np.zeros_like(V,dtype=float)
    for j,w in zip(idx.T,weights.T):
        q+=(X[j]+mv(R[j],V-heads[j]))*w[:,None]
    return q
def measure(role,X,R):
    vals=[]
    for s,side in enumerate(sides):
        js=[keys.index(side+' '+k) for k in ['UpperArm','Forearm','Hand']]
        a,b,c=js
        hand=R[:,c]
        swing=np.rad2deg(mag(log(trans(R[:,b])@hand)))
        turn=np.rad2deg(mag(log(trans(hand[:-1])@hand[1:])))
        vals.extend([round(swing.max()),round(turn.max())])
    print(role,'wrist swing/step L R',vals,flush=True)
def land(role,X,R):
    # die1 kicks the feet into the air. Let the body fall until the shoes, hem or back take
    # the load, sharing the adjustment with the pole arm if the ferrule lands earlier.
    for i,(x,r) in enumerate(zip(X,R)):
        t=1. if role=='Dead' else ease((i/2-34)/8)
        q=skin(x,r)
        floor=q[:,2].min()
        x[:,2]-=floor
        pole=x[11]+(prop-propX)@propR@axes[11].T@r[11].T
        for s,side in enumerate(sides):
            ids=arm0+s*size+21*16
            gap=q[ids:arm0+(s+1)*size,2].min()-floor
            delta=-gap*t
            if s:
                delta=max(delta,-pole[:,2].min())
                # Roll down the fist about the blade's floor contact, still rigid on the shaft.
                pivot=pole[pole[:,2].argmin()]
                pad=q[ids:arm0+(s+1)*size]
                run=pivot[1]-pad[pad[:,2].argmin(),1]
                turn=rot([max(0,gap+delta)*t/max(400,run),0,0])
            for j,k in enumerate(keys):
                if k in ['Xbase','Xmid'] and s:
                    x[j,2]+=delta
                elif  k.startswith(side+' '):
                    if k.split()[1].startswith(('Hand',*digits)):x[j,2]+=delta
                    elif 'Twist' in k:x[j,2]+=int(k[-1])/7*delta
                if s and (k in ('Xbase','Xmid') or (k.startswith('R ') and k.split()[1].startswith(('Hand',*digits)))):
                    x[j]=pivot+turn@(x[j]-pivot)
                    r[j]=turn@r[j]
if __name__=='__main__':
    out=dict(names=list(map(full,keys)),parent=parent,h=heads/1000,basis=axes,weights=W)
    for role in sys.argv[1:] or roles:
        poses=[Pose(role,a,i/2) for i,a in enumerate(source[role])]
        fit=pose_arms(poses)
        X,R=map(np.stack,zip(*(p.result() for p in poses)))
        if role in ['Death','Dead']:land(role,X,R)
        if role=='Dead':
            X[:],R[:]=out['DeathX'][-1]*1000,out['DeathR'][-1]
        assert np.allclose(np.linalg.det(R),1,atol=.00001),[(k,a,b) for k,a,b in zip(keys,np.linalg.det(R).min(0),np.linalg.det(R).max(0)) if a<.99999 or b>1.00001]
        measure(role,X,R)
        out[role+'X']=X/1000
        out[role+'R']=R
        np.save(work/(role+'_skin.npy'),[skin(x,r) for x,r in zip(X,R)])
        np.save(work/(role+'_prop.npy'),[x[11]+(prop-propX)@propR@axes[11].T@r[11].T for x,r in zip(X,R)])
    if sys.argv[1:]:
        data=dict(np.load(work/'motion.npz'))
        data.update(out)
        out=data
    np.savez(work/'motion.npz',**out)
