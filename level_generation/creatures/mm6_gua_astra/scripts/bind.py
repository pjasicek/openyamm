"""MM9 bind frames. Allocate influences by garment first, with continuous transitions at shared loops."""
from anatomy import *
source=np.load(work/'source.npz')
keys=source['core'].tolist()
parent=list(source['parent'])
# Engine look is propagated to every descendant. Preserve the clavicle world transforms
# while keeping the arms and Xbase out of the Neck subtree.
for side in sides:parent[keys.index(side+' Clavicle')]=keys.index('Spine2')
axes=list(Rotation.from_matrix(source['axes']).as_matrix())
rest=source['rest']
H=dict(zip(keys,rest[:,:,3].copy()))
X0=source['Standing'][0,keys.index('Xbase')]
propR=Rotation.from_matrix(steel.T@X0[:,:3]).as_matrix()
propX=steel.T@(X0[:,3]-butt)
H.update({'Pelvis':[0,20,925],'Spine':[0,18,1034],'Spine1':[0,14,1131],'Spine2':[0,17,1335],
          'Neck':[0,15,1555],'Head':[0,10,1624]})
def bone(name,p,h,R=I):
    parent.append(keys.index(p))
    keys.append(name)
    H[name]=h
    axes.append(R)
curl=dict(np.load(work/'curl.npz'))
for s,side in enumerate(sides):
    sign=1-2*s
    a=side+' '
    for part,x,y,z in [('Thigh',100,15,920),('Calf',142,25,520),('Foot',184,48,100),('Toe0',217,-65,30),
                       ('Clavicle',98,21,1470),('UpperArm',185,21,1442),('Forearm',346,62,1215),('Hand',487,21,1038)]:
        H[a+part]=np.array([sign*x,y,z])
    for part in ['Thigh','Calf','UpperArm','Forearm']:
        bone(a+part+'_H',a+part,H[a+part])
    for z in [694,624,560,469,418,350]:
        bone(a+'Knee'+str(z),a+'Calf',[sign*(142+(520-z)*.105),25+(520-z)*.035,z])
    for letter,x,y in [('F',85,-96),('S',185,14),('B',85,134)]:
        name='Skirt_'+letter+side
        bone(name,'Pelvis',[sign*x,y,951])
        bone(name+'2',name,[sign*x,y,866])
    for i in [0,1,2]:
        bone(a+'UpperArmCap'+str(i),a+'UpperArm',V[arm0+s*size+i*16:arm0+s*size+(i+1)*16].mean(0))
    bone(a+'UpperArmCuff',a+'UpperArm',[sign*314,58,1250])
    for j in range(1,7):
        bone(a+'Twist'+str(j),a+'Forearm',mix(H[a+'Forearm'],H[a+'Hand'],j/7))
    for digit in digits:
        prev=a+'Hand'
        q=V[curl[side+digit+'rows']].mean(1)
        for i,k in enumerate(q):
            n=a+digit+str(i+1)
            bone(n,prev,k,swing(I[1],q[min(2,i+1)]-q[max(i-1,0)]))
            prev=n
    if s:
        B=hands[1]@np.array([[0,0,-1],[-1,0,0],[0,-1,0]])@steel
        H['Xbase']=H['R Hand']+hands[1]@handle+B@(propX-[0,0,950])
        H['Xmid']=H['Xbase']+B@propR@axes[11].T@(rest[12,:,3]-rest[11,:,3])
for side in sides:bone('Skirt_Centre'+side,'Skirt_F'+side,[0,-132,820])
bone('Skirt_Seat','Pelvis',[0,156,815])
H={k:np.array(x,float) for k,x in H.items()}
W=np.zeros((len(V),len(keys)))
def put(i,k,w=1):W[i,keys.index(k)]+=w
def between(i,a,b,t):
    put(i,a,1-t)
    put(i,b,t)
def parts(*names):return set(np.unique(T[np.isin(tags,names)]))
head=parts('Crest','Dome','Rivet','Nasal','Rim','Face','Eye','Lash','Iris','Limbus','Pupil','Window')
belt=parts('Belt','Brass')
collar=parts('Coif','Coif trim')
skirt=parts('Skirt','Binding')
for i,(x,y,z) in enumerate(V[:arm0].astype(float)):
    side='L' if x>=0 else 'R'
    a=side+' '
    if i in head:put(i,'Head')
    elif i in belt:put(i,'Pelvis')
    elif i in collar:
        u=np.clip((z-1530)/136,0,1)*2
        if u<1:between(i,'Spine2','Neck',u)
        else:between(i,'Neck','Head',u-1)
    elif z>1100:
        u=ease((z-1170)/157)
        between(i,'Pelvis','Spine2',u)
    elif i in skirt or z>793 or (abs(x)<1 and z>750):
        # Same panel velocities on the turned hem and upper trouser seam.
        t=np.clip((951-z)/160,0,1)
        lr=np.clip(.5+x/270,0,1)
        fb='F' if y<10 else 'B'
        side_w=ease((abs(x)-138)/40)
        if i in skirt and y>73 and z<951 and abs(x)<125:
            bias=.97*ease((125-abs(x))/100)*min(lr,1-lr)*2
            put(i,'Skirt_Seat',t*bias)
            put(i,'Pelvis',1-t)
            for sd,w in [('L',lr),('R',1-lr)]:put(i,'Skirt_B'+sd+'2',t*(w-.5*bias))
            continue
        if y<-29 and z<896 and abs(x)<150:
            # At the fork, gravity can draw the two tips of the skirt into the
            # hollow between the thighs independently of the trouser panel below.
            bias=.475*ease((150-abs(x))/126)*ease((896-z)/81)*ease((-y-29)/53)
            put(i,'Skirt_Centre'+side,t*bias)
            put(i,'Pelvis',1-t)
            for sd,w in [('L',lr),('R',1-lr)]:put(i,'Skirt_F'+sd+'2',t*(w-(bias if sd==side else 0)))
            continue
        for letter,u in [('S',side_w),(fb,1-side_w)]:
            for sd,w in [('L',lr),('R',1-lr)]:
                k='Skirt_'+letter+sd
                if t<.45:
                    put(i,'Pelvis',w*u*(1-t/.45))
                    put(i,k,w*u*t/.45)
                else:
                    put(i,k,w*u*(1-t)/.55)
                    put(i,k+'2',w*u*(t-.45)/.55)
    elif z>350:
        zs=[350,418,469,520,560,624,694,767]
        js=[a+('Calf_H' if h==520 else 'Thigh_H' if h==767 else 'Knee'+str(h)) for h in zs]
        u=np.interp(z,zs,np.arange(len(zs)))
        k=min(int(u),len(js)-2)
        if z>740 and abs(x)<75:
            # At the fork ease the first loop into both thigh motions.
            share=.48*ease((75-abs(x))/70)
            put(i,'R Thigh_H' if x>0 else 'L Thigh_H',share)
            put(i,js[k],(1-share)*(1+k-u))
            put(i,js[k+1],(1-share)*(u-k))
        else:between(i,js[k],js[k+1],u-k)
    else:between(i,a+'Foot',a+'Calf',ease((z-107)/134))
for s,side in enumerate(sides):
    a=side+' '
    start=arm0+s*size
    for i in range(start,start+size):
        j=(i-start)//16
        cap=a+'UpperArmCap'
        if j in (0,1,2,11,12):
            u=[0,1,2][j] if j<3 else j-10.5
            k=(i-start)%16
            u=mix(u,.65+.52*(u-.65),np.clip((5-abs(k-7.0))/2,0,1))
            if u<1:between(i,cap+'0',cap+'1',u)
            else:between(i,cap+'1',cap+'2',u-1)
        elif j<=4:
            bias=np.clip((5-abs((i-start)%16-7))/2,0,1)
            between(i,a+'UpperArm_H',cap+'2',.225*bias)
        elif j==5:put(i,a+'UpperArm_H')
        elif j<=10:put(i,a+'UpperArmCuff')
        elif j==13:between(i,a+'UpperArmCuff',a+'Forearm_H',.5)
        elif j==14:put(i,a+'Forearm_H')
        elif j<=20:put(i,a+'Twist'+str(j-14))
        else:put(i,a+'Hand')
    for digit in digits:
        k=side+digit
        ids=curl[k+'ids']
        W[ids]=0
        for b,w in zip(['Hand',digit+'1',digit+'2',digit+'3'],curl[k+'w'].T):put(ids,a+b,w)
for i,j in nails:W[i]=W[j]
assert np.min(W)>-1e-8 and np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
assert len(keys)<=110
if __name__=='__main__':print(len(keys),[k for k,w in zip(keys,W.T) if not w.any()])
