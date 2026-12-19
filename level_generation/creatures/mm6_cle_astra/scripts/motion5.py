"""Layer arm actions on the accepted spine, legs, head and cloth tracks."""
from poses import *
folder=work/'s5'
old=np.load(folder/'motion.npz')
bind=np.load(work/'bound4.npz')
V[:]=bind['v']*1000/scale
assert np.allclose(old['weights'],W)
changed=[i for i,k in enumerate(keys) if k.startswith(('Staff','Socket_')) or
         k.startswith(tuple(side+n for side in sides for n in ['Arm','Shoulder','Elbow','ForeArm','Twist','Hand','Mantle',*digits]))]
def build(role):
    n=roles[role]+1
    x,r=old[role+'X']*1000/scale,old[role+'R']
    for i in range(n):
        X,R=body(role,i) if role!='Dead' else body('Death',roles['Death'])
        x[i,changed]=X[changed]
        r[i,changed]=R[changed]
    v=np.stack([skin(a,b) for a,b in zip(x,r)])*scale
    h=keys.index('Staff')
    staff=(pole@trans(r[:,h])+x[:,h,None])*scale
    np.save(folder/(role+'_combined.npy'),np.concatenate([v,staff],1).astype('f'))
    np.savez(folder/(role+'.npz'),x=x,r=r)
    return x,r,v,staff

def look():
    stand=np.load(folder/'Standing.npz')
    x,r=stand['x'],stand['r']
    poses=[]
    for j in range(0,240,15):
        for yaw in (-60,0,60):
            for pitch in (-35,0,35):
                a,b=body('Standing',j,(yaw,pitch))
                a[6:],b[6:]=x[j,6:],r[j,6:]
                i=keys.index('Staff')
                poses.append(np.vstack([skin(a,b),pole@b[i].T+a[i]])*scale)
    np.save(folder/'Look_combined.npy',np.array(poses,'f'))

if __name__=='__main__':
    for role in sys.argv[1:] or roles:
        if role=='Look':look()
        else:build(role)
        print(role,flush=True)
    if not sys.argv[1:]:look()
