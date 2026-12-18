"""Reproduce ActorModelAim.h and ModelInstance.cpp on all seven actions."""
from motion import *
m=np.load(work/'motion.npz')
def aim(X,R,yaw,pitch,apply=skin):
    share=blend(I,rot([0,0,np.deg2rad(yaw)])@rot([-np.deg2rad(pitch),0,0]),.5)
    X,R=X.copy(),R.copy()
    for label in ('Neck','Head'):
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
    if 's4c' in sys.argv:review=P/'review/s4c'
    limits=[(-60,0),(60,0),(0,35),(0,-35),(-60,35),(-60,-35),(60,35),(60,-35)]
    # A common rigid transform bounds *all* pairwise distance errors by
    # twice the largest residual, including after storage at float32 precision.
    marks=json.loads((work/'mesh.json').read_text())['landmark_vertices']
    nose,root=[marks[k] for k in ('nose','root')]
    errors=[]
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
                elapsed=i/60+(roles['Death']/30 if role=='Dead' else 0)
                u=np.exp(-np.floor(elapsed*15)/15/.18) if falling else 1.
                command=rz(np.radians(yaw*u))@rx(np.radians(-pitch*u))
                posed=aim(x,r,yaw*u,pitch*u).astype('f')
                base=(V[skull]-V[root])@r[5].T@command.T
                bound=2*mag(posed[skull]-posed[root]-base).max()
                direction=command@r[5]@(V[nose]-V[root])
                angle=np.rad2deg(np.arccos(np.clip(unit(direction)@unit(posed[nose].astype(float)-posed[root]),-1,1)))
                errors.append([bound,angle])
                data.append(posed)
                samples.append([role,float(i/2),yaw*u,pitch*u])
    assert len(samples)==8*(35+len(m['DeathX'])+len(m['DeadX'])) and len(extremes)==80
    bound,angle=np.max(errors,axis=0)
    assert bound<.1 and angle<2,(bound,angle)
    print('Rigid head',len(skull),bound,angle,flush=True)
    np.save(work/'Look_skin.npy',np.array(data,dtype='f'))
    np.save(work/'Forced_skin.npy',np.array(stress,dtype='f'))
    (review/'look.json').write_text(json.dumps(dict(head_vertices=len(skull),max_pairwise_error_bound_mm=bound,max_direction_error_deg=angle,engine=samples,forced_after_death=extremes),indent=2))
