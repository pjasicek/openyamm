"""Stage 6 drape on the archived 4B mesh and cage."""
from bind import *
src=work/'s5/orig'
data=dict(np.load(src/'motion.npz'))
controls=['Sleeve1','Sleeve2','BellFront','BellSide']

def adjust(x,r,d,s,elbow,wrist,arm,twist):
    flip=np.diag([s,1,1])
    def j(n):return keys.index(d+' '+n)
    sh=x[j('UpperArm')].copy()
    old=x[j('Forearm')].copy()
    hand=x[j('Hand')].copy()
    newsh=sh+[0,37,0] if s==1 else [-172,23,1354]
    x[j('UpperArm')]=newsh
    x[j('XhalfUpperArm')]=newsh
    e=flip@elbow
    w=flip@wrist
    u=swing(old-sh,e-newsh)
    a=swing(hand-old,w-e)
    h=swing(x[j('Middle2')]-hand,flip@arm)
    for k in range(j('UpperArm'),j('BellSide')+1):
        name=keys[k][2:]
        if name in controls:continue
        if name=='UpperArm':r[k]=u@r[k]
        elif name=='XhalfUpperArm':r[k]=blend(I,u,.63)@r[k]
        elif name in ['Bend','XhalfForearm','Return','Round','Forearm','Twist','Inner']:
            r[k]=a@r[k]
            x[k]=e+a@(x[k]-old)
        else:
            r[k]=h@r[k]
            x[k]=w+h@(x[k]-hand)
    mid=unit(w-newsh)
    basis=swing(-Z,mid)@rot(Z,s*twist)
    B=basis@swing(np.array([s*22,0,-55]),-Z)
    r[j('Bend')]=blend(r[j('UpperArm')],B,.52)
    r[j('XhalfForearm')]=B
    x[j('XhalfForearm')]=e-Z*13
    x[j('Bend')]=e
    # Keep inner support coaxial with the forearm.
    k=j('Return')
    seat=swing(-Z,unit(w-e))@rot(Z,s*twist)@swing(np.array([s*9,8,-40]),-Z)
    x[k]+=(r[k]-seat)@(V[side_ids(sec['bell'][9],s)].mean(0)-heads[k])
    r[k]=seat
    for part,l,t in [('Inner',0,.78),('Round',1,.4)]:
        k=j(part)
        b=blend(r[k],seat,t)
        x[k]+=(r[k]-b)@(V[side_ids(range(sec['forearm']+14*l,sec['forearm']+14*l+14),s)].mean(0)-heads[k])
        r[k]=b


def sample(twist=-69):
    x=data['StandingX'][0]*1e3
    r=data['StandingR'][0].copy()
    for d,s in sides:
        e,w=([205,114,1151],[289,223,966]) if s==1 else ([218,94,1167],[315,148,973])
        adjust(x,r,d,s,e,w,[.54,.06 if s==1 else -.12,-1],twist)
    return x,r

cloth=sum(sec['bell'][1:9],[])
def build(e,w,flip):
    s=flip[0,0]
    elbow=flip@(e-w)
    # Guides for the two support rings. The nine vertices of the long edge follow the profiles below.
    inside_x=-44 if s==1 else -9
    positions=[]
    for n,ids in enumerate(sec['bell'][1:9],1):
        a=np.arange(len(ids))*2*pi/len(ids)
        u,v=np.cos(a),np.sin(a)
        # Down the outside, over the lip and back inside to the forearm.
        layer,breadth,sweep,depth,yaw,level=[
            (.42,70,72,190,-96,0),(.82,98,94,334,-110,0),
            (1,98,95,390,-114,0),(1,96,92,387,-114,-5),
            (1,92,88,380,-114,-6),(1,88,84,374,-114,-3),
            (.98,83,79,362,-114,1),(.52,55,55,156,-97,0)][n-1]
        alpha=np.radians(yaw)
        A=np.array([cos(alpha),sin(alpha),0])
        B=np.array([-sin(alpha),cos(alpha),0])
        drop=np.maximum(-v,0)**2.5
        broad=1-.33*drop
        c=elbow*(1-layer)+layer*np.array([-9,-7,-52])+level*Z
        ring=c+np.outer(breadth*u*broad,A)+np.outer(sweep*v,B)
        if n in (1,8):
            back=np.array([inside_x-67,65,0] if n==1 else [inside_x-28,60,0])
            ring+=np.outer(drop,back-c+sweep*B)
        ring[:,2]=c[2]-depth*drop
        if n==8:ring+=np.outer(1-drop,[16,26 if s==1 else 13,0])
        if n==1:ring+=np.outer(1-drop,[11,14 if s==1 else 6,0])
        if n==2:
            ring[11:]=[[47,85,-147],[34,102,-212],[12,123,-283],[-13,127,-346],[-49,120,-395],
                       [-74,102,-349],[-87,73,-278],[-97,28,-196],[-84,-46,-108]]
            if s==-1:ring[11:,0]+=np.array([3,8,15,25,30,30,20,10,5])
        if 3<=n<=7:
            rim=np.array([[7,70,-122],[-9,83,-211],[-23,90,-321],[-32,92,-404],[-44,78,-442],
                     [-55,63,-397],[-59,48,-317],[-60,20,-227],[-62,-23,-140]],float)
            if s==-1:rim[:,0]+=[3,8,15,25,35,30,20,10,5]
            m=(n-3)/4
            inset=np.array([[6,-13,4],[12,-12,8],[15,-14,10],[13,-13,14],[7,-9,24],
                            [9,0,15],[11,4,12],[13,7,9],[13,6,6]])
            ring[11:]=rim+m*inset
        if 2<=n<=7:
            t=max(0,(n-3)/4)
            ring[10]=[27,79,-76] if n==2 else [22-6*t,66-11*t,-66+3*t]
            ring[0]=[-54,-115,-30] if n==2 else [-49+10*t,-90+9*t,-65+4*t]
        if n==1:
            ring[10:16,1]+=[7,15,19,21,15,6]
            ring[9:13,0]+=[3,8,12,10]
        if n==8:ring[12:15,1]+=[-7,-7,4]
        positions.extend(ring)
    return w+np.array(positions)@flip

def preview():
    x,r=sample()
    v=skin(x,r)
    for d,s in sides:
        j=lambda n:keys.index(d+' '+n)
        v[side_ids(cloth,s)]=build(x[j('Forearm')],x[j('Hand')],np.diag([s,1,1]))
    return x,r,v

def setup():
    x,r,v=preview()
    fits={}
    for d,s in sides:
        j=lambda n:keys.index(d+' '+n)
        js=[j(n) for n in controls]
        ids=side_ids(cloth,s)
        hand=j('Hand')
        Q=Rotation.from_euler('xyz',[-35,0,-s*104],degrees=True).as_matrix()
        delta=v[ids]-x[hand]-(V[ids]-heads[hand])@Q.T
        # The four sleeve joints share a rotation. Encode the remaining displacement as
        # barycentric weights so the rest mesh, skin format and painted UVs stay intact.
        simplex=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])*np.ptp(delta,axis=0)*1.6+delta.mean(0)
        A=np.c_[delta,np.ones(len(ids))]@np.linalg.inv(np.c_[simplex,np.ones(4)])
        assert np.min(A)>0
        W[np.ix_(ids,js)]=A
        r[js]=Q
        x[js]=simplex+x[hand]+(heads[js]-heads[hand])@Q.T
        # Project the original motion onto the new weights when the arms lift or fall.
        B=data['weights'][ids][:,js]
        fits[d]=np.linalg.lstsq(A,B,rcond=None)[0]
    idx[:]=np.argsort(-W,axis=1)[:,:4]
    weights[:]=np.take_along_axis(W,idx,axis=1)
    assert np.abs(skin(x,r)-v).max()<.001
    return x,r,fits
idle,rotation,fit=setup()

def solve(k,f):
    x=data[k+'X'][f]*1e3
    r=data[k+'R'][f].copy()
    for d,s in sides:
        def j(n):return keys.index(d+' '+n)
        sh,e,w=j('UpperArm'),j('Forearm'),j('Hand')
        js=[j(n) for n in controls]
        arm=np.arange(sh,j('BellSide')+1)
        if k in ('Standing','Walk2','Walking','Jog'):
            offset=x[sh]-data['StandingX'][0,sh]*1e3
            if k!='Standing':
                offset=x[w]-idle[w]
                offset[0]=s*((347 if k=='Jog' else 325)+.25*(s*x[w,0]-290)-s*idle[w,0])
                offset[1]*=.68
                offset[2]=x[sh,2]-idle[sh,2]+(x[w,2]-idle[w,2]-x[sh,2]+idle[sh,2])*.34
            shoulder=x[sh].copy()
            x[arm]=idle[arm]+offset
            r[arm]=rotation[arm]
            if k!='Standing':
                x[sh]=shoulder
                # Let the folds clear the full skirt during the stride.
                phase=s*sin(2*pi*f/roles[k])
                turn=rot(X,phase*2.7)@rot(Y,-s*4.8)
                x[arm[1:]]=x[w]+(x[arm[1:]]-x[w])@turn.T
                r[arm[1:]]=turn@r[arm[1:]]
                r[j('XhalfUpperArm')]=rotation[j('XhalfUpperArm')]
                upper=x[e]-shoulder
                target=unit(upper)*215
                target[1]=min(target[1],(x[w]-x[e])[1]-48)
                target[2]=-sqrt(215**2-target[1]**2-target[0]**2)
                x[arm[1:]]+=target-upper
                x[j('XhalfUpperArm')]=shoulder
                turn=swing(idle[e]-idle[sh],target)
                for n,t in [('UpperArm',1),('XhalfUpperArm',.5),('Bend',.48),('XhalfForearm',.24)]:
                    r[j(n)]=blend(I,turn,t)@r[j(n)]
            continue
        end=roles[k]
        amount=0 if k=='Dead' else 1-ease(min(f,end-f if k!='Death' else end)/4)
        if k=='Fidget':
            key=round(np.interp(f,[0,4,11,26,66,80,87,91],[0,0,7,26,66,84,91,91]))
            if s==-1 and f<=45:key=round(np.interp(f,[0,4,23,45],[0,0,19,45]))
            if f<=4 or f>=87:
                # Reuse the two preparatory keys that roll the cuffs away from the palms.
                key=min(2,4-min(f,91-f))
                amount=1-ease(min(f,91-f)/2)
                x[arm]=data['DeathX'][key,arm]*1000
                r[arm]=data['DeathR'][key,arm]
            else:
                x[arm]=data[k+'X'][key,arm]*1000
                r[arm]=data[k+'R'][key,arm]
        x[js]=fit[d]@(x[js]-mv(r[js],heads[js]))+mv(r[js],heads[js])
        if amount:
            palm=np.arange(w+1,j('Twist'))
            # Interpolate finger hinges in each parent frame.
            rel=trans(r[parent[palm]])@r[palm]
            rel0=trans(rotation[parent[palm]])@rotation[palm]
            off=mv(trans(r[parent[palm]]),x[palm]-x[parent[palm]])
            off0=mv(trans(rotation[parent[palm]]),idle[palm]-idle[parent[palm]])
            x[arm]+=amount*(idle[arm]-x[arm])
            for i in arm:r[i]=blend(r[i],rotation[i],amount)
            for l,i in enumerate(palm):
                x[i]=x[parent[i]]+r[parent[i]]@((1-amount)*off[l]+amount*off0[l])
                r[i]=r[parent[i]]@blend(rel[l],rel0[l],amount)
            axis=unit(x[w]-x[e])
            r[j('Twist')]=swing(r[j('Twist')]@unit(heads[w]-heads[e]),axis)@r[j('Twist')]
            strength=4*amount*(1-amount)
            angle=(25 if f>20 else 22) if k=='Hit' else 9
            turn=rot(Y,-s*strength*angle)@rot(X,strength*(18 if k!='Hit' else -14 if f>20 else 0))
            lower=np.array([i for i in arm if i not in (sh,j('Bend'),j('XhalfUpperArm'),j('XhalfForearm'))])
            x[lower]=x[e]+(x[lower]-x[e])@turn.T
            r[lower]=turn@r[lower]
        # Ease the edge off the thumb as the palm turns in.
        if k=='Fidget' and s<0 and min(f,91-f)==2:x[js]-=8*Y
        if k=='Fidget' and s>0 and f in (5,6):x[js]+=[8,-8,8]
        if k=='Hit' and s<0 and f==2:x[js]-=16*Y
    return x,r

if __name__=='__main__':
    assert stage6 and np.array_equal(V,np.load(src/'surface.npz')['v'])
    outdata=dict(data,weights=W)
    for k in roles:
        samples=[solve(k,f) for f in range(roles[k]+1)]
        outdata[k+'X']=np.stack([x for x,r in samples])/1000
        outdata[k+'R']=np.stack([r for x,r in samples])
    np.savez(work/'motion.npz',**outdata)
