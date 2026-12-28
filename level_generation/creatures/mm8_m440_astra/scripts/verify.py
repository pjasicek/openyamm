"""Audit UV identity, topology through skinning and the A4 to textured hand-off."""
from view import *
from fold import weights
import hashlib,csv
a4=P/'work/a4'
def counts(m):
    return [sum(m.j['accessors'][p['indices']]['count']//3 for p in mesh['primitives']) for mesh in m.j['meshes']]
def test(g,prop):
    name='Club' if prop else 'M440'
    for level,mesh in enumerate(g.j['meshes']):
        d=dict(np.load(P/('work/'+mesh['name']+'.npz')))
        if not prop:weights(d,list(m.names).index('Front'),list(m.names).index('FrontFold'),level)
        faces=[]
        offset=0
        if level<4:order=np.load(P/('work/'+mesh['name']+'_order.npy'))
        for p in mesh['primitives']:
            a={k:g.acc(val) for k,val in p['attributes'].items()}
            ids=g.acc(p['indices']).reshape(-1,3)
            assert all(np.isfinite(v).all() for v in a.values())
            assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=2e-6)
            if not prop:
                assert a['JOINTS_0'].max()<len(g.j['skins'][0]['joints'])
                assert np.allclose(a['WEIGHTS_0'].sum(1),1)
            if level>=4:
                faces.append(ids)
                continue
            target=['body','head'][p['material']!=0] if not prop else 'club'
            source=np.load(P/f'work/{target}_uv.npz')
            use=source['level']==level
            uv=a['TEXCOORD_0'][ids]
            assert np.array_equal(uv,source['uv'][use].astype('f'))
            assert uv.min()>=0 and uv.max()<=1
            q=order[offset:offset+len(a['POSITION'])]
            assert np.array_equal(q[ids],d['f'][source['idx'][use]])
            if not prop:
                assert np.array_equal(a['JOINTS_0'],d['j'][q])
                assert np.array_equal(a['WEIGHTS_0'],d['w'][q].astype('f'))
            faces.append(q[ids])
            offset+=len(q)
        f=np.vstack(faces)
        # Weight-identical copies at seams move together under every palette of joint transforms.
        edges=np.stack((f,np.roll(f,1,1)),axis=2).reshape(-1,2)
        _,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        assert np.all(count==2),mesh['name']
        print(mesh['name'],len(f),'triangles, unpaired edges 0, normals unit, finite,',
              'exact UV correspondence' if level<4 else 'shadow')
m=Model(new,textures=False)
pre=Model(a4,textures=False)
assert np.array_equal(m.names[:-1],pre.names) and m.names[-1]=='FrontFold'
assert np.array_equal(m.ib[:-1],pre.ib) and np.array_equal(m.ib[-1],m.ib[9])
for c in [a['name'] for a in m.g.j['animations']]:
    t,W,M=m.world(c)
    old_t,_,old_M=pre.world(c)
    keep=np.arange(len(pre.names)+1)
    if c in ('Death','Dead'):keep=keep[keep!=9]
    assert np.array_equal(t,old_t) and np.array_equal(np.delete(M,-2,axis=1)[:,keep],old_M[:,keep])
    assert np.allclose(M[:,:-2,:3,:3][:,9],M[:,-2,:3,:3])
    if c not in ('Death','Dead'):assert np.array_equal(M[:,9],M[:,-2])
    print(c,len(t),'keys identical to A4','except Front and its new fold' if c in ('Death','Dead') else '')
for part in ['M440','Club']:
    prev=np.load(a4/(part+'_order.npy'))
    curr=np.load(P/'work'/(part+'_order.npy'))
    inv=np.full(max(prev)+1,-1)
    inv[prev]=np.arange(len(prev))
    sl=slice(None,m.count) if part=='M440' else slice(m.count,None)
    a=slice(None,pre.count) if part=='M440' else slice(pre.count,None)
    assert inv[curr].min()>=0
    for field in ['v','n']:
        assert np.array_equal(getattr(m,field)[sl],getattr(pre,field)[a][inv[curr]]),field
    if part=='M440':
        # Recombine the split Front influence to compare with the frozen source.
        j,w=m.j[sl].copy(),m.w[sl].copy()
        idx=np.where(j[:,-1]==len(m.names)-1)[0]
        assert (m.parts[idx]=='Apron').all()
        w[idx]+=(j[idx]==9)*w[idx,-1,None]
        w[idx,-1]=0
        j[idx,-1]=0
        assert np.array_equal(j,pre.j[a][inv[curr]]) and np.allclose(w,pre.w[a][inv[curr]],atol=1e-7)
    print(part,'exact bind position and normal, original influences after merging FrontFold')
club=G('',new/'mm8_m440_club_astra.glb')
test(m.g,False)
test(club,True)
with (OUT/'triangles.csv').open('w') as stream:
    writer=csv.writer(stream)
    writer.writerow(['asset','level','installed','S5','delta_percent'])
    for tag,a,b in [('body',counts(G('',old/'mm8_m440.glb'))[:4],counts(m.g)[:4]),
                    ('shadow',counts(G('',old/'mm8_m440.glb'))[4:],counts(m.g)[4:]),
                    ('club',counts(G('',old/'mm8_m440_club.glb')),counts(club))]:
        for i,(u,v) in enumerate(zip(a,b,strict=True)):
            writer.writerow([tag,i,u,v,round((v/u-1)*100,2)])
for name in ['head','body','club']:
    f=P/'work'/(name+'_uv.npz')
    print(f.name,hashlib.sha256(f.read_bytes()).hexdigest())
