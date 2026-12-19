"""Reduce welded mage and staff geometry. Carry every remaining UV corner on the two near levels."""
import io,sys,subprocess
import numpy as np
from scipy.spatial import cKDTree
from regions import P,tri,parts,data
import build_lods as lod

w=P/'work/s7'
b=P/'work/s6b'
out=P/'export/s7'
names={'Mage':'mm6_pmn2_astra.glb','Staff':'mm6_pmn2_staff_astra.glb'}
# Total, head, hands, belt and pouch faces, shared throat vertices.
plans={1:(4500,1360,680,360,18),2:(1900,414,254,182,12),3:(1000,196,128,100,8)}
tests={10000:(10000,4070,1716,720,32),9000:(9000,3530,1716,610,32),8000:(8000,2970,1716,490,32)}
samples=[('Standing',0),('Walking',14),('Jog',17),('Attack',27),('Attack',53),('Cast',48),
         ('Hit',12),('Death',30),('Dead',0)]

def reduce(name,level):
    mage=name=='Mage'
    doc,buf=lod.read_glb(P/'export'/names[name])
    ps=doc['meshes'][0]['primitives']
    labels=['Mage_A','MageHead'] if mage else ['Ash']
    index=[np.load(P/'work/s4'/(k+'_ids.npy')) for k in labels]
    ids=np.concatenate(index)
    starts=np.cumsum([0]+[len(a) for a in index])
    p=np.empty((max(ids)+1,3))
    uv=[];faces=[]
    for j,prim in enumerate(ps):
        attr=prim['attributes']
        p[index[j]]=lod.floats(doc,buf,attr['POSITION'])
        uv.extend(lod.floats(doc,buf,attr['TEXCOORD_0']))
        faces.extend(lod.source_faces(doc,buf,prim)+starts[j])
    corners=np.array(faces)
    pose=[p[:,[0,2,1]]*[1000,-1000,1000]]
    group=np.zeros(len(p),int)
    penalty=np.ones(len(p))
    near=level>=8000
    if mage:
        order=np.argsort(data['head'],kind='stable')
        f=tri[order]
        assert np.array_equal(f,ids[corners])
        tag=parts[order]
        pose.extend(np.load(b/(k+'_glb.npy'),mmap_mode='r')[i] for k,i in samples)
        def vertices(*keys):return np.unique(f[np.isin(tag,keys)])
        hand=np.isin(tag,['Hand','Nail'])
        belt=np.isin(tag,['Rope','Pouch'])
        group[:2428]=1
        group[vertices('Hand','Nail')]=2
        group[4323:4770]=3
        group[2428:2460]=4
        x,y,z=p.T
        penalty[vertices('Cuff','Pouch','Mantle','Hem','Rope')]=2.
        penalty[vertices('Arm')]=1.7
        penalty[vertices('Ear')]=.45
        penalty[vertices('Eye','Pupil','Iris','Limbus','Lip','Brow')]=3. if level==1 else .35
        penalty[vertices('Beard')]=1.35
        penalty[vertices('Neck','Collar','Lining')]=.45
        penalty[vertices('Sole')]=.6
        if near:
            penalty[vertices('Arm','Hand','Nail','Neck','Face','Brow','Lip','Iris','Eye','Pupil','Lash','Limbus')]=0.
            penalty[((y>.41)&(y<.535))|(y<.007)]=0.
            # Preserve clearance on the belt seat and the inside rim that passes the upper arms.
            penalty[vertices('Collar')]=0.
            penalty[4323:4488]=0.
            penalty[3288:3372]=0.
            penalty[3004:3100]=0.
            # The beard passes the front of the mantle in a down-right look during the coil.
            penalty[2767:2777]=0.
            penalty[2815:2825]=0.
            penalty[vertices('Mantle')]*=2
            penalty[vertices('Beard')]*=2
        total,head,hands,belt_n,ring=(tests if near else plans)[level]
        if level==9000:
            head+=4
            total+=4
        cuts=[0,(4886-head-(32-ring))//2,(hand.sum()-hands)//2,(belt.sum()-belt_n)//2,32-ring]
        cuts[0]=(len(f)-total)//2-sum(cuts)
    else:
        cuts=[(592-{1:250,2:100,3:54}[level])//2]
    raw=io.StringIO()
    print(len(p),len(corners),len(ids),len(pose),0 if near else level,len(cuts),file=raw)
    print(*cuts,file=raw)
    np.savetxt(raw,np.column_stack([group,penalty,*pose]),fmt='%.10g')
    np.savetxt(raw,np.column_stack([ids,uv]),fmt='%.10g')
    np.savetxt(raw,corners,fmt='%i')
    result=subprocess.check_output([w/'collapse'],input=raw.getvalue(),text=True)
    rows=np.loadtxt(io.StringIO(result),dtype=int)
    keep=rows[:,0]
    reduced=rows[:,1:]
    if level==9000:
        # Two short chords on the middle neck loop replace folds at the leftward Running limit.
        # Neither edge touches the split at the collar. Keep four extra faces elsewhere on the head.
        for u,v in [(2427,2396),(2414,2415)]:
            old,=np.flatnonzero(ids==u)
            new,=np.flatnonzero(ids==v)
            reduced[reduced==old]=new
        live=(np.diff(np.sort(reduced,axis=1),axis=1)>0).all(1)
        assert np.count_nonzero(~live)==4
        reduced,keep=reduced[live],keep[live]
    welded=ids[reduced] if near or level==1 else reduced
    e=np.stack([welded,np.roll(welded,1,1)],axis=-1).reshape(-1,2)
    assert np.array_equal(np.unique(e,axis=0),np.unique(e[:,::-1],axis=0)) and len(np.unique(e,axis=0))==len(e)
    print(name,level,len(keep),flush=True)
    if mage:
        from collections import Counter
        print(Counter(tag[keep]),flush=True)
        np.savez(w/f'trial{level}.npz',tri=welded,tags=tag[keep],source=order[keep])
    split=np.cumsum([0]+[len(lod.source_faces(doc,buf,j)) for j in ps])
    for j,pr in enumerate(ps):
        select=(keep>=split[j])&(keep<split[j+1])
        if near or level==1:
            a=reduced[select]-starts[j]
            assert a.min()>=0 and a.max()<len(index[j])
        else:
            a=welded[select]
        np.save(w/f'{name}_{level}_{j}.npy',a)

def build(name):
    def simplify(doc,buf,pr,level,weight):
        j=doc['meshes'][0]['primitives'].index(pr)
        t=np.load(w/f'{name}_{int(level)}_{j}.npy')
        if level==1:return t,[]
        orig=lod.floats(doc,buf,pr['attributes']['POSITION'])
        ref=np.load(P/'work/s4'/(['Mage_A_ids.npy','MageHead_ids.npy'][j] if name=='Mage' else 'Ash_ids.npy'))
        def collapse(points,*args):
            distance,idx=cKDTree(points).query(orig)
            assert distance.max()<1e-7
            m=np.full(max(ref)+1,-1)
            m[ref]=idx
            assert np.all(m[t]>=0)
            return m[t]
        lod.collapse=collapse
        return decimate(doc,buf,pr,1.,weight)
    lod.decimate_primitive=simplify
    sys.argv=['build_lods.py',str(P/'export'/names[name]),name,str(w/(name+'_lods.glb')),'1:1,2:2,3:3']
    lod.main()

def trial(target,source,path):
    doc,raw=lod.read_glb(source)
    raw=bytearray(raw)
    base=doc['meshes'][0]
    base['primitives']=[lod.subset_primitive(doc,raw,p,np.load(w/f'Mage_{target}_{i}.npy'),[])
                        for i,p in enumerate(base['primitives'])]
    shadow=lod.merge_body_shadow(doc,raw,base)
    shadow['name']=doc['meshes'][4]['name']
    # Keep the four opaque variant bindings also on the merged caster.
    pr=shadow['primitives'][0]
    pr['extensions']=doc['meshes'][4]['primitives'][0]['extensions']
    i=pr['attributes']['POSITION']
    points=lod.floats(doc,raw,i)
    doc['accessors'][i].update(min=points.min(0).tolist(),max=points.max(0).tolist())
    doc['meshes'][4]=shadow
    lod.write_glb(path,doc,bytes(lod.compact(doc,raw)))

decimate=lod.decimate_primitive
if __name__=='__main__':
    for key in sys.argv[1:]:
        if key=='trials':
            for t in tests:
                reduce('Mage',t)
                trial(t,P/'export'/names['Mage'],w/f'trial{t}.glb')
        elif key in names:
            for i in plans:reduce(key,i)
            build(key)
        else:
            assert int(key) in tests
            trial(int(key),out/'A'/names['Mage'],out/'B'/names['Mage'])
