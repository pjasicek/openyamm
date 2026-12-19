"""Reproduce ActorModelAim.h and ModelInstance.cpp on all ten actions."""
from motion import *
m=np.load(work/'motion.npz')
def aim(X,R,yaw,pitch,apply=skin):
    share=blend(I,rot([0,0,np.deg2rad(yaw)])@rot([-np.deg2rad(pitch),0,0]),.5)
    X,R=X.copy(),R.copy()
    for label in (prefix+'Neck',prefix+'Head'):
        j=keys.index(label)
        point=X[j].copy()
        children=set()
        for i,k in enumerate(keys):
            if i==j or parent[i] in children:
                children.add(i)
                R[i]=share@R[i]
                X[i]=point+share@(X[i]-point)
        assert not any('Arm' in keys[i] for i in children)
    return apply(X,R)
if __name__=='__main__':
    limits=[(-60,0),(60,0),(0,35),(0,-35),(-60,35),(-60,-35),(60,35),(60,-35)]
    data=[]
    samples=[]
    stress=[]
    extremes=[]
    for role in roles:
        size=len(m[role+'X'])
        checkpoints=np.unique(np.linspace(0,size-1,7).round().astype(int))
        falling=role in ('Death','Dead')
        for i in range(size) if falling else checkpoints:
            for yaw,pitch in limits:
                x=m[role+'X'][i]*1000
                r=m[role+'R'][i]
                if falling and i in checkpoints:
                    extremes.append([role,float(i/2),yaw,pitch])
                    stress.append(aim(x,r,yaw,pitch))
                # WorldFxSystem::updateActorLook. No new targets once dying. Allow
                # a full far-LOD look interval before each exponential update.
                elapsed=i/60+(roles['Death']/60 if role=='Dead' else 0)
                u=np.exp(-np.floor(elapsed*15)/15/.18) if falling else 1.
                data.append(aim(x,r,yaw*u,pitch*u))
                samples.append([role,float(i/2),yaw*u,pitch*u])
    print('Look samples',len(samples),len(extremes))
    for group in ('Look','Forced'):
        order=samples if group=='Look' else extremes
        np.save(work/(group+'_stick.npy'),np.array([np.load(work/(k+'_stick.npy'),mmap_mode='r')[int(f*2)] for k,f,*_ in order]))
    np.save(work/'Look_skin.npy',np.array(data,dtype='f'))
    np.save(work/'Forced_skin.npy',np.array(stress,dtype='f'))
    (review/'look.json').write_text(json.dumps(dict(engine=samples,forced_after_death=extremes),indent=2))
