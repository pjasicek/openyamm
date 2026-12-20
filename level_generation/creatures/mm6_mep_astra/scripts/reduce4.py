"""Evaluate alternate directed collapses using Pmn2's posed reducer and the common far pipeline."""
import io,sys,subprocess
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import build_lods as lod
P=Path(__file__).resolve().parents[1]
w=P/'work/s4'
series=sys.argv[1]
near=series.isdigit()
source=w if near else w/sys.argv[2]
plans={'final':[4750,1960,1000],'light':[3880,1580,820],'standard':[4500,1900,1000],'plus':[4950,2120,1130]}
out=w/series
out.mkdir(exist_ok=True)
doc,buf=lod.read_glb(source/'Mep.glb')
ps=doc['meshes'][0]['primitives']
refs=[np.load(source/f'{k}_ids.npy') for k in ('body','head')]
ids=np.concatenate(refs)
split=len(refs[0])
d=np.load(P/'work/bound.npz')
order=np.argsort(d['head'],kind='stable')
f=d['tri'][order]
tag=d['tag'][order]
v=d['v']*1000
uv=np.concatenate([lod.floats(doc,buf,p['attributes']['TEXCOORD_0']) for p in ps])
corners=np.concatenate([lod.source_faces(doc,buf,p)+i for p,i in zip(ps,[0,split])])
if not near:
    base=np.load(source/'level0.npz')
    f,tag,order=base['tri'],base['tags'],base['source']
assert np.array_equal(f,ids[corners])
pose=[v]
for role,k in [('Standing',0),('Walk2',14),('Sprint',17),('Attack',36),('Attack',63),('Cast',63),
               ('Hit',12),('Death',65),('Death',83),('Dead',0)]:
    pose.append(np.load(P/f'work/{role}_actual.npy',mmap_mode='r')[k])
def vertices(words):return np.unique(f[np.isin(tag,words.split())])
ring=np.intersect1d(*refs)
assert len(ring)==28
group=np.zeros(len(v),int)
group[refs[1]]=1
group[vertices('Hand Nail')]=2
group[vertices('Tie Sash')]=3
group[ring]=4
nbody=len(lod.source_faces(doc,buf,ps[0]))
def collapse(level,total):
    penalty=np.ones(len(v))
    penalty[vertices('Ear Hair Neck Collar')]=.48
    penalty[vertices('Eye Pupil Iris Limbus Lip Brow Lash')]=3.4 if level==1 else .35
    penalty[vertices('Face Beard Moustache')]=1.65
    penalty[vertices('Cuff Roll Edge Strap')]=2.
    penalty[vertices('Button')]=3.5 if level==1 else 1.2
    penalty[vertices('Tie')]=1.45
    penalty[vertices('Nail')]=.6
    penalty[vertices('Hand Nail')[v[vertices('Hand Nail'),0]<0]]*=1.6
    # The material boundary is its own group so both sides keep exactly the same neck.
    neck=[0,18,12,8][level]
    share=np.array([[.32,.153,.067],[.254,.124,.066],[.225,.112,.060]][level-1])
    if series=='final' and level==1: share[0]=.36
    target=(share*total).round().astype(int)
    cuts=[0,(len(f)-nbody-target[0]-(28-neck))//2,
          (np.isin(tag,['Hand','Nail']).sum()-target[1])//2,
          (np.isin(tag,['Sash','Tie']).sum()-target[2])//2,28-neck]
    if near:
        group[:]=0
        cuts=[0]
        penalty[(v[:,2]>1170)&(v[:,2]<1430)&(abs(v[:,0])>80)]=0
        penalty[vertices('Tie Sash Tail')]=4.
        penalty[vertices('Ear')]=1.
        penalty[vertices('Sole')]=.45
        penalty[vertices('Wrap')]=.55
        penalty[vertices('Face Eye Iris Pupil Lash Limbus Lip Brow Moustache Beard Hand Nail Arm Sleeve Button Collar Neck')]=0
        seams=np.unique(np.column_stack([ids,uv]),axis=0)[:,0].astype(int)
        penalty[np.where(np.bincount(seams)>1)]=0
        # The lower wrap rides less than a millimetre above the forehead.
        wrap=vertices('Wrap')
        penalty[wrap[v[wrap,2]<1616]]=0
        penalty[vertices('Hair Tail Strap')]=0
        # Folds against the moving inner thigh and the clasp buckle on the fall.
        inner=vertices('Trousers')
        penalty[inner[(v[inner,2]>630)&(abs(v[inner,0])<85)]]=0
        clasp=vertices('Sash')
        penalty[clasp[(abs(v[clasp,0])<29)&(v[clasp,1]<-130)]]=0
        penalty[ring]=0
    if series=='final':
        if level==1:
            # A collapse at a concave UV corner can cut into the gutter.
            _,first,remap=np.unique(np.column_stack([ids,uv]),axis=0,return_index=True,return_inverse=True)
            tri=uv[corners]
            a,b=[np.roll(tri,i,axis=1)-tri for i in (1,-1)]
            angle=np.arctan2(abs(a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0]),(a*b).sum(2))
            angle_sum=np.bincount(remap[corners].ravel(),weights=angle.ravel())
            penalty[ids[first[(angle_sum>np.pi)&(angle_sum<2*np.pi-.001)]]]=0
            penalty[vertices('Neckline')]=0
            penalty[vertices('Eye Iris Pupil Lash Limbus Lip')]*=6
        # Keep the actual support points including the stride's heel and toe extrema.
        for clip in ['Standing','Walk2','Jog','Running','Sprint','Death','Dead']:
            z=np.load(P/f'work/{clip}_actual.npy',mmap_mode='r')[:,:,2]
            penalty[np.unique(z.argmin(1))]=0
        if level==2:
            button,count=np.unique(f[tag=='Button'],return_counts=True)
            assert (count==8).sum()==20
            penalty[button[count==8]]=0
            rims=f[tag=='Button'].reshape(20,8,3)[:,[0,3,5],0]
            assert len(np.unique(rims))==60
            penalty[rims]=0
    cuts[0]=(len(f)-total)//2-sum(cuts)
    raw=io.StringIO()
    print(len(v),len(f),len(ids),len(pose),level,len(cuts),file=raw)
    print(*cuts,file=raw)
    np.savetxt(raw,np.column_stack([group,penalty,*pose]),fmt='%.10g')
    np.savetxt(raw,np.column_stack([ids,uv]),fmt='%.10g')
    np.savetxt(raw,corners,fmt='%i')
    result=subprocess.check_output([w/'collapse'],input=raw.getvalue(),text=True)
    rows=np.loadtxt(io.StringIO(result),dtype=int)
    keep,reduced=rows[:,0],rows[:,1:]
    welded=ids[reduced] if level<=1 else reduced
    e=np.stack([welded,np.roll(welded,1,1)],axis=-1).reshape(-1,2)
    assert np.array_equal(np.unique(e,axis=0),np.unique(e[:,::-1],axis=0)) and len(np.unique(e,axis=0))==len(e)
    np.savez(out/f'level{level}.npz',tri=welded,tags=tag[keep],source=order[keep])
    print(series,level,len(keep),{k:int((tag[keep]==k).sum()) for k in ['Eye','Button','Roll','Hand','Strap','Sash','Tie']},flush=True)
    result=[]
    for j in (0,1):
        sel=d['head'][order[keep]]==j
        t=reduced[sel]
        if level<=1:
            t=t-j*split
            assert t.min()>=0 and t.max()<len(refs[j])
        result.append(t)
    return result

if near:
    tables=collapse(0,int(series))
    buf=bytearray(buf)
    base=doc['meshes'][0]
    for j,key in enumerate(['body','head']):
        used=np.unique(tables[j])
        new=lod.subset_primitive(doc,buf,ps[j],tables[j],[])
        ps[j]=new
        idx=refs[j][used]
        assert np.array_equal(idx[lod.source_faces(doc,buf,new)],refs[j][tables[j]])
        np.save(out/f'{key}_ids.npy',idx)
    shadow=lod.merge_body_shadow(doc,buf,base)
    shadow['primitives'][0]['extensions']=doc['meshes'][4]['primitives'][0]['extensions']
    doc['meshes'][4]=shadow
    k=shadow['primitives'][0]['attributes']['POSITION']
    p=lod.floats(doc,buf,k)
    doc['accessors'][k].update(min=p.min(0).tolist(),max=p.max(0).tolist())
    lod.write_glb(out/'Mep.glb',doc,bytes(lod.compact(doc,buf)))
    quit()
arrays=[collapse(i,n) for i,n in enumerate(plans[series],1)]
original=lod.decimate_primitive
def simplify(doc,buf,pr,level,weight):
    j=doc['meshes'][0]['primitives'].index(pr)
    t=arrays[int(level)-1][j]
    if level==1:return t,[]
    orig=lod.floats(doc,buf,pr['attributes']['POSITION'])
    def remap(points,*args):
        distance,idx=cKDTree(points).query(orig)
        assert distance.max()<1e-7
        m=np.full(len(v),-1)
        m[refs[j]]=idx
        assert np.all(m[t]>=0)
        return m[t]
    lod.collapse=remap
    return original(doc,buf,pr,1.,weight)
lod.decimate_primitive=simplify
sys.argv=['build_lods.py',str(source/'Mep.glb'),'Mep',str(out/'lods.glb'),'1:1,2:2,3:3']
lod.main()
