"""Direct equality between accepted clay and ready GLB after reversing the UV split."""
from pose import *
assert final
for source,target in zip(clay,(body,knife)):
    for key in ['nodes','skins','animations','scenes']:
        assert source.j.get(key)==target.j.get(key)
    start=source.j['meshes'][0]['primitives'][0]['attributes']['POSITION']
    for i in range(start):assert np.array_equal(source.acc(i),target.acc(i))
    print(len(source.j['nodes']),'nodes and',start,'animation and bind accessors match')
    for level,(a,b) in enumerate(zip(source.j['meshes'],target.j['meshes'])):
        assert a.get('extras')==b.get('extras')
        before=a['primitives']
        after=b['primitives']
        def values(g,parts,key):
            return np.concatenate([g.acc(p['attributes'][key])[g.acc(p['indices']).reshape(-1,3)] for p in parts])
        if level<4:
            off=0 if target==body else sum(body.j['accessors'][t['indices']]['count']//3 for t in body.j['meshes'][level]['primitives'])
            fid=[]
            for t in after:
                name=target.j['materials'][t['material']]['name'].removesuffix('_a')
                m=np.load(P/'work/frozen'/(name+'.npz'))
                fid.extend(m['fid']-off)
                assert np.array_equal(values(target,[t],'TEXCOORD_0'),m['uv'])
                if target==body:assert len(t['extensions']['KHR_materials_variants']['mappings'])==3
            k=np.argsort(fid)
            assert np.array_equal(np.sort(fid),np.arange(len(fid)))
        else:k=slice(None)
        for key in before[0]['attributes']:
            src=values(source,before,key);new=values(target,after,key)[k]
            if target==body and level<2 and key=='POSITION':
                s=np.load(P/'work'/f'surface{level}.npz')
                src=revised(level,s)[s['f'][:len(src)]]@C
            assert np.array_equal(src,new),(key,level)
        print(a['name'],len(src),'triangles match approved shape plus S5 offsets including',*before[0]['attributes'])
for i in range(4):read(i)
