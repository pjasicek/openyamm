"""Stage 8. Rigid steel attached to a fraction of the current humeral swing."""
from joint import *
from motion import timekeys
from capture import clips, ease
prior=work/'s7'
out=work/'s8'
z=dict(np.load(prior/'motion.npz'))
assert np.array_equal(T,z['tri'])
V=z['v'].copy()
names=z['names'].tolist()
parents=z['parent'].tolist()
heads=z['h']*1000
W=z['weights']
plates=np.arange(4975,5223).reshape(2,124)
cx=names.index(chest)
rest_key=75
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)

def pose(k):
    X=z[k+'X']*1000
    R=z[k+'R'].copy()
    if k not in clips:return X,R
    d=np.load(out/(k+'_fit.npz'))
    X[:,:-2]=d['X']
    R[:,:-2]=d['R']
    # Let the bracer turn around the forearm during the cast. This distributes
    # pronation between cuff and wrist without moving either end of the forearm.
    if k=='Attack':
        pivot=X[:,names.index('B_R_Forearm')].copy()
        axis=X[:,names.index('B_R_Hand')]-pivot
        turn=np.array([-24*ease((i-39)/7)*ease((61-i)/8) for i in range(len(X))])
        D=Rotation.from_rotvec(axis*(np.radians(turn)/mag(axis))[:,None]).as_matrix()
        for bone in ('B_R_ForearmTwist','B_R_Sleeve7'):
            j=names.index(bone)
            X[:,j]=pivot+mv(D,X[:,j]-pivot)+axis*(turn/(6*mag(axis)))[:,None]
            R[:,j]=D@R[:,j]
    for s,b in enumerate(sides):
        j=names.index(b+'Plate')
        sign=1-2*s
        # The rotation magnitude is a fixed share of the upper arm's chest-relative turn.
        arm=names.index(b+'UpperArm')
        base=z['StandingR'][0,cx].T@z['StandingR'][0,arm]
        rel=trans(R[:,cx])@R[:,arm]@base.T
        angle=Rotation.from_matrix(rel).magnitude()
        direction=mv(rel,np.array([sign*.38,0,-.925]))
        turn=np.column_stack([direction[:,1]*.1,-sign*(direction[:,2]+.925),
                              sign*direction[:,1]*.65])
        turn=turn/np.maximum(mag(turn)[:,None],1e-10)
        mat=Rotation.from_rotvec(turn*angle[:,None]*.215).as_matrix()
        pin=np.array([sign*170,6,1435])
        goal=pin+np.array([sign*4,6,5])+np.column_stack([sign*4*angle,direction[:,1]*-4,3*angle])
        R[:,j]=R[:,cx]@mat
        X[:,j]=X[:,cx]+mv(R[:,cx],goal-heads[cx]+mv(mat,heads[j]-pin))
    return X,R

def seat(k,frames):
    from ease_mail import fit
    X,R=pose(k)
    X,R=X[frames],R[frames]
    for s,b in enumerate(sides):
        for start in range(0,len(X),12):
            fit(V,T,W,names,heads,X[start:start+12],R[start:start+12],s,b,sides_data[s],True)
    return X,R

def skin(X,R):
    q=np.zeros((len(X),len(V),3))
    for j,f in zip(idx.T,weights.T):
        ids=np.where(f>0)[0]
        h=j[ids]
        q[:,ids]+=(X[:,h]+mv(R[:,h],V[ids]-heads[h]))*f[ids,None]
    return np.concatenate([q]+[X[:,names.index(b),None]+ref[b]@trans(R[:,names.index(b)]) for b in props],axis=1)

def solve_clip(k):
    X,R=seat(k,slice(None))
    if k=='Attack':
        # The tabard spans pelvis to lower spine. Give its front seam room
        # to fold as the fighter bends, leaving the planted hips and chest fixed.
        d=X[:,names.index('B_Neck')]-X[:,names.index('B_Pelvis')]
        X[:,names.index('B_Spine1'),2]+=42*np.maximum(0,np.arctan2(-d[:,1],d[:,2]))
    if k in ('Attack','Fidget'):
        # Standing has already passed through both mail solves.
        X[0]=z['StandingX'][0]*1000
        R[0]=z['StandingR'][0]
    X[-1],R[-1]=X[0],R[0]
    return X,R

def save(only):
    from shutil import copyfile
    data=z.copy()
    from multiprocessing import get_context
    jobs=list(only or clips)
    with get_context('fork').Pool(4) as pool:
        result=pool.map(solve_clip,jobs)
    for k,(X,R) in zip(jobs,result):
        q=skin(X,R)
        data[k+'X']=X/1000
        data[k+'R']=R
        np.save(out/(k+'_skin.npy'),q)
    if only:
        np.savez(out/'test.npz',**data)
        return
    np.savez(out/'motion.npz',**data)
    for k in set(roles)-set(clips):
        copyfile(prior/(k+'_skin.npy'),out/(k+'_skin.npy'))
    for file in ('bound.npz','head_uv.npz','body_uv.npz'):
        copyfile(prior/file,out/file)
if __name__=='__main__':
    import sys
    save(sys.argv[1:])
