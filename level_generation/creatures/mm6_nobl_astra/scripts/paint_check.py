"""Verify the actual two GLBs against the pre-paint UV corners, masks and approved animation samples."""
from palette import *
from regions import sample,channels
from paint import verify
from studio import maps
verify()
files=['candidate','candidate_sword']
result={}
for stem,parts in zip(files,[('body','head'),('sword',)]):
    g=Glb(W/f'{stem}.glb')
    doc=g.json
    extension='KHR_materials_variants'
    assert [v['name'] for v in doc['extensions'][extension]['variants']]==['nobl_a','nobl_b','nobl_c']
    assert len(doc['meshes'])==1 and len(doc['textures'])==(7 if stem=='candidate' else 4)
    for part,pr in zip(parts,doc['meshes'][0]['primitives'],strict=True):
        a=np.load(W/f'{part}_uv.npz')
        idx=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        def data(name):return g.accessor(pr['attributes'][name])[idx]
        uv=data('TEXCOORD_0')
        uv[:,:,1]=1-uv[:,:,1]
        assert np.max(abs(a['uv']-uv))<1e-6
        pos=data('POSITION')
        if part!='sword':pos=pos@C.T
        expected=a['positions'].copy()
        if part=='body':
            from skeleton import V,T,instep_vertices
            tri=T[a['which']]
            moved=np.isin(tri,instep_vertices)
            assert len(np.unique(tri[moved]))==84
            expected[moved]=V[tri[moved]]*.001
        assert np.max(abs(expected-pos))<1e-6
        mappings=pr['extensions'][extension]['mappings']
        assert sorted(k for row in mappings for k in row['variants'])==[0,1,2]
        mat=doc['materials'][pr['material']]
        pbr=mat['pbrMetallicRoughness']
        for field,key in [('basecolor',pbr['baseColorTexture']),('orm',pbr['metallicRoughnessTexture']),('normal',mat['normalTexture'])]:
            assert np.array_equal(np.array(get_image(g,key)),np.array(Image.open(P/f'textures/{part}_{field}.png')))
        if part=='head':
            assert len(mappings)==1 and 'openyamm_region_mask' not in mat['extras']
            continue
        mask=np.array(get_image(g,mat['extras']['openyamm_region_mask']))
        f,xyz,inside=sample(part,len(mask))
        region=channels(part,f,xyz)
        assert np.array_equal(mask,255*(region[:,:,None]==np.arange(1,5)))
        for k,r in enumerate(json.loads((P/'textures/ramps.json').read_text())):
            other=doc['materials'][mappings[k]['material']]
            assert other['pbrMetallicRoughness']==pbr and other['normalTexture']==mat['normalTexture']
            assert other['extras']['openyamm_region_ramps']==r
            assert other['extras']['openyamm_region_mask']==mat['extras']['openyamm_region_mask']
        result[part]=dict(triangles=len(idx),texels=np.bincount(region[inside]).tolist())
        if part=='sword':continue
        cape=inside&(a['tags']=='Cape')[f]
        x,_,z=xyz[cape].T
        u=x/np.interp(z,[270,478,680,903,1090,1245],[503,389,351,300,255,225])
        for tier in range(3):
            y=maps(stem,tier)[0][cape]@Y
            limits=[]
            for h in range(400,1201,200):
                i=abs(z-h)<35
                bins=np.linspace(-.97,.97,85)
                v=np.histogram(u[i],bins,weights=y[i].astype(float))[0]/np.histogram(u[i],bins)[0]
                v/=np.median(v)
                limits.extend([v.min(),v.max()])
            im=np.array(Image.open(R/f'tier_{"ABC"[tier]}.png'))
            grain=[]
            for crop in [im[1513:1650,490:645],im[1385:1424,503:628],im[180:209,535:592]]:
                l=crop@Y
                residual=l-(np.roll(l,1,0)+np.roll(l,-1,0)+np.roll(l,1,1)+np.roll(l,-1,1))*.25
                grain.append(round(float(100*abs(residual[1:-1,1:-1]).mean()/l.mean()),2))
            result['ABC'[tier]]=dict(folds=[round(min(limits),4),round(max(limits),4)],studio_grain_pct=grain)
new=Glb(W/'candidate.glb')
old=Glb(W/'before_3/candidate.glb')
assert new.json['nodes']==old.json['nodes'] and new.json['skins']==old.json['skins']
assert np.array_equal(new.accessor(0),old.accessor(0))
for a,b in zip(new.json['animations'],old.json['animations'],strict=True):
    assert a['channels']==b['channels'] and a['name']==b['name']
    for ch,i,j in zip(a['channels'],a['samplers'],b['samplers'],strict=True):
        for k in ['input','output']:
            target=ch['target']
            if k=='output' and target['path']=='translation' and 'Panel' in new.json['nodes'][target['node']]['name']:continue
            assert np.array_equal(new.accessor(i[k]),old.accessor(j[k]))
assert len(new.json['animations'])==11
result['clips_identical_except_panel_translation']=11
for m in json.loads((R/'s3/values.json').read_text())['maps'].values():
    if 'lift' in m:assert 25<=m['lift']<=50
print(result)
(R/'s3/readback.json').write_text(json.dumps(result,indent=2))
for k in 'ABC':
    assert result[k]['folds'][0]>=.70 and result[k]['folds'][1]<=1.20
    assert all(4<=v<=6 for v in result[k]['studio_grain_pct'][:2])
    assert 3<=result[k]['studio_grain_pct'][2]<=4
