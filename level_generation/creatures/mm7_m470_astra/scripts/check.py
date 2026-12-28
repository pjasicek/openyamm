"""Front-face skin contacts and support, using actual GLB vertices and joint matrices."""
from posed import *
import shape
from numpy.linalg import norm
from collections import defaultdict

# The plain writer preserves section order inside each material.
order=np.load(W/'order.npy') if 'images' in g.j else np.concatenate([np.unique(shape.tri[A(shape.materials)==k]) for k in shape.clay])
assert np.allclose(V,shape.verts[order]/1000)
part=A(shape.labels)[order]
def select(*items): return np.isin(part,items)
head=select('Skull','Ear','EarFold','Concha','Teeth','Grin','Socket','Orbit','Cheek','Eyes','Nose')
mane=select('Mane')
torso=select('Chest','Suit','Bib','Stud','Lacing','Hem')
arms={s:select(s+'Arm',s+'Cuff',s+'CuffRings',s+'CuffTabs') for s in 'RL'}
hands={s:select(s+'Palm',s+'Digits',s+'Claws') for s in 'RL'}
legs={s:select(s+'Leg',s+'Rings',s+'Heel',s+'Foot',s+'Toes',s+'Toenails',s+'Tabs',s+'HeelHem') for s in 'RL'}
pairs={}
for s,o in ['RL','LR']:
    pairs[s+' hand']=hands[s],torso|head|mane|arms[o]|hands[o]|legs[o]|legs[s]|select(s+'Arm')
    pairs[s+' cuff']=select(s+'Cuff',s+'CuffRings',s+'CuffTabs'),torso|head|mane|arms[o]|legs[s]|legs[o]
    shoulder=shape.joints['B_'+s+'_UpperArm']
    along=unit(shape.joints['B_'+s+'_Forearm']-shoulder)
    upper=select(s+'Arm')&(((V*1000-shoulder)@along)>90)
    pairs[s+' arm']=upper,torso|head|mane
    pairs[s+' talons']=select(s+'Claws'),arms[s]
    for digit in range(5):
        digit_mask=np.char.startswith(dom,'B_'+s+'_Finger'+str(digit))
        pairs[s+str(digit)]=select(s+'Claws')&digit_mask,hands[s]&~digit_mask
pairs['mane']=mane,select('Ear','EarFold','Concha','Bib','RArm','LArm','Stud','Lacing','Suit')|(select('Chest')&(V[:,1]<1.42))
pairs['look']=head,select('RArm','LArm','Bib','Suit')|hands['L']|hands['R']|arms['L']|arms['R']
edges=fast.edges(F)
length=norm(V[edges[:,1]]-V[edges[:,0]],axis=1)
assert length.min()>1e-6
prepared={}
for label,(ma,mb) in pairs.items():
    for mask in ma,mb:
        if id(mask) in prepared: continue
        f=F[mask[F].all(1)]
        prepared[id(mask)]=(f,fast.edges(f),np.flatnonzero(mask))
def crop(x,f,lo,hi):
    pts=x[f]
    return f[~(((pts<lo).all(1))|((pts>hi).all(1))).any(1)]
def options(yaw,pitch):
    return [(0,0)]+[(s*yaw,t*pitch) for s in (1,-1) for t in (1,-1)]

def collision(x,mask,target):
    # Cull disjoint triangles before the exact edge tests in both directions.
    a,e,ix=prepared[id(mask)]
    b,other,iy=prepared[id(target)]
    assert len(ix) and len(iy)
    lo,hi=x[ix].min(0),x[ix].max(0)
    if ((x[iy].min(0)>hi)|(x[iy].max(0)<lo)).any(): return None
    cut=crop(x,b,lo,hi)
    if not len(cut): return None
    if not fast.pierce(x,e,x,cut).any() and not fast.pierce(x,crop(x,other,lo,hi),x,a).any(): return None
    d,h=fast.nearest(x[ix],x,b,.12)
    i=np.argmin(np.where((h>=0)&(d>-.04),d,1.))
    return (float(max(0,-d[i]*1000)),str(part[ix[i]]),str(part[b[h[i],0]]))

def check():
    yaw,pitch=35,15
    with (OUT/'contacts.tsv').open('w') as log,(OUT/'support.tsv').open('w') as feet:
        print('Clip frame yaw pitch pair depth_mm part obstacle',file=log)
        print('clip frame low_mm pelvis_mm head_mm Rheel Lheel Rhand Lhand back hips mane Rupper Lupper Rbracer Lbracer',file=feet)
        for role in roles:
            t,w=g.world(role)
            count=len(t)*2-1
            q=channels(g,role,np.linspace(0,1,count),linear=True)
            worst=defaultdict(list)
            stretch=[]
            floor=[]
            for i in range(count):
                x=skin(q,i)
                stretch.append(norm(x[edges[:,1]]-x[edges[:,0]],axis=1)/length)
                floor.append(1000*x[:,1].min())
                if not i%2:
                    vals=[1000*x[m,1].min() for m in (select('RHeel'),select('LHeel'),hands['R'],hands['L'],select('Chest'),select('Suit'),mane,select('RArm'),select('LArm'),select('RCuff'),select('LCuff'))]
                    print(role,i//2,*(round(k,2) for k in [floor[-1],q['B_Pelvis'][i,1,3]*1000,q['B_Head'][i,1,3]*1000,*vals]),file=feet)
                for a,b in options(yaw,pitch) if role not in ('Dead','Death') and i%2==0 else [(0,0)]:
                    v=skin(q,i,a,b) if a else x
                    for label,(ma,mb) in pairs.items():
                        if a and label not in ('mane','look'):continue
                        c=collision(v,ma,mb)
                        if c:
                            worst[label].append((round(c[0],2),i/2,a,b,*c[1:]))
                            print(role,i/2,a,b,label,*c,file=log)
            print(role,len(t),'floor',np.round([min(floor),max(floor)],1),'contacts',
                  {k:(len(z),max(z)) for k,z in worst.items()})
            for label,mask in [('arm',arms['L']|arms['R']),('hand',hands['L']|hands['R']),('mane',mane)]:
                ratio=A(stretch)[:,mask[edges[:,0]]]
                print(label,np.round(np.percentile(ratio,[99,100]),2),np.argmax(ratio)//ratio.shape[1]/2,end=' ')
            print('end support',np.round(vals,2),flush=True)
if __name__=='__main__': check()
