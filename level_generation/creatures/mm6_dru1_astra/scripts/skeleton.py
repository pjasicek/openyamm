"""Anatomical bind and first-pass weights from the sculpt rings. All coordinates in metres."""
from review import V,T,G,w,unit,hood_first,hood_last
import numpy as np
import json

section=json.loads((w/'sections.json').read_text())
paths=json.loads((w/'rings.json').read_text())
coat=np.array(section['Cloak'])
panel=np.array(section['Panel'])
digits=['Thumb','Index','Middle','Ring','Pinky']
hands=[('L',1,'Left'),('R',-1,'Right')]
heads={}
parents={}
def bone(k,p,h):
    assert k not in heads and (p is None or p in heads)
    heads[k]=np.array(h,dtype=float)
    parents[k]=p
    return k

def palm(side):
    h=unit(np.array([.394,-.22,-.9]))
    return h*[side,1,1],-unit(np.cross(h,[.33,.92,.06]))*[side,1,1]

pel=bone('B_Pelvis',None,[0,0,.936])
sp=bone('B_Spine',pel,[0,.005,1.055])
mid=bone('B_Spine1',sp,[0,.009,1.157])
ch=bone('B_Spine2',mid,[0,.01,1.245])
neck=bone('B_Neck',ch,[0,0,1.392])
head=bone('B_Head',neck,[0,-.01,1.466])
for i,(l,s,side) in enumerate(hands):
    prefix='B_'+l+'_'
    clav=bone(prefix+'Clavicle',ch,[s*.04,0,1.33])
    a=bone(prefix+'UpperArm',clav,[s*.15,.006,1.322])
    b=bone(prefix+'Forearm',a,V[section['arms'][i][12]].mean(0))
    c=bone(prefix+'Hand',b,[s*.346,.007,.947])
    for u,v in [(a,b),(b,c)]:bone(u+'Twist',u,(heads[u]+heads[v])/2)
    down,normal=palm(s)
    bone('Socket_Palm_'+side,c,heads[c]+.057*down+.037*normal)
    for name,path in zip(digits,paths[i*5:i*5+5]):
        p=c
        for n,r in enumerate([1,3,6]):
            p=bone(prefix+name+str(n+1),p,V[path[r]].mean(0))
    thigh=bone(prefix+'Thigh',pel,[s*.077,0,.936])
    shin=bone(prefix+'Calf',thigh,[s*.094,-.004,.551])
    foot=bone(prefix+'Foot',shin,[s*.115,.023,.129])
    bone(prefix+'Toe0',foot,[s*.115,-.082,.028])
    # Runtime aiming turns neck and head separately. Keep the lengths on the chest.
    p=neck
    for j,k in enumerate([10,13,16]):
        if j==1:p=ch
        p=bone(prefix+'Hair'+str(j),p,V[section['waves'][1-i][k]].mean(0))
columns=[0,3,6,8,9,11,12,14,17,20]
for n,col in enumerate(columns):
    p=ch
    for j,k in enumerate([4,6,8,9]):
        p=bone(f'B_Cloak_{n}_{j}',p,V[coat[:,k,col]].mean(0))
p=pel
for j,row in enumerate([0,2,3,5]):
    p=bone(f'B_Panel_{j}',p,V[panel[:,row]].mean((0,1)))
# Preserve the lead-approved bind, including the cloth rest frames.
approved=np.load(w/'s2/motion.npz')
for name in heads:heads[name]=approved['H'][approved['names'].tolist().index(name)]
names=list(heads)
H=np.stack(list(heads.values()))
par=np.array([names.index(p) if p else -1 for p in parents.values()])
assert len(names)==108
W=np.zeros((len(V),len(names)))
def bind(ids,*pairs):
    W[ids]=0
    for key,weight in pairs:W[ids,names.index(key)]+=weight
def blend(ids,a,b,t):
    t=np.clip(t,0,1)
    bind(ids,(a,1-t),(b,t))
def part(*tags):return np.unique(T[np.isin(G,tags)])
def between(t,knots):
    i=np.clip(np.searchsorted(knots,t)-1,0,len(knots)-2)
    return i,np.clip((t-knots[i])/(knots[i+1]-knots[i]),0,1)
x,y,z=V.T
for i,height in enumerate(z):
    j,r=between(height,[1.09,1.136,1.194,1.287,1.416,1.452])
    blend(i,names[j],names[j+1],r)
bind(slice(0,section['head']),(head,1))
bind(np.unique(np.ravel(section['belt'])),(pel,1))
bind(part('Belt','Scroll'),(pel,1))
gold=part('Gold','Armlet')
bind(gold[(abs(x[gold])<.135)&(z[gold]<1.16)],(pel,1))
bind(gold[z[gold]>1.31],(ch,1))
for i,(l,s,side) in enumerate(hands):
    k='B_'+l+'_'
    legs=part('Leg','Boot','Cuff','Sole','Heel','Stud','Bodice','Leather edge')
    legs=legs[(s*x[legs]>0)&(z[legs]<1.015)]
    for v in legs:
        if z[v]>.72:blend(v,pel,k+'Thigh',min((1.015-z[v])/.156,1)*np.clip(abs(x[v])/.048,0,1))
        elif z[v]>.29:blend(v,k+'Thigh',k+'Calf',(.631-z[v])/.169)
        else:blend(v,k+'Calf',k+'Foot',(.206-z[v])/.062)
    foot=part('Sole','Boot')
    foot=foot[(s*x[foot]>0)&(y[foot]<-.067)]
    blend(foot,k+'Foot',k+'Toe0',(-y[foot]-.067)/.04)
    arm=part('Arm','Hand','Nail','Gold','Armlet','Bracer')
    arm=arm[s*x[arm]>.135]
    for v in arm:
        j,r=between(-z[v],[-1.30,-1.198,-1.157,-1.121,-1.048,-.963,-.936])
        chain=['UpperArm','UpperArmTwist','UpperArmTwist','Forearm','ForearmTwist','ForearmTwist','Hand']
        blend(v,k+chain[j],k+chain[j+1],r)
    for j,r in enumerate(section['arms'][i][:5]):
        f=[.06,.22,.53,.78,.96][j]
        bind(r,(ch,(1-f)**2),(k+'Clavicle',(1-f)*f),(k+'UpperArm',f))
    for name,path in zip(digits,paths[i*5:i*5+5]):
        for n,row in enumerate(path):
            j,r=between(n,[-.2,1.3,3.8,6.6])
            blend(row,k+('Hand' if not j else name+str(j)),k+name+str(j+1),r)
    hair=section['waves'][1-i]
    for j,row in enumerate(hair):
        a,b=between(j,[9,11,14,17])
        chain=[head]+[k+'Hair'+str(h) for h in range(3)]
        blend(row,chain[a],chain[a+1],b)
    ids=np.unique(np.concatenate(hair))
    bind(ids[z[ids]>=1.451],(head,1))
    for j,v in enumerate(section['returns'][1-i]):
        blend(v,ch,k+'Clavicle',[0,.12,.5,.75,.75,.73][j])
# Hood tail can shear over the collar. Keep the entire opening above the chin rigid.
ids=np.arange(hood_first,hood_last+1)
blend(ids,ch,head,np.clip((z[ids]-1.359)/.092,0,1)**1.85)
for j in range(coat.shape[1]):
    for col in range(21):
        ids=coat[:,j,col]
        if j<4:
            blend(ids,ch,'B_'+('L' if col>10 else 'R')+'_Clavicle',np.clip((abs(x[ids])-.07)/.13,0,.75))
            continue
        a,b=between(col,columns)
        u,v=between(j,[4,6,8,9])
        bind(ids,*[(f'B_Cloak_{c}_{r}',f*g) for c,f in [(a,1-b),(a+1,b)] for r,g in [(u,1-v),(u+1,v)]])
for j in range(panel.shape[1]):
    a,r=between(j,[0,2,3,5])
    blend(np.unique(panel[:,j]),'B_Panel_'+str(a),'B_Panel_'+str(a+1),r)
assert (W>=-1e-8).all() and np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
assert np.all(W[:section['head'],names.index(head)]==1)
assert np.all(W[np.ravel(section['belt']),names.index(pel)]==1)
