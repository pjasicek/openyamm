"""Anatomical bind and deform groups for the seven civilian actions."""
from anatomy import *
source=dict(np.load(work/'source.npz'))
keys=source['core'].tolist()
parent=[-1,0,1,2,3,4,3,6,7,8,0,10,11,12,3,14,15,16,0,18,19,20]
rest=source['rest']
axes=list(Rotation.from_matrix(rest[:,:,:3]).as_matrix())
H={'Pelvis':[0,10,940],'Spine':[0,8,1060],'Spine1':[0,9,1190],'Spine2':[0,12,1330],
   'Neck':[0,-19,1532],'Head':[0,-25,1545]}
def bone(name,p,h,R=I):
    parent.append(keys.index(p))
    keys.append(name)
    H[name]=h
    axes.append(R)
for s,side in enumerate(sides):
    sign=1-2*s
    a=side+' '
    for part,x,y,z in [('Thigh',99,14,921),('Calf',130,17,516),('Foot',162,52,96),('Toe0',196,-80,24),
                       ('Clavicle',89,17,1386),('UpperArm',201,23,1371),('Forearm',340,28,1190),('Hand',470,-73,1021)]:
        H[a+part]=np.array([sign*x,y,z])
    for part in ['Calf','UpperArm','Forearm']:
        bone(a+part+'_H',a+part,H[a+part])
    bone(a+'Shin',a+'Calf',[sign*148,37,258])
    for z in [624,560,469,418,350]:
        bone(a+'Knee'+str(z),a+'Calf',[sign*(130+(520-z)*.08),17+(520-z)*.06,z])
    for letter,x,y in [('F',85,-96),('S',185,14),('B',85,134)]:
        name='Skirt_'+letter+side
        bone(name,'Pelvis',[sign*x,y,951])
        bone(name+'2',name,[sign*x,y,866])
    for i in [0,1,2]:
        bone(a+'UpperArmCap'+str(i),a+'UpperArm',V[arm0+s*size+i*16:arm0+s*size+(i+1)*16].mean(0))
    bone(a+'UpperArmCuff',a+'UpperArm',[sign*308,34,1226])
    for j in range(1,7):
        bone(a+'Twist'+str(j),a+'Forearm',mix(H[a+'Forearm'],H[a+'Hand'],j/7))
    for digit,path in zip(digits,paths[s*5:s*5+5]):
        prev=a+'Hand'
        q=V[[path[i] for i in [0,4,7]]].mean(1)
        for i,k in enumerate(q):
            n=a+digit+str(i+1)
            bone(n,prev,k,swing(I[1],q[min(2,i+1)]-q[max(i-1,0)]))
            prev=n
for side in sides:bone('Skirt_Centre'+side,'Skirt_F'+side,[0,-132,820])
bone('Skirt_Seat','Pelvis',[0,156,815])
H={k:np.array(x,float) for k,x in H.items()}
W=np.zeros((len(V),len(keys)))
def put(i,k,w=1):W[i,keys.index(k)]+=w
def between(i,a,b,t):
    put(i,a,1-t)
    put(i,b,t)
def parts(*names):return set(np.unique(T[np.isin(tags,names)]))
belt=parts('Belt','Brass')
skirt=parts('Skirt','Binding','Wool')
from head_turn import influences
turn=influences()
for i,(x,y,z) in enumerate(V[:arm0].astype(float)):
    side='L' if x>=0 else 'R'
    a=side+' '
    if i in belt:put(i,'Pelvis')
    elif turn[i].any():
        W[i,3:6]=turn[i]
    elif z>1100:
        u=np.interp(z,[1110,1170,1230,1300],[0,1,2,3])
        chain=['Pelvis','Spine','Spine1','Spine2']
        k=min(int(u),2)
        between(i,chain[k],chain[k+1],u-k)
    elif i in skirt or z>700:
        # Keep the seam and the first full trouser loop in the same shearing section.
        t=np.clip((951-z)/167,0,1)
        lr=np.clip(.5+x/302,0,1)
        fb='F' if y<10 else 'B'
        side_w=ease((abs(x)-151)/38)
        for letter,u in [('S',side_w),(fb,1-side_w)]:
            for sd,w in [('L',lr),('R',1-lr)]:
                k='Skirt_'+letter+sd
                if t<.45:
                    put(i,'Pelvis',w*u*(1-t/.45))
                    put(i,k,w*u*t/.45)
                else:
                    put(i,k,w*u*(1-t)/.55)
                    put(i,k+'2',w*u*(t-.45)/.55)
        if abs(x)<125 and z<780 and abs(y)>55:
            w=.43*ease((125-abs(x))/100)*ease((abs(y)-55)/35)
            W[i]*=1-w
            put(i,'Skirt_Seat' if y>0 else 'Skirt_Centre'+side,w)
    elif z>350:
        zs=[350,418,469,520,560,624]
        js=[a+('Calf_H' if h==520 else 'Knee'+str(h)) for h in zs]
        u=np.interp(z,zs,np.arange(len(zs)))
        k=min(int(u),len(js)-2)
        assert z<=zs[-1]
        between(i,js[k],js[k+1],u-k)
    elif z>=258:between(i,a+'Shin',a+'Knee350',(z-258)/92)
    else:between(i,a+'Foot',a+'Shin',ease((z-107)/141))
for s,side in enumerate(sides):
    a=side+' '
    start=arm0+s*size
    for i in range(start,start+size):
        j=(i-start)//16
        cap=a+'UpperArmCap'
        if j<=2:put(i,cap+str(j))
        elif j==10:between(i,cap+'0',cap+'1',.44)
        elif j<=5:put(i,a+'UpperArm_H')
        elif j<=9:between(i,a+'UpperArm_H',a+'UpperArmCuff',(j-5)/4)
        elif j<=12:between(i,a+'UpperArmCuff',a+'Forearm_H',.62 if j==11 else 1.)
        elif j<=18:put(i,a+'Twist'+str(j-12))
        else:put(i,a+'Hand')
    for digit,path in zip(digits,paths[s*5:s*5+5]):
        chain=[a+'Hand']+[a+digit+str(j) for j in (1,2,3)]
        for j,row in enumerate(path):
            if digit!='Thumb' and j==0:continue
            u=np.interp(j,[0,1,3,4,5,6,7,8],[.35,.86,1,1.52,2,2,2.52,3])
            k=min(int(u),2)
            W[row]=0
            between(row,chain[k],chain[k+1],u-k)
for i,j in nails:W[i]=W[j]
assert np.min(W)>-1e-8 and np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
assert len(keys)<=110 and W[:,len(source['core']):].any(axis=0).all()
if __name__=='__main__':print(len(keys),[k for k,w in zip(keys,W.T) if not w.any()])
