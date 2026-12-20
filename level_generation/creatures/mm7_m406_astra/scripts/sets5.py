"""Region budgets on the packed M406, following m414_sets. Distances are mm."""
from fit import P,W,T,tags,s,np,json
D=W/'s5'
out=P/'review/s5'
a=np.load(D/'mesh_in.npz')
v=a['verts']*1000
assert np.array_equal(a['faces'],T)
head=a['head']
m=a['W']
def part(names):return np.isin(tags,names.split())
def touches(ids):return np.isin(T,ids).any(1)
def verts(mask):return np.unique(T[mask])
def posed(role):return np.load(W/f's4/{role}_actual.npy',mmap_mode='r')
face=part('Face Lid Brow Beard Lip Eye Iris Pupil Lash Nostril')
hand=m[:,[i for i,n in enumerate(a['names']) if n.split()[-1].rstrip('123') in ('Hand','Thumb','Index','Middle','Ring','Pinky')]].sum(1)>.5
assert hand.sum()>700
fist=touches(s['hands'])|hand[T].any(1)
z=v[T,2]
x=v[T,0]
# The body is a single closed surface. Keep both sides of each material transition.
cloth=part('Dye Tabard Panel Blue Lining')
outer=part('Panel Blue')
inner=part('Lining')
lining=np.full(len(v),-1)
seams=[]
root=[]
for panel in s['panels']:
    root.extend(panel[0][0]+panel[0][1])
    for b,c in panel:
        lining[b]=c
    for b,c in panel[1:]:
        assert np.array_equal(m[b],m[c])
        assert np.ptp(v[b]-v[c],axis=0).max()<.001
        seams.extend([b[0],b[-1],c[0],c[-1]])
    seams.extend(sum(panel[-1],[]))
assert (lining[T[outer]]>=0).all()
def make():
    # Compute masks against the actual 4c texels, including triangles under the lash margin.
    from texels import sample
    from PIL import Image
    ids,_,valid=sample('head',1024)
    changed=np.any(np.array(Image.open(P/'textures/s4c/m406_head_basecolor.png'))!=
                   np.array(Image.open(P/'textures/s4b/m406_head_basecolor.png')),2)
    eye=np.isin(np.arange(len(T)),np.load(W/'head_uv.npz')['which'][ids[valid&changed]])
    lanes=z+.57*x
    stripe=part('Dye')&np.any((lanes.min(1)[:,None]<=np.array([1054,1086,1102,1134,1150,1182]))&
                               (lanes.max(1)[:,None]>=np.array([1054,1086,1102,1134,1150,1182])),1)
    split=cloth&(x.min(1)<1)&(x.max(1)>-1)
    knee=[i for leg in s['legs'] for row,indices in leg.items() if 660<=int(row)<=729 for i in indices]
    floor=np.zeros(len(v),bool)
    for role in ('Death','Dead'):
        h=posed(role)[:,:,2]
        floor|=(h<.01*1000+np.maximum(0,h.min(1,keepdims=True))).any(0)
    locks=dict(eyes=eye|part('Eye Iris Pupil Lid Lash'),mouth=part('Lip Nostril'),hands=fist,
               dye=split|stripe,edges=part('Binding')|touches(s['holes'])|touches(s['bound']),
               waist=part('Belt Buckle')|((outer|inner)&touches(root)),knee=touches(knee)|part('Gold KneeMail'),
               helmet=head&part('Rim Band Crest Rivet'),sole=(z.min(1)<=60)|part('Sole'),
               floor=floor[T].any(1))
    keep=np.logical_or.reduce(list(locks.values()))
    # Exclude the lining from the QEM. Rebuild it from the outer triangulation in ladder5.
    by_inner={tuple(sorted(f)):i for i,f in zip(np.flatnonzero(inner),T[inner])}
    ii=np.array([by_inner[tuple(sorted(f))] for f in lining[T[outer]]])
    keep[outer]|=keep[ii]
    keep[ii]=keep[outer]
    region=np.full(len(T),'plate',dtype='U14')
    region[abs(x).mean(1)>285]='armour'
    region[part('Arm')]='arms'
    region[z.mean(1)<150]='boots'
    region[part('Gusset')&(z.mean(1)>680)&(abs(x).mean(1)<245)]='hips'
    region[part('Mail Tabard Dye Binding')]='shirt'
    region[head]='coif'
    region[head&part('Crest Rim Band Dome Rivet')]='helmet'
    region[face]='face'
    region[part('Belt Buckle')]='belt'
    region[part('Gold KneeMail')|touches(knee)]='knees'
    region[outer|inner|(part('Binding')&(z.mean(1)<1000))]='panels'
    region[fist]='hands'
    assert face.sum()==2092 and np.all(keep[touches(seams)&~(outer|inner)])
    names,groups=np.unique(region,return_inverse=True)
    print('Locked',keep.sum(),{k:int(q.sum()) for k,q in locks.items()})
    for i,r in enumerate(names):
        select=groups==i
        free=select&~keep
        movable=np.setdiff1d(verts(free),verts(~free))
        print(i,r,select.sum(),free.sum(),'movable',len(movable))
    print('min topology',len(T)-2*len(np.setdiff1d(verts(~keep),verts(keep))))
    # For the two stress tests keep the named points and rows themselves.
    # Nearer rungs also keep their complete first ring of neighbouring faces.
    exact=part('Glove Knuckle Gold KneeMail Sole Belt Buckle Binding')|locks['helmet']|locks['dye']|locks['eyes']|locks['mouth']
    required=np.r_[verts(exact),np.array(s['hands']).flatten(),knee,root,seams,np.array(s['holes']).flatten()]
    pins=hand|np.isin(np.arange(len(v)),required)|floor|(v[:,2]<=60)
    np.savez(D/'sets.npz',pins=pins,exact=exact,region=region,keep=keep,lining=lining,seams=seams,floor=floor,hand=hand,**{k+'Mask':q for k,q in locks.items()})
    np.save(D/'groups_5.npy',groups)
    np.save(D/'keep_5.npy',keep)
if __name__=='__main__':make()
