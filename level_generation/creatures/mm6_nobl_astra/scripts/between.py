from motion import *
def half(t,x,r):
    tr=np.empty((2*len(t)-1,))
    tr[::2]=t
    tr[1::2]=(t[1:]+t[:-1])/2
    xp,rp=np.empty((len(tr),*x.shape[1:])),np.empty((len(tr),*r.shape[1:]))
    xp[::2],rp[::2]=x,r
    for i,p in enumerate(parent):
        y=x[:,i] if p<0 else mv(trans(r[:,p]),x[:,i]-x[:,p])
        m=r[:,i] if p<0 else trans(r[:,p])@r[:,i]
        a=(y[1:]+y[:-1])/2
        q=blend(m[:-1],m[1:],.5)
        xp[1::2,i]=a if p<0 else xp[1::2,p]+mv(rp[1::2,p],a)
        rp[1::2,i]=q if p<0 else rp[1::2,p]@q
    return tr,xp,rp
def wrist(x,r,part):
    a,e,w,i,m,p=[x[:,ids[part+n]] for n in ('UpperArm','Forearm','Hand','Index1','Middle1','Pinky1')]
    fore,hand=unit(w-e),unit(m-w)
    across=unit(i-p)
    normal=unit(np.cross(across,hand))*(1 if part=='R ' else -1)
    return np.column_stack((angle(e-a,w-e),np.degrees(np.arcsin(dot(fore,normal))),np.degrees(np.arcsin(dot(fore,across))),angle(mv(r[:,ids[part+'Cuff']],where[part+'Hand']-where[part+'Forearm']),fore)))
if __name__=='__main__':
    a=np.load(W/'Attack.npz')
    t,x,r=half(a['t'],a['x'],a['r'])
    for p in ['R ','L ']:
        u=wrist(x,r,p)
        print(p,u.min(0).round(),u.max(0).round(),u[:,2].round().astype(int))
        if p=='R ':
            for j in range(32,54,2):
                v=[x[j,ids[p+k]] for k in ('UpperArm','Forearm','Hand')]
                print(j//2,*np.round(unit(np.diff(v,axis=0))@r[j,ids['Spine3']],2))
