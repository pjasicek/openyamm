"""Bind skeleton shared by the fitted MPFB skin, trim and clip solver."""
from common import *
joints={}
parents={}

def joint(b,p,parent=None):
    assert b not in joints
    joints[b]=A(p,float)
    parents[b]=parent
    return joints[b]

def blend(a,b,t):
    t=np.clip(t,0.,1.)
    return {a:1-t,b:t}


pel=joint('B_Pelvis',(0,923,0))
for name,p,parent in [('Spine',(0,996,0),'Pelvis'),('Spine1',(0,1110,0),'Spine'),
                      ('Spine2',(0,1255,0),'Spine1'),('Neck',(0,1427,8),'Spine2'),
                      ('Head',(0,1513,42),'Neck')]:
    joint('B_'+name,p,'B_'+parent)
H='B_Head'
def trunk(p):
    y=p[1]
    for a,b,start,end in [('Pelvis','Spine',963,1060),('Spine','Spine1',1060,1165),
                          ('Spine1','Spine2',1165,1280),('Spine2','Neck',1400,1470),
                          ('Neck','Head',1470,1520)]:
        if y<=end: return blend('B_'+a,'B_'+b,(y-start)/(end-start))
    return H


for side,s in SIDES:
    a='B_'+side+'_'
    joint(a+'Thigh',(s*81,923,0),'B_Pelvis')
    joint(a+'Calf',(s*117,503,24),a+'Thigh')
    foot=joint(a+'Foot',(s*176,82,0),a+'Calf')
    joint(a+'Toe0',foot+[0,-57,94],a+'Foot')
    joint(a+'Clavicle',(s*58,1376,0),'B_Spine2')
    joint(a+'UpperArm',(s*174,1367,0),a+'Clavicle')
    joint(a+'Forearm',(s*339,1166,-94),a+'UpperArm')
    w=joint(a+'Hand',(s*367,941,4),a+'Forearm')
    for i in range(5):
        name=a+'Finger'+str(i)
        thumb=i==0
        base=w+([-s*11,-20,26] if thumb else [s*7,-[0,77,81,76,68][i],(2.5-i)*28])
        d=unit(A([-s*.91,-.16,.5])) if thumb else -Y
        length=[.9,1,1.08,1,.84][i]
        joint(name,base,a+'Hand')
        joint(name+'1',base+51*d*length,name)
        joint(name+'2',base+94*d*length,name+'1')
    last='B_Spine2'
    for i,(x,y,z) in enumerate([(31,1580,-83),(36,1488,-100),(30,1390,-125)]):
        lastname=f'Hair{s}_{i}'
        joint(lastname,(s*x,y,z),last)
        last=lastname
joint('EarRest',(78,1560,36),H)
joint('HairPress',(0,1740,-130),H)
names=list(joints)
rest=A(list(joints.values()))
parent=A([names.index(parents[k]) if parents[k] else -1 for k in names])
