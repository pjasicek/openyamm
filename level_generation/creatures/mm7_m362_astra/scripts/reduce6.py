"""Endpoint collapses on the welded rest surface. Keep original GLB corners on each side of a seam."""
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from reduction_uv_audit import accessor, read_glb

P=Path(__file__).resolve().parents[1]
work=P/'work'
stage=work/'s6'
out=P/'review/s6'
source=work/'before_s6/mm7_m362.glb'
export=P/'export/mm7_m362_s6.glb'
data=np.load(work/'surface.npz')
V,T,tags=data['v'].astype(float),data['tri'],data['tags']
groups={
    'Face':'Face Eye Iris Limbus Pupil Lip Brow Lash Ear',
    'Hair':'Hair',
    'Hand':'Hand Nail',
    'Hardware':'Belt Brass Lace',
    'Sleeve':'Sleeve Roll Stripe Cuff',
    'Shirt':'Shirt Collar Binding Tunic Skirt Lining Facing',
    'Boot':'Boot Turn Shoe Sole',
    'Sword':'Steel Leather Hanger',
    'Leg':'Neck Trousers'
}
region=np.select([np.isin(tags,g.split()) for g in groups.values()],np.arange(len(groups)),-1)
assert min(region)>=0
target=np.array([2860,1080,854,640,834,756,560,434,584])
def dot(x,y):return np.einsum('ij,ij->i',x,y)
def length(x):return np.sqrt(dot(x,x))
def area(uv):
    a,b,c=uv.transpose(1,0,2)
    return (b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])

def load():
    g,b=read_glb(source)
    parts=g['meshes'][0]['primitives']
    lookup={tuple(sorted(f)):k for k,f in enumerate(T)}
    tri=[]; uv=[]; src=[]; original=[]
    for part in parts:
        pos=accessor(g,b,part['attributes']['POSITION'])[:,[0,2,1]]*[1000,-1000,1000]
        err,index=cKDTree(V).query(pos)
        assert err.max()<.0002
        t=accessor(g,b,part['indices']).astype(int).reshape(-1,3)
        original.extend(lookup[tuple(sorted(face))] for face in index[t])
        tri.append(t+sum(map(len,src)))
        src.append(index)
        uv.append(accessor(g,b,part['attributes']['TEXCOORD_0']).astype(float))
    assert sorted(original)==list(range(len(T)))
    return np.vstack(tri),np.concatenate(src),np.vstack(uv),np.array(original),len(src[0])

def closed(t):
    e=np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]))
    assert len(np.unique(e,axis=0))==len(e)
    assert np.all(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2)
    tris,cnt=np.unique(np.sort(t,axis=1),axis=0,return_counts=True)
    assert cnt.max()==1,tris[cnt>1]

def protection():
    hold=np.zeros(len(V),bool)
    def lock(*names):hold[np.unique(T[np.isin(tags,names)])]=True
    lock('Face','Eye','Iris','Limbus','Pupil','Lip','Brow','Lash','Collar','Shirt','Neck','Stripe')
    x,y,z=V.T
    ear=np.unique(T[tags=='Ear'])
    hold[ear[y[ear]<-39]]=True
    hair=np.unique(T[tags=='Hair'])
    hold[hair[(z[hair]<1510)|(z[hair]>1699.5)|((z[hair]<1570)&(y[hair]<-10))]]=True
    hold[2461:2465]=True
    # Keep samples at both bending rows and the webs of every finger.
    for i,rows in enumerate(json.loads((work/'rings.json').read_text())):
        for j in ([1,4,6] if i%5==0 else [0,3,5]):
            hold[rows[j][::2]]=True
    # Retain the crossing heights of the four pairs of laces, the two
    # levels of each stud and the finger contact area of the swept guard.
    for i in range(8):hold[3293+i*12+4:3293+i*12+8]=True
    brass=T[tags=='Brass']
    for stud in np.vstack((brass[:336],brass[-28:])).reshape(26,14,3):
        rim=np.unique(stud)
        assert len(rim)==12
        hold[rim[[0,2,4,6,8,10]]]=True
    hold[4252+168:4545]=True
    hold[4252+96:4252+120]=True
    hold[(abs(x)<48)&(z<966)]=True
    # Keep the lit folds on the front and alternating loops across the
    # gathered sleeve. Preserve the front hem and the heel/forefoot profile.
    lock('Roll')
    rings=json.loads((work/'sections.json').read_text())['sleeve']
    for i in [5,6,7,8,9,10]:
        row=np.array(rings[i])
        stay=(y[row]<5)|(np.arange(len(row))%3==0)
        if i in (5,8,10):stay[:]=True
        for offset in (0,734):hold[row[stay]+offset]=True
    hem=np.unique(T[tags=='Skirt'])
    hold[hem[y[hem]<15]]=True
    hold[(z<29)&((y>52)|(y<-164)|(z<1))]=True
    hold[4252:4260]=True
    # Interior edges with clearance to their neighbours only in motion.
    hold[[2667,2701,2726,3264,3342,3349,3350,3351,3352,3373,3411,3439,3478,3479,
          3710,3711,3712,3723,3725,3731,3736,3737,3742,3755,3772,4106,4117,4119,
          4129,4131,4147,4611,4627,4649,4654,4670]]=True
    back=np.unique(T[tags=='Tunic'])
    hold[back[y[back]>115]]=True
    for start in (3680,4055):
        # Calf and ankle rings, instep, toe and sole corners.
        hold[start+12:start+24]=True
        hold[start+36:start+48]=True
        hold[start+np.array([60,61,63,64,69,72,73,74,93,96,105,120,134,157,171,185])]=True
    # Rear crests of the gathers, paired across the sleeve pattern.
    for offset in (0,734):
        hold[np.array([4675,4697,4702,4744,4745])+offset]=True
    return hold

def reduce():
    corners,src,uv,ids,split=load()
    hold=protection()
    signs=np.sign(area(uv[corners]))[np.argsort(ids)]
    fixed=np.isin(tags,'Face Eye Iris Limbus Pupil Lip Brow Lash Collar Shirt Neck Stripe Roll'.split())
    protected_corners=corners[fixed[ids]]
    # Pose samples discourage shortcuts across deforming joints and narrow creases.
    poses=[V]+[np.load(work/(name+'_reimport.npy'),mmap_mode='r')[i].astype(float)
               for name,i in [('Fidget',74),('Walking',15),('Jog',27),('Hit',12),('Death',68)]]
    q=np.zeros((len(V),4,4))
    a,b,c=V[T].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    n/=length(n)[:,None]
    planes=np.c_[n,-dot(a,n)]
    for v in T.T:np.add.at(q,v,planes[:,:,None]*planes[:,None,:])
    for step in range(60):
        faces=src[corners]
        reg=region[ids]
        counts=np.bincount(reg)
        print(step,counts,counts.sum(),flush=True)
        face,slot=np.indices(faces.shape)
        face=face.ravel(); slot=slot.ravel()
        u=faces[face,slot]; v=faces[face,(slot+1)%3]
        key=u*len(V)+v
        order=np.argsort(key)
        opp=order[np.searchsorted(key[order],v*len(V)+u)]
        assert np.all(v[opp]==u)
        # Match both corner pairs of the disappearing edge. A split vertex
        # can disappear only when each side has its own unambiguous successor.
        a=corners[face,slot]; b=corners[face,(slot+1)%3]
        c=b[opp]; d=a[opp]
        splits=np.bincount(src[np.unique(corners)],minlength=len(V))
        valid=(splits[u]==1+(a!=c).astype(int))&((a!=c)|(b==d))
        valid&=((uv[a]!=uv[c]).any(1)|(uv[b]==uv[d]).all(1))
        valid&=~hold[u]&(reg[face]==reg[face[opp]])&(counts[reg[face]]>target[reg[face]])
        # Avoid letting a cheaper neighbouring panel consume a protected region.
        lo=np.full(len(V),99); hi=np.zeros(len(V),int)
        np.minimum.at(lo,u,reg[face]); np.maximum.at(hi,u,reg[face])
        valid&=(lo[u]==hi[u])&((lo[u]==lo[v])|(lo[u]==hi[v]))
        choices=np.flatnonzero(valid)
        if not len(choices):break
        # Count incident half-edges once, then evaluate the whole fan of each
        # proposed collapse in parallel. Reject UV folds and stretched slivers.
        degree=np.bincount(u,minlength=len(V))
        end=np.cumsum(degree)
        reps=degree[u[choices]]
        owner=np.repeat(np.arange(len(choices)),reps)
        edge=choices[owner]
        fan=order[end[u[edge]]-reps[owner]+np.arange(len(edge))-np.repeat(np.cumsum(reps)-reps,reps)]
        left=v[fan]; right=faces[face[fan],(slot[fan]+2)%3]
        keep=(left!=v[edge])&(right!=v[edge])
        fan,edge,owner,left,right=[x[keep] for x in (fan,edge,owner,left,right)]
        old=u[edge]; new=v[edge]
        first=np.where(a[fan]==a[edge],b[edge],d[edge])
        original=corners[face[fan]]
        changed=original.copy()
        changed[np.arange(len(fan)),slot[fan]]=first
        # A UV seam may contract into its chart, never expand past it. Sum
        # oriented areas on each original side, including the removed face.
        before=area(uv[corners])
        after=area(uv[changed])
        ratio=after/before[face[fan]]
        delta=abs(after)-abs(before[face[fan]])
        for side,removed in ((a,choices),(c,opp[choices])):
            shift=np.bincount(owner,delta*(a[fan]==side[edge]),minlength=len(choices))
            penalty_area=shift-abs(before[face[removed]])
            valid[choices]&=(uv[a[choices]]==uv[c[choices]]).all(1)|(penalty_area<1e-12)
        bad=(ratio<.08)|(ratio>10)
        penalty=np.zeros(len(choices))
        for frame,points in enumerate(poses):
            axis=points[right]-points[left]
            n=np.cross(points[old]-points[left],axis)
            m=np.cross(points[new]-points[left],axis)
            size=length(m)/length(n)
            cosine=dot(n,m)/np.maximum(length(n)*length(m),1e-12)
            bad|=(cosine<.34)|(size<.075)
            if frame==0:
                change=ratio/np.maximum(size,.001)
                bad|=(change<.46)|(change>2.1)
                error=2.2*np.abs(np.log(np.maximum(.001,change)))+3.0*(1-cosine)
            else:error=1.6*(1-cosine)
            np.maximum.at(penalty,owner,error)
        invalid=~valid[choices]
        invalid[owner[bad]]=True
        p=np.c_[V[v[choices]],np.ones(len(choices))]
        loss=np.einsum('ij,ijk,ik->i',p,q[u[choices]],p)
        cost=np.sqrt(np.maximum(0,loss))+.035*length(V[u[choices]]-V[v[choices]])+penalty
        # Favour collapses down the shaft to preserve the cross sections.
        i,j=u[choices],v[choices]
        shaft=(tags[ids[face[choices]]]=='Boot')
        cost[shaft & (abs(i-j)!=12)]*=6
        cost[invalid]=np.inf
        # Disjoint one-rings make every accepted change independent in this batch.
        neighbours=[set() for _ in V]
        for x,y in zip(u,v):neighbours[x].add(y)
        busy=np.zeros(len(V),bool)
        remap=np.arange(len(src))
        remove=np.zeros(len(faces),bool)
        for k in np.argsort(cost):
            if not np.isfinite(cost[k]):break
            e=choices[k]
            x,y=u[e],v[e]
            r=reg[face[e]]
            if busy[x] or busy[y] or counts[r]<=target[r]:continue
            if len(neighbours[x]&neighbours[y])!=2:continue
            if len(neighbours[x])==len(neighbours[y])==3:continue
            remap[a[e]]=b[e]
            remap[c[e]]=d[e]
            q[y]+=q[x]
            remove[face[e]]=remove[face[opp[e]]]=True
            busy[list(neighbours[x]|neighbours[y])]=True
            counts[r]-=2
        if not remove.any():break
        ids=ids[~remove]
        corners=remap[corners[~remove]]
    welded=src[corners]
    closed(welded)
    assert np.array_equal(corners[fixed[ids]],protected_corners)
    assert np.all(np.sign(area(uv[corners]))==signs[ids])
    np.savez(stage/'reduced.npz',faces=welded,ids=ids,corners=corners,split=split)
    print(len(welded),'triangles')
if __name__=='__main__':reduce()
