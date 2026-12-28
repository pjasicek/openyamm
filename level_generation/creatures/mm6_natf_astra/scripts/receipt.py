"""Verify the frozen input, exported mesh, clip payloads, bindings and colour references."""
from export import P,D,L,Glb,names,np,json,variant,ramps
from tiers import R,path,A
import yaml,hashlib,subprocess
from collections import Counter

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def surface(g):
    result=Counter()
    for p in g.d['meshes'][0]['primitives']:
        attrs=p['attributes']
        v=np.hstack([g.acc(attrs[k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0') if k in attrs])
        for tri in v[g.acc(p['indices']).reshape(-1,3)]:
            # Mesh packing can change triangle order and rotate the starting vertex.
            key=list(map(bytes,tri))
            result[min(tuple(key[i:]+key[:i]) for i in range(3))]+=1
    return result

def verify():
    manifest=json.loads((D/'manifest.json').read_text())
    assert len(manifest)==7 and all(sha(D/f)==h for f,h in manifest.items())
    print('Frozen files checked',len(manifest))
    patch=R/'actors_rows.patch'
    data=subprocess.run(['patch','--batch','--forward','--output=-',str(A/path),str(patch)],capture_output=True,check=True)
    source=data.stdout.decode()
    start=source.index('- descriptor: PeasantF4 A')
    end=source.index('- descriptor:',source.index('- descriptor: PeasantF4 C')+1)
    rows=yaml.safe_load(source[start:end])
    assert len(rows)==3
    for model,name in names.items():
        filename=name+'.glb'
        g=Glb(R/filename)
        old=Glb(P/'export'/filename)
        assert old.d['nodes']==g.d['nodes']
        near=surface(g)
        assert near==surface(old), (model,len(near-surface(old)))
        print(model, sum(near.values()),'oriented triangles with positions and weights unchanged')
        if model=='body':
            assert old.d['skins'][0]['joints']==g.d['skins'][0]['joints']
            bind=lambda a:a.acc(a.d['skins'][0]['inverseBindMatrices'])
            assert np.array_equal(bind(g),bind(old))
            clips={a['name'] for a in g.d['animations']}
            assert len(clips)==len(old.d['animations'])==12
            for clip in sorted(clips):
                first,last=old.clip(clip),g.clip(clip)
                assert first['channels']==last['channels']
                for s,t in zip(first['samplers'],last['samplers'],strict=True):
                    for key in ['input','output']:assert np.array_equal(old.acc(s[key]),g.acc(t[key]))
                print(clip,round(g.end(clip),6),'s',len(last['channels']),'channels identical')
            nodes={n['name'] for n in g.d['nodes']}
            for i,row in enumerate(rows):
                a=row['animation']
                required=set(row['clips'].values())|{a[k] for k in ['cast','run','sprint']}
                assert required<=clips and len(required)==10
                assert row['skin']==list(ramps)[i] and row['model'].endswith('/'+filename)
                assert all(x['node'] in nodes and (R/x['model'].split('/')[-1]).exists() for x in row['attachments'])
                assert a['sockets']['hand_right'] in nodes
                print(604+i,row['descriptor'],row['skin'],sorted(required))
        if model!='blade':
            assert [v['name'] for v in g.d['extensions'][variant]['variants']]==list(ramps)
            for m in g.d['meshes'][:4]:
                for prim in m['primitives']:
                    mappings=prim['extensions'][variant]['mappings']
                    assert len(mappings)==3
                    for i,(tag,ramp) in enumerate(ramps.items()):
                        mm=mappings[i]
                        assert mm['variants']==[i]
                        mat=g.d['materials'][mm['material']]
                        assert mat['extras']['openyamm_region_ramps']==ramp
                        assert mat['pbrMetallicRoughness']==g.d['materials'][prim['material']]['pbrMetallicRoughness']
            print('All four colour levels map three variants to shared textures')
    files=[R/(n+'.glb') for n in names.values()]+[patch]
    (R/'sha256.txt').write_text(''.join(f'{sha(f)}  {f.name}\n' for f in files))
if __name__=='__main__':verify()
