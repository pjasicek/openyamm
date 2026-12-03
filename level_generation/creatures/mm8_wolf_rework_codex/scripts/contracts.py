"""Cross-check every binding, skinned triangle corner, paint footprint, duration and cooked sampler."""
from common import *
from glb import Glb as Editor
import hashlib, yaml
from texlib import bilinear
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image
a,b=Glb(OLD),Glb(OUT);A,B=a.json,b.json
ea,eb=Editor(OLD),Editor(OUT)
ha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
m0,m1=Model(a),Model(b)
assert set(m0.clips)==set(m1.clips)
dur={k:max(m1.clip_times(k)) for k in m1.clips}
assert all(abs(max(m0.clip_times(k))-d)<2e-6 for k,d in dur.items())
assert all(np.all(np.diff(b.accessor(s['input'])[:,0])>0) for cl in B['animations'] for s in cl['samplers'])
assert A['extensions']==B['extensions'] and A['materials']==B['materials']
assert A['textures']==B['textures'] and A['samplers']==B['samplers']
def corners(g,prim,attr):
    f=g.accessor(prim['indices']).astype(int).reshape(-1,3)
    return g.accessor(prim['attributes'][attr])[f]
lods=[]
for i,(l,r) in enumerate(zip(A['meshes'],B['meshes'],strict=True)):
    assert l.get('extras')==r.get('extras') and l['name']==r['name']
    pr,qr=l['primitives'][0],r['primitives'][0]
    assert pr.get('material')==qr.get('material') and pr.get('extensions')==qr.get('extensions')
    for key in ['POSITION','NORMAL']:assert np.array_equal(corners(a,pr,key),corners(b,qr,key)),(i,key)
    pos=corners(a,pr,'POSITION');uv0=corners(a,pr,'TEXCOORD_0');uv1=corners(b,qr,'TEXCOORD_0')
    faces=len(pos);left=uv1[:,:,0].mean(1)<2048/2208
    assert np.max(abs(uv0[left]-uv1[left]*[2208/2048,1]))<2e-7
    if i not in (0,4): assert left.all()
    # Read the original paid texture and every tier channel on the retained eye/tooth/sole coordinates.
    image_errors=[]
    for j in range(len(A['images'])):
        prev=np.asarray(ea.image(j));post=np.asarray(eb.image(j))
        assert np.array_equal(prev,post[:,:prev.shape[1]])
        q=np.array([.22,.31,.47]);x=np.einsum('tku,k->tu',uv0,q);y=np.einsum('tku,k->tu',uv1,q)
        diff=abs(bilinear(prev,x)-bilinear(post,y))
        image_errors.append({'mean_levels':float(diff.mean()),'p99_levels':float(np.percentile(diff,99))})
    uniq,inv=np.unique(pos.reshape(-1,3).round(6),axis=0,return_inverse=True)
    tri=inv.reshape(-1,3);v=tri.ravel();other=np.roll(tri,-1,axis=1).ravel()
    count,labels=connected_components(coo_matrix((np.ones(len(v)),(v,other)),shape=(len(uniq),len(uniq))),directed=False)
    parts=[dict(tris=int(np.sum(labels[tri[:,0]]==k)),centre=uniq[labels==k].mean(0).round(4)) for k in range(count)]
    lods.append(dict(mesh=l['name'],faces=faces,moved_chart_faces=int((~left).sum()),map_errors=image_errors,parts=parts))
cooked={}
for side,src in [('before',OLD),('after',OUT)]:
    path=P/f'work/roots/{side}/worlds/mm8/models/mm8_wolf.glb'
    cc=Glb(path);sg=Glb(src)
    assert cc.json['asset']['extras']['openyamm_cooked']['source_sha256']==ha(src)
    assert cc.json['nodes']==sg.json['nodes'] and cc.json['extensions']==sg.json['extensions']
    assert [s['joints'] for s in cc.json['skins']]==[s['joints'] for s in sg.json['skins']]
    assert np.array_equal(cc.accessor(cc.json['skins'][0]['inverseBindMatrices']),sg.accessor(sg.json['skins'][0]['inverseBindMatrices']))
    for i,cl in enumerate(cc.json['animations']):
        scl=sg.json['animations'][i];assert (cl['name'],cl['channels'])==(scl['name'],scl['channels'])
        for cs,ss in zip(cl['samplers'],scl['samplers'],strict=True):
            for key in ('input','output'):assert np.array_equal(cc.accessor(cs[key]),sg.accessor(ss[key]))
    cooked[side]=ha(path)
rows=[]
for world in ['mm8','xeen']:
    live=REPO/f'assets_dev/worlds/{world}/models/actors.yml'; entries=yaml.safe_load((P/f'integration/{world}-actors.yml').read_text())
    for side in ('before','after'):
        f=P/f'work/roots/{side}/worlds/{world}/models/actors.yml'
        assert live.read_bytes()==f.read_bytes() and live.stat().st_ino!=f.stat().st_ino
    rows.extend(entries)
for r in rows:
    anim=r['animation'];assert all(k in dur for k in list(r['clips'].values())+[anim[k] for k in ('cast','run','sprint')])
    assert anim['upper_body_root']=='Spine2' and anim['look']['nodes']==['Neck1','Head'] and anim['sockets']=={}
    assert anim['events']['attack_melee']['impact']==.875
assert ha(OLD)==ha(REPO/'assets_source/worlds/mm8/models/mm8_wolf.glb')
assert ha(OLD.parent/'runtime/mm8_wolf.glb')==ha(REPO/'assets_dev/worlds/mm8/models/mm8_wolf.glb')
save(P/'review/contracts.json',dict(before=ha(OLD),after=ha(OUT),cooked=cooked,clips=dur,lods=lods,
     live_binding_sha256={w:ha(REPO/f'assets_dev/worlds/{w}/models/actors.yml') for w in ['mm8','xeen']},
     variants=B['extensions']['KHR_materials_variants']['variants'],descriptors=[r['descriptor'] for r in rows]))
