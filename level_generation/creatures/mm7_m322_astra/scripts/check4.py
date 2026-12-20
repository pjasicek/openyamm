"""Final readback of the complete colour and shadow ladder, weights, roles and floor contact."""
from shaft import clearance
from bind import roles,conv,target,W,Model,Glb,C,P,sys,np,json
import hashlib
sys.path.insert(0,str(C/'claude_shared/postprocess'))
import stride_audit
g=Glb(target)
doc=g.json
m=Model(g)
ext='KHR_materials_variants'
names=['m322_'+a+b for a in 'abc' for b in '123']
assert [v['name'] for v in doc['extensions'][ext]['variants']]==names
assert list(m.clips)==list(roles) and len(m.joints)==58
assert [n['name'] for n in doc['nodes'] if 'mesh' in n]==['Elf']
assert doc['meshes'][0]['extras']==dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
gate=dict(sha256=hashlib.sha256(target.read_bytes()).hexdigest(),clips={},levels=[])
source=Glb(W/'lod0.glb')
assert source.json['nodes']==doc['nodes']
assert np.array_equal(Model(source).inverse_binds,m.inverse_binds)
for k,(clip,n) in roles.items():
    seconds=float(m.clip_times(k)[-1])
    assert abs(seconds-n/30)<1.e-5
    info=gate['clips'][k]=dict(seconds=seconds,source=clip,samples=2*n+1)
    if k in ('Walking','Jog'):
        stride,contact=stride_audit.measure(m,k)
        info['stride']=stride
        accepted={'Walking':1.5367,'Jog':2.0086}[k]
        print(k,'export sampling',stride,'stage 2',accepted)
        # UV splits repeat some sole points in the median. Preserve the accepted physical stride.
        assert abs(stride-accepted)<.001
    anim=doc['animations'][m.clips[k]]
    old=source.json['animations'][m.clips[k]]
    assert anim['channels']==old['channels']
    for a,b in zip(anim['samplers'],old['samplers'],strict=True):
        assert all(np.array_equal(g.accessor(a[s]),source.accessor(b[s])) for s in ('input','output'))
# Evaluate the shipped vertex and weight arrays with the verified half-frame transforms.
data=np.load(W/'motion.npz')
sampled=np.load(W/'sampled.npz')
for level,mesh in enumerate(doc['meshes']):
    rows=[]
    counts=[]
    assert len(mesh['primitives'])==(2 if level<4 else 1)
    for i,pr in enumerate(mesh['primitives']):
        maps=pr['extensions'][ext]['mappings']
        assert [x['variants'] for x in maps]==[[j] for j in range(9)]
        for j,x in enumerate(maps):
            mat=doc['materials'][x['material']]
            assert mat.get('alphaMode','OPAQUE')=='OPAQUE'
            assert mat['name'].split('_')[1].lower()==names[j][-2:]
            assert mat['extras']['openyamm_specular_mask']
        def attr(s):return g.accessor(pr['attributes'][s])
        v,uv,wt,joint=map(attr,['POSITION','TEXCOORD_0','WEIGHTS_0','JOINTS_0'])
        t=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        assert np.isfinite(v).all() and np.isfinite(uv).all()
        assert np.max(abs(wt.sum(1)-1))<1e-5 and (wt>=0).all() and joint.max()<58
        assert np.count_nonzero(wt,axis=1).max()<=3
        if level<4:
            assert uv.min()>=0 and uv.max()<=1
            area=np.linalg.det(uv[t[:,1:]]-uv[t[:,:1]])
            assert min(abs(area))>1.e-13
            if level<2:assert max(area)<0
            if level==0:
                p=source.json['meshes'][0]['primitives'][i]
                for key,index in pr['attributes'].items():
                    assert np.array_equal(g.accessor(index),source.accessor(p['attributes'][key]))
        counts.append(len(t))
        rows.append((v@conv.T*1000,wt,joint.astype(int)))
    result=dict(triangles=counts,floor={})
    gate['levels'].append(result)
    print(level,counts,flush=True)
    if level>=4:continue
    result['gap_mm']=clearance(g,level)
    assert result['gap_mm']>.07
    V,weights,joints=map(np.vstack,zip(*rows))
    # Evaluate all feet throughout locomotion and every vertex through the fall.
    for name in roles:
        sel=np.ones(len(V),bool) if name in ('Death','Dead') else V[:,2]<300
        j=joints[sel]
        w=weights[sel]
        p=V[sel,None,:]-data['h'][j]*1000
        z=[]
        X=sampled[name+'X']
        R=sampled[name+'R']
        for k in range(0,len(X),24):
            h=np.einsum('fnki,nki->fnk',R[k:k+24,j,2,:],p)+X[k:k+24,j,2]
            z.extend((h*w).sum(-1).min(1))
        result['floor'][name]=[float(min(z)),float(max(z))]
        if name in ('Standing','Walking','Fidget','Dead'):assert max(z)<20,(name,max(z))
        assert min(z)>-20,(name,min(z))
    print(result,flush=True)
assert [sum(q['triangles']) for q in gate['levels']]==[11974,4500,1900,1000]*2
(P/'review/s4/gate.json').write_text(json.dumps(gate,indent=2))
