"""Apply the equal quaternion shares used by ActorModelAim after sampling the action."""
from performance import *
def family(j):
    return [j]+[d for m,c in enumerate(parent) if c==j for d in family(m)]
groups=[family(j) for j in (neck,head)]
def aim(x,q,role,i,yaw,pitch):
    x=x.copy();q=q.copy()
    elapsed=(i+(roles['Death'] if role=='Dead' else 0))/60
    fade=np.exp(-np.floor(elapsed*15)/15/.18) if role in ('Death','Dead') else 1.
    share=blend(I,turn(x=-pitch*fade,z=yaw*fade),.5)
    for ids in groups:
        pivot=x[ids[0]]
        x[ids]=(x[ids]-pivot)@share.T+pivot
        q[ids]=share@q[ids]
    return x,q
def limits(y,p):return [(a,b) for a in (-y,0,y) for b in (-p,0,p) if a or b]
if __name__=='__main__':
    step=int(sys.argv[1])
    for spec in sys.argv[2:]:
        a,b=map(int,spec.split('_'))
        grid=limits(a,b)
        spacing=1 if spec=='40_16' else abs(step)
        frames=[(r,i,y,p) for r in roles for i in range(0,roles[r]+1,spacing) for y,p in grid]
        if step<0:
            # One full traversal on every clip, including removal of look during Death.
            frames.extend((r,i,a*np.sin(i*2*np.pi/n),b*np.sin(i*4*np.pi/n+.72))
                          for r,n in roles.items() for i in range(n+1))
        name='Look'+spec
        (work/(name+'.json')).write_text(json.dumps(frames))
        def alloc(k,n):return np.lib.format.open_memmap(work/(name+'_'+k+'.npy'),mode='w+',dtype='f',shape=(len(frames),n,3))
        v=alloc('skin',len(V));staffmesh=alloc('stick',len(wood))
        previous=None
        for nframe,(r,i,y,p) in enumerate(frames):
            if previous!=r:
                d=np.load(work/(r+'.npz'))
                X,R=d['x'],d['r']
                base=np.load(work/(r+'_skin.npy'),mmap_mode='r')
                stick=np.load(work/(r+'_stick.npy'),mmap_mode='r')
                previous=r
            x,q=aim(X[i],R[i],r,i,y,p)
            v[nframe]=base[i]
            # Only the neck and its descendants change.
            m=sec['neck'][-1][-1]+1
            g=idx[:m]
            matrices=(q[g]*weights[:m,:,None,None]).sum(1)
            v[nframe,:m]=(matrices@V[:m,:,None])[:,:,0]+W[:m]@(x-(q@heads[:,:,None])[:,:,0])
            staffmesh[nframe]=stick[i]
        print(name,len(frames),flush=True)
