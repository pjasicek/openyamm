"""Compare the final GLB accessors directly to the approved STOP B rig, clips and meshes."""
from view import G, P, np, new
prev = P/'work/b'
for asset in ('mm8_m440.glb','mm8_m440_club_astra.glb'):
    b,m = (G('',folder/asset) for folder in (prev,new))
    for k in ('nodes','skins','animations'):
        assert b.j.get(k) == m.j.get(k), k
    for skin in b.j.get('skins',[]):
        i = skin['inverseBindMatrices']
        assert np.array_equal(b.acc(i),m.acc(i))
    for clip in b.j.get('animations',[]):
        for sampler in clip['samplers']:
            for key in ('input','output'):
                i = sampler[key]
                assert np.array_equal(b.acc(i),m.acc(i)), (clip['name'],i)
        print(clip['name'],len(clip['samplers']),'unchanged samplers, including every time and value')
    for level,(a,c) in enumerate(zip(b.j['meshes'],m.j['meshes'],strict=True)):
        name = a['name']
        assert name == c['name']
        offset = 0
        changes = {}
        for p,q in zip(a['primitives'],c['primitives'],strict=True):
            assert np.array_equal(b.acc(p['indices']),m.acc(q['indices']))
            assert p['attributes'].keys() == q['attributes'].keys()
            for field,i in p['attributes'].items():
                before = b.acc(i)
                after = m.acc(q['attributes'][field])
                diff = np.flatnonzero((before!=after).any(1))
                if not len(diff): continue
                assert name.startswith('M440') and level < 4
                ids = np.load(P/f'work/{name}_order.npy')[offset+diff]
                if field=='WEIGHTS_0':
                    assert (np.load(P/f'work/{name}.npz')['parts'][ids]=='Apron').all()
                elif field=='POSITION':
                    assert level==3 and set(ids)=={167,329}
                else:
                    assert level==3 and field=='NORMAL'
                    faces = np.load(P/f'work/{name}.npz')['f']
                    assert np.isin(ids,faces[np.isin(faces,[167,329]).any(1)]).all()
                changes.setdefault(field,set()).update(ids.tolist())
            offset += len(b.acc(p['attributes']['POSITION']))
        print(name, 'indices identical, changes by source vertex', {k:len(v) for k,v in changes.items()})
print('Rig, inverse binds, all clip data, every UV and all joint indices match STOP B.')
