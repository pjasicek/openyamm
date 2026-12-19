from poses import *
from drape import simulate

def motion(role):
    if role=='Look':
        a,b=motion('Standing')
        sample=[(j,yaw,pitch) for j in range(0,240,15) for yaw in (-60,0,60) for pitch in (-35,0,35)]
        x,r=map(np.array,zip(*[body('Standing',j,(yaw,pitch)) for j,yaw,pitch in sample]))
        for f,(j,_,_) in enumerate(sample):
            x[f,6:],r[f,6:]=a[j,6:],b[j,6:]
        return x,r
    x,r=map(np.array,zip(*[body(role,j) for j in range(roles[role]+1)]))
    simulate(role,x,r)
    if role in ('Attack','Cast','Hit','Fidget','Death'):
        home=standing
        for f in range(6):
            w=ease(f/6)
            for k in ([f] if role=='Death' else [f,-f-1]):
                start=keys.index('Front_0_0')
                x[k,start:]=mix(home[0][start:],x[k,start:],w)
                r[k,start:]=blend(home[1][start:],r[k,start:],w)
    return x,r

def store(role,x,r,archive):
    archive[role+'X']=x*scale/1000
    archive[role+'R']=r
    v=np.stack([skin(a,b) for a,b in zip(x,r)])*scale
    i=keys.index('Staff')
    staff=(pole@trans(r[:,i])+x[:,i,None])*scale
    combined=np.concatenate([v,staff],1)
    np.save(work/(role+'_skin.npy'),v.astype('f'))
    np.save(work/(role+'_combined.npy'),combined.astype('f'))
    print(role,'floor',np.round([v[:,:,2].min(),v[:,:,2].min(1).max(),staff[:,:,2].min()],1),
          'lengths',np.rint(np.percentile(np.linalg.norm(x[:,keys.index('LeftHand')]-x[:,keys.index('LeftElbow')],axis=1),[0,100])),flush=True)

if __name__=='__main__':
    np.save(work/'bind_tri.npy',T)
    data=dict(names=keys,parent=parent,h=heads*scale/1000,basis=axes,weights=W,v=V*scale/1000)
    if sys.argv[1:]:standing=[a[0] for a in motion('Standing')]
    for role in sys.argv[1:] or list(roles):
        if role=='Dead':
            x=np.tile(data['DeathX'][-1]/scale*1000,(3,1,1))
            r=np.tile(data['DeathR'][-1],(3,1,1,1))
        else:x,r=motion(role)
        if role=='Standing':standing=x[0],r[0]
        store(role,x,r,data)
    if not sys.argv[1:]:
        np.savez(work/'motion.npz',**data)
