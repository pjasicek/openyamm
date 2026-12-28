"""Half-key interpolation, true triangle overlaps, nearest contact, floor. Run in Blender."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from mathutils.bvhtree import BVHTree
import mesh
from mesh import *
class Mid(G):
    def acc(self,k):
        x=super().acc(k).astype(float)
        y=np.empty((2*len(x)-1,x.shape[1]))
        y[::2]=x
        if x.shape[1]==4:
            assert ((x[:-1]*x[1:]).sum(1)>0).all()
            y[1::2]=unit(x[:-1]+x[1:])
        else:y[1::2]=.5*(x[:-1]+x[1:])
        return y
mesh.reader=Mid('',E/'mm7_m438.glb')
groups={}
def add(name,mask):
    idx=np.where(mask)[0]
    remap=np.full(len(parts),-1)
    remap[idx]=np.arange(len(idx))
    groups[name]=(idx,remap[tri[mask[tri].all(1)]].tolist())
def pick(st):return np.isin(parts,st.split('|'))
add('trunk',pick('Torso|Ribs|Lesions|Seat|Rope|Knot|L trouser|R trouser|Shins|Knee|Tear|Shreds|Ankle|L foot|R foot|L heel|R heel|L toes|R toes'))
add('head',pick('Skull|Teeth|Eye|Orbit|Nasal|Band|Cheek|Mouth|Ears|Bare bone'))
add('club',np.arange(len(parts))>=n)
add('grip',pick('Thumb|Palm|Digit1|Digit2|Digit3|Digit4'))
for k in 'Palm Thumb Digit1 Digit2 Digit3 Digit4'.split():add(k,parts==k)
add('stump',pick('Stump|Stump splinters'))
add('ribs',pick('Ribs'))
for side in 'LR':
    add(side,parts==side+' arm')
    B=ib[bone.index('B_'+side+'_UpperArm')]
    local=a['POSITION']@B[:3,:3].T+B[:3,3]
    add(side+'mid',np.r_[(parts[:n]==side+' arm')&(local[:,1]<-.09),np.zeros(len(parts)-n,bool)])
    add(side+'low',np.r_[(parts[:n]==side+' arm')&(a['POSITION'][:,1]<1.19),np.zeros(len(parts)-n,bool)])
pairs='club:trunk club:head club:L club:R club:stump grip:trunk grip:head stump:trunk stump:head Llow:trunk Rlow:trunk L:head R:head R:ribs Lmid:trunk Rmid:trunk'.split()
def test(label):
    t,m=frames(label)
    print(label,len(t),'samples, signed nearest (mm) at frame, overlaps by frame',file=report)
    logs={k:[] for k in pairs+['club:grip']}
    floors=[];pads=[]
    for i in range(len(t)):
        v=pose(label,i)[0]*1000
        floors.append((v[:n,2].min(),v[n:,2].min()))
        cache={}
        def get(k):
            if k not in cache:
                ids,F=groups[k]
                cache[k]=BVHTree.FromPolygons(v[ids].tolist(),F,all_triangles=True)
            return cache[k]
        def depth(src,dst,ids=None):
            tree=get(dst)
            closest=1e6
            for p in v[groups[src][0] if ids is None else ids]:
                hit,norm,_,dist=tree.find_nearest(p)
                sign=1 if (p-hit)@norm>0 else -1
                closest=min(closest,sign*dist)
            return closest
        for key in logs:
            x,y=key.split(':')
            overlap=get(x).overlap(get(y))
            if overlap:
                ix=np.unique([groups[x][1][j] for j,_ in overlap])
                logs[key].append((i/2,depth(x,y,groups[x][0][ix]),len(overlap)))
        if label!='Dead' and (label!='Death' or i<=16):
            pads.append([depth(k,'club') for k in 'Palm Thumb Digit1 Digit2 Digit3 Digit4'.split()])
    print('floor mm body/club',np.min(floors,0).round(3),'at',np.argmin(floors,0)/2,file=report)
    if pads:print('Palm Thumb Digit1..4 mm',np.min(pads,0).round(3),np.max(pads,0).round(3),file=report)
    for k,data in logs.items():
        if data:
            u=min(data,key=lambda d:d[1])
            print(k,len(data),'deepest',round(u[1],3),'at',u[0], 'frames',','.join(str(d[0]) for d in data[:16]),file=report)
    report.flush();print(label,len(t),flush=True)
with (D/'contacts.txt').open('w') as report:
    print('Pairs tested',*pairs,'club:grip. Only overlapping pairs listed. Depth is an estimate on intersecting shells.',file=report)
    for label in (['Death','Attack','Standing','Fidget','Hit'] if 'limited' in sys.argv else labels):test(label)
