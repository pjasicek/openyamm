"""Bind geometry in millimetres. Chain positions share the station and column layout of the two cloth layers."""
from anatomy import *
import stance
source=dict(np.load(work/'source.npz'))
keys=[]
H={}
axes=[]
parent=[]
def bone(k,p,h,B=I):
    parent.append(-1 if not p else keys.index(p))
    keys.append(k)
    axes.append(B)
    H[k]=np.asarray(h,float)
def parts(*names):return set(np.unique(T[np.isin(tags,names)]))
for k,p,y,z in [('Pelvis',None,5,927),('Spine','Pelvis',0,1063),('Spine1','Spine',0,1170),
                ('Spine2','Spine1',-7,1280),('Neck','Spine2',-19,1149),('Head','Neck',23,1638),
                ('Ponytail','Spine2',57,1425),('Ponytip','Ponytail',71,1398)]:
    bone(k,p,[0,y,z])
# Opposed aim pivots turn the two half rotations into a small lift when looking
# up or down. The animated spine/neck/head transforms still turn about the atlas.
atlas=np.array([0.,-16.,1434.])
sleeve=['Clavicle','UpperArmCap','UpperArm','UpperArmLower','UpperArmMid','UpperArmInner','UpperArmPit','Forearm','Twist','Hand']
for s,side in enumerate(sides):
    a=side+' '
    sign=1-2*s
    start=arm0+s*size
    for j,k in enumerate(sleeve):
        p=[-1,0,1,2,2,1,2,2,7,8][j]
        x,y,z=[[112,-4,1324],[136,-3,1284],[149,-3,1233],[193,-4,1215],[240,0,1164],
               [150,0,1220],[181,0,1189],[287,-13,1107],[357,-39,1025],[422,-70,961]][j]
        bone(a+k,'Spine2' if p<0 else a+sleeve[p],[sign*x,y,z])
    for digit,path in zip(digits,paths[s*5:s*5+5]):
        prev=a+'Hand'
        q=[V[path[i]].mean(0) for i in [0,4,7]]
        for i,k in enumerate(q):
            n=a+digit+str(i+1)
            bone(n,prev,k,swing(I[1],q[min(2,i+1)]-q[max(i-1,0)]))
            prev=n
    bone(a+'Thigh','Pelvis',[sign*93,0,894])
    bone(a+'Calf',a+'Thigh',[sign*105,8,484])
    bone(a+'Foot',a+'Calf',[sign*133,18,84])
    bone(a+'Ribbon','Pelvis',[sign*13,104,1060])
    bone(a+'RibbonEnd',a+'Ribbon',[sign*20,129,1002])
rows=np.array(sections['skirt'])
hem=np.array(sections['hem'])
panel=np.array([sections['apron'],sections['reverse']])
cols=[0,7,13,20,24,28,35,41]
chains={}
for c in cols:
    for label,stations in [('Skirt',[4,7,9,11]),('Apron',[4,7,8])]:
        if label=='Apron' and not 20<=c<=28:continue
        chain=['Pelvis']
        for j in stations:
            k=f'{label}_{c:02d}_{j}'
            bone(k,chain[-1],V[rows[j,c]])
            chain.append(k)
        chains[label,c]=chain
bone('Lining','Pelvis',[0,0,350])
assert len(keys)<=110
axes=np.array(axes)
W=np.zeros((len(V),len(keys)))
def put(i,k,w=1):W[i,keys.index(k)]+=w
def between(i,a,b,t):
    put(i,a,1-t)
    put(i,b,t)
def linear(v,stations):
    n=np.searchsorted(stations,v,side='right')-1
    n=min(len(stations)-2,max(0,n))
    f=np.clip((v-stations[n])/(stations[n+1]-stations[n]),0,1)
    return [(n,1-f),(n+1,f)]
def cloth(i,col,row,label='Skirt'):
    stations=[0,4,7,9,11] if label=='Skirt' else [0,4,7,8]
    for c,u in linear(col,cols+[48]):
        for j,w in linear(row,stations):
            if w*u:put(i,chains[label,cols[c%8]][j],u*w)
for j,r in enumerate(rows):
    for c,i in enumerate(r):
        cloth(i,c,j)
        if j==11:cloth(hem[c],c,j)
        if j<=8 and 20<=c<=28:
            for k in panel[:,j,c-20]:cloth(k,c,j,'Apron')
tail=parts('Ponytail','Tail end')-parts('Tie')
parts_tie=parts('Tie')
legs=parts('Calf','Foot','Shoe','Sole')
liner=parts('Lining')-legs
ribbons=parts('Tails','Tail edge')-parts('Bow','Bow loop')
neck=sections['neck']
collar=parts('Collar','Collar edge')
for i,(x,y,z) in enumerate(V[:arm0]):
    if W[i].any():continue
    a=('L' if x>=0 else 'R')+' '
    if i in parts_tie:put(i,'Head')
    elif i in tail:
        j=(i-min(tail))//16
        h=[.80,.56,.34,.19,.12,.08][j]
        put(i,'Head',h)
        t=ease((1424-z)/51)
        put(i,'Ponytail',(1-h)*(1-t))
        put(i,'Ponytip',(1-h)*t)
    elif i<sections['head']:put(i,'Head')
    elif any(i in r for r in neck):
        j=next(j for j,r in enumerate(neck) if i in r)
        reach=[1.55,1.22,.93,.6][j]
        put(i,'Head',reach/2-.06)
        put(i,'Neck',.12)
        put(i,'Spine2',.94-reach/2)
    elif i in collar:
        fraction=np.interp(z,[1357,1372,1383],[.08,.54,1])
        put(i,'Head',.24*fraction)
        put(i,'Neck',.12*fraction)
        put(i,'Spine2',1-.36*fraction)
    elif i in ribbons:
        between(i,a+'Ribbon',a+'RibbonEnd',ease((1042-z)/78))
    elif i in legs:
        between(i,a+'Foot',a+'Calf',ease((z-140)/170))
    elif i in liner:
        if z>295:
            if abs(x)+abs(y)<90:put(i,'Lining')
            else:
                col=(24+np.arctan2(x/239,-y/172)*24/np.pi)%48
                for c,u in linear(col,cols+[48]):
                    put(i,chains['Skirt',cols[c%8]][3],u*.69)
                put(i,'Lining',.31)
        else:
            col=(24+np.arctan2(x/316,(6-y)/228)*24/np.pi)%48
            cloth(i,col,10.25)
    elif z>1096:
        for j,w in linear(z,[1096,1128,1185,1247]):
            put(i,['Pelvis','Spine','Spine1','Spine2'][j],w)
    else:put(i,'Pelvis')
for s,side in enumerate(sides):
    start=arm0+s*size
    a=side+' '
    fingers=set()
    for digit,path in zip(digits,paths[s*5:s*5+5]):
        chain=[a+'Hand']+[a+digit+str(j+1) for j in range(3)]
        for j,row in enumerate(path[1:],1):
            for i in row:
                fingers.add(i)
                for k,f in linear(j,[0,2,5.5,8]):put(i,chain[k],f)
    for k in range(size):
        i=start+k
        if i in fingers:continue
        j=stance.index(k)
        if j<6:
            d=stance.relief(j,k)
            f=np.clip((k-80)//12,0,3)*.14
            f=max(f,.19 if j==4 else 0)
            put(i,a+sleeve[max(0,j-1)],(1-d)*(1-f))
            support=np.interp(j,[1,2,3,4,5],[0,.06,.37,.69,1])
            put(i,a+sleeve[5],d*(1-f)*(1-support))
            put(i,a+sleeve[6],d*(1-f)*support)
            put(i,a+'Forearm',f)
        else:
            # Keep the twist gradual through the two wide folds above the fitted cuff.
            u=[0,1,2,3.4,4.2,5][min((k-116)//12,5)]
            for b,f in linear(u,[-1.2,1.4,2.9,5]):put(i,a+sleeve[[4,7,8,9][b]],f)
skull=np.array(sorted(set(range(sections['head']))-tail))
assert np.all(W[skull,keys.index('Head')]==1)
assert np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
