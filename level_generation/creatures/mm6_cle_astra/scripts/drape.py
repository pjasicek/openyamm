"""Panel-chain simulation in the pelvis frame. Kinematic collisions drive one-sided spring stops."""
from bind import *
from scipy.ndimage import gaussian_filter1d
def simulate(role,x,r):
    loop=role in ('Standing','Walking','Jog')
    death=role=='Death'
    q=x[:,0]
    base=r[:,0]
    n=len(x)
    tick=fall_time(np.arange(n)) if death else np.arange(n)
    settle=np.clip((tick/max(n-1,1)-.79)/.14,0,1) if death else np.zeros(n)
    lie=np.clip((tick-86)/16,0,1) if death else np.zeros(n)
    lie=lie*lie*(3-2*lie)
    speed={'Walking':1.53,'Jog':3.07}.get(role,0.)
    def pose(k,pos,rotation=None):
        i=keys.index(k)
        x[:,i]=q+mv(base,pos-H['Hips'])
        r[:,i]=base if rotation is None else base@rotation
    def local(ids):
        p=sum((mv(r[:,j],V[ids]-heads[j])+x[:,j])*w[None,:,None] for j,w in zip(idx[ids].T,weights[ids].T))
        return (p-q[:,None])@base+H['Hips']
    def spring(stop,k=225,loss=22):
        # Warm the cyclic solution, then measure a full period without the duplicate end key.
        p=stop[0]
        v=0.
        for repeat in range(5 if loop else 1):
            values=[]
            for a in stop[:-1] if loop else stop:
                v+=(k*(a-p)-loss*v)/60
                b=p+v/60
                v=np.where(a>b,np.maximum(v,0)*.35,v)
                p=np.maximum(a,b)
                values.append(p)
        if loop:values.append(values[0])
        return np.array(values)
    def smooth(a,width=1.35):
        if loop:
            b=gaussian_filter1d(a[:-1],width,axis=0,mode='wrap')
            return np.concatenate([b,b[:1]])
        return gaussian_filter1d(a,width,axis=0,mode='nearest')
    legs=local(np.arange(s['leg'][0][0],min(pairs)))
    def bound(cloud,x0,z0,side=1,bx=90,bz=95):
        dx=np.maximum(abs(cloud[:,:,0]-np.asarray(x0).reshape(-1,1))-bx,0)
        dz=np.maximum(abs(cloud[:,:,2]-z0)-bz,0)
        return (side*cloud[:,:,1]-dx*1.35-dz*.94).max(1)
    # The upper ends tuck under the belt. Each lower rail spans a thigh or the gap between them.
    for side,(name,lanes,levels) in zip([-1,1],chains[:2]):
        for i,col in enumerate(lanes):
            for j,row in enumerate(levels):
                key=f'{name}_{i}_{j}'
                h=H[key]
                z=[952,834,652,406][j]
                edge=abs(i-1)
                radius=[131,130,137,142][j]-edge*[43,48,38,28][j]
                depth=bound(legs,(i-1)*127,z,side,82, [53,99,128,145][j])
                stop=np.maximum(0,depth-radius+[6,21,30,30][j])
                stop*= [0,.63,1,1][j]
                if speed and side>0:
                    # Use the calf at the same height as the hem. Exclude the heel below it.
                    stop=np.maximum(0,bound(legs,(i-1)*127,z,side,58,[40,68,76,67][j])-radius+19)
                    stop*=[0,.58,1,1][j]
                if speed and side<0 and j>=2:
                    # Follow the advancing knee rather than the forward extremity of the lifted toe.
                    depth=bound(legs,(i-1)*127,z,side,68,85 if j==2 else 56)
                    stop=np.maximum(0,depth-radius+(33 if j==2 else 20))
                free=spring(stop,412-j*37,31-j*2)
                d=np.maximum(stop,smooth(free))
                d=np.maximum(d,(i!=1)*[0,6,16,19][j]*(1-settle))
                if side<0 and death:
                    d=np.minimum(d,170+np.clip((q[:,2]-185)*1.3,0,380)-radius-25*edge)
                shift=np.zeros((n,3))
                shift[:,0]=(i-1)*[3,12,23,27][j]
                shift[:,1]=side*d
                shift[:,2]=np.minimum(.18*d,[0,11,45,72][j])
                if death and j>0 and side<0:
                    y,z=[(-132,820),(-138,655),(-148,321)][j-1] if edge else [(-160,819),(-176,642),(-185,300)][j-1]
                    dz=q[:,2]+base[:,2,2]*(z+shift[:,2]-878)+(y+shift[:,1])*base[:,2,1]
                    shift[:,1]+=np.maximum(0,(22-dz)/np.maximum(.3,base[:,2,1]))
                if death and side<0 and j>=2:
                    tuck=np.clip((tick-75)/5,0,1)
                    shift[:,0]+=(i-1)*[0,0,28,54][j]*tuck
                    shift[:,1]-=tuck*([0,0,10,12] if edge else [0,0,9,16])[j]
                if speed and side<0 and j==3:
                    # Fold over the knee. The free edge returns toward vertical below it.
                    pitch=np.clip(d*.0019,0,.49)
                    pose(key,h+shift,Rotation.from_euler('x',pitch).as_matrix())
                else:pose(key,h+shift)
    # Keep neighbouring strips in tension at a bent knee and stop the side edge rolling over.
    for name in ('Front','Back'):
        sign=1 if name=='Back' else -1
        for j in (1,2,3):
            lanes=[keys.index(f'{name}_{i}_{j}') for i in range(3)]
            delta=(x[:,lanes]-q[:,None])@base-(heads[lanes]-H['Hips'])
            d=delta[:,:,1]*sign
            d[:,1]=np.maximum(d[:,1],d.max(1)-[0,14,34,41][j])
            if not death:d[:]=np.maximum(d,d[:,1,None]-[0,18,89,116][j])
            if death and sign==1:
                d-=lie[:,None]*np.array([[0,0,0],[0,0,0],[55,43,59],[98,124,98]])[j]
            delta[:,:,1]=sign*d
            x[:,lanes]=q[:,None]+(heads[lanes]-H['Hips']+delta)@trans(base)
            if name=='Front':
                # The strap just clears the right half of the draped front.
                if j==1:
                    b=d.max(1)
                    for k in range(2):
                        arm=H[f'Tab{k}']
                        pitch=-np.arctan(b/98)
                        a=Rotation.from_euler('x',pitch).as_matrix()
                        dy=np.stack([b*0,-b*.22-2,b*0],1)
                        pivot=H['Tab0']
                        pose(f'Tab{k}',pivot+dy+a@(arm-pivot),a if k else None)
    # Carry the upper cape with the rib cage. The lower lengths trail the turn and the moving heels.
    skirt=local(np.unique(T[np.isin(tags,['Skirt','Lining'])]))
    back=np.concatenate((legs,skirt,local(np.arange(s['neck'][-1][-1]+1,s['leg'][0][0]))),1)
    sleeves=local(np.arange(s['arms'],len(V),3))
    spine=keys.index('Spine')
    turn=trans(base)@r[:,spine]
    anchor=mv(trans(base),x[:,spine]-q)+H['Hips']
    name,lanes,levels=chains[-1]
    for i,col in enumerate(lanes):
        for j,row in enumerate(levels):
            key=f'Cloak_{i}_{j}'
            h=H[key]
            f=[.84,.58,.18,.18][j]
            angle=blend(I,turn,f)
            carried=anchor+turn@(h-H['Spine'])
            pos=f*carried+(1-f)*h
            edge=abs(i-2)==2
            z=[1125,927,615,246][j]
            stop=bound(back,pos[:,0],z,1,[75,87,122,128][j],[103,116,194,163][j])+[36,51,59,68][j]
            if edge:
                stop=np.maximum(stop-76,bound(sleeves,pos[:,0],z,1,92,[117,137,177,150][j])+41)
            motion=pos[:,1]+[3,9,38,66][j]*speed
            target=np.maximum(motion,stop)
            forward=spring(target,255-j*39,24-3*j)
            pos[:,1]=np.maximum(stop,smooth(forward))
            pos[:,0]=smooth(pos[:,0],1.2+j)
            pos[:,2]+=np.minimum(np.maximum(0,pos[:,1]-motion)*.065,23)
            if j>=2:
                pos[:,2]+=np.minimum(np.maximum(0,pos[:,1]-h[1])*.18,98)
            if death:
                if j==1:
                    pos[:,1]=np.maximum(pos[:,1],.48*carried[:,1]+.52*pos[:,1])
                if j:pos[:,2]=np.maximum(pos[:,2],h[2]-44)
                pos[:,1]+=settle*([-105,-142,-155,-156][j] if edge else -19)
                if j>=2:pos[:,2]-=settle*48
                # Avoid the ground as the cloak rotates through the fall.
                world=q+mv(base,pos-H['Hips'])
                pos+=trans(base)[:,:,2]*np.maximum(0,95-world[:,2])[:,None]
            pose(key,pos,angle)
    # Distribute local pressure over each arc. Keep the two turned edges behind the arms.
    for j in range(4):
        ids=[keys.index(f'Cloak_{i}_{j}') for i in range(5)]
        angle=trans(base)@r[:,ids[2]]
        delta=(x[:,ids]-q[:,None])@base-(heads[ids]-H['Hips'])@trans(angle)
        centre=delta[:,1:4].mean(1)
        high=delta[:,:,1].max(1)
        for i in range(5):
            if i in (0,4):
                bias=[27,45,58,66][j]+settle*[71,121,135,140][j]
            else:bias=12
            delta[:,i,1]=np.maximum(delta[:,i,1],high-bias)
            delta[:,i,2]=centre[:,2]
            delta[:,i,0]=centre[:,0]
        if j==0 and death:
            # Follow the shoulder in the buckle, before the seat moves under the torso.
            carry=np.clip((turn[:,1,2]-.16)*2,0,1)
            for i,k in enumerate(ids):
                delta[:,i,1]-=carry*38
                delta[:,i,2]-=carry*8
        if j==1 and death:
            delta[:,:,2]-=np.clip((turn[:,1,2]-.16)*2,0,1)[:,None]*18
        if j==3:
            delta[:,:,0]=lower[:,:,0]
            delta[:,:,1]=np.clip(delta[:,:,1],lower[:,:,1]-26,lower[:,:,1]+100)
            delta[:,:,2]=np.minimum(delta[:,:,2],lower[:,:,2]+46)
        if death:
            # At the knee drop the panel is in tension along the back, all lanes descend together.
            fall=np.clip((turn[:,1,2]-.16)*2,0,1)
            if j==0:
                delta[:,:,1]+=(delta[:,:,1].mean(1)[:,None]-delta[:,:,1])*fall[:,None]
            if j>=2:
                delta[:,:,1]+=(delta[:,:,1].max(1)[:,None]-delta[:,:,1])*fall[:,None]
                delta[:,:,2]-=fall[:,None]*58
            if j==1:
                delta[:,:,1]+=fall[:,None]*112
            # Once prone, drape the hem down around the boots, with a valley between the legs.
            lower=delta.copy()
            delta[:,:,1]-=lie[:,None]*np.array([[0,0,0,0,0],[48,7,9,7,43],
                                                [82.9,16,63,6,82],[87.6,191,389,182,85.9]])[j]
        else:lower=delta
        # Continue the trailing curve through the last two links instead of hinging at knee height.
        if speed:
            delta=delta.copy()
            jog=role=='Jog'
            phase=np.linspace(0,2*np.pi,n)-.38*(j+1)
            trail=([85,247,398,405] if jog else [44,134,221,239])[j]
            delta[:,:,1]=np.minimum(delta[:,:,1],trail)
            delta[:,:,0]+=np.sin(phase[:,None])*[0,4,11,22][j]
            delta[:,:,2]*=.55 if jog else .46
            if jog:delta[:,:,2]+=[3,12,39,73][j]
        if death:
            tension=np.exp(-.5*((tick-84)/3.3)**2)*(1-lie)
            delta=delta.copy()
            delta[:,:,1]+=tension[:,None]*[12,78,-22,-7][j]
        x[:,ids]=q[:,None]+(heads[ids]-H['Hips'])@trans(r[:,ids[2]])+delta@trans(base)
