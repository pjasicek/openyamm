"""Audit Review 4 against the accepted STOP B2 export."""
from read import *

assert final
folder=P/'work/ready_stop_b2'
old=G('',folder/'mm8_m632.glb')
for name in ['actors_rows.patch','mm8_m632_crossbow_astra.glb']:
    assert (folder/name).read_bytes()==(P/'ready'/name).read_bytes()
    print(name,'identical')
assert g.n==old.n and g.j['skins']==old.j['skins']
assert np.array_equal(old.acc(sk['inverseBindMatrices']),g.acc(sk['inverseBindMatrices']))
assert old.j['animations']==g.j['animations']
for clip in g.j['animations']:
    changed=set()
    for channel in clip['channels']:
        sampler=clip['samplers'][channel['sampler']]
        clock=sampler['input']
        assert np.array_equal(old.acc(clock),g.acc(clock))
        key=sampler['output']
        if not np.array_equal(old.acc(key),g.acc(key)):
            name=g.n[channel['target']['node']]['name']
            assert clip['name']=='Fidget' and (name.startswith('B_L_') or name in ('Lock1','Lock2','Lock3')),name
            changed.add(name)
    print(clip['name'],sorted(changed) or 'identical')
assert old.j['meshes']==g.j['meshes']
beard=None
for level,mesh in enumerate(g.j['meshes']):
    for prim in mesh['primitives']:
        attrs=prim['attributes']
        old_ix=old.acc(prim['indices']).ravel().astype(int)
        new_ix=g.acc(prim['indices']).ravel().astype(int)
        # Far colour tiles are paired in order of triangle area. Compare in face order.
        for key in ('JOINTS_0','WEIGHTS_0')+(('TEXCOORD_0',) if level==0 else ()):
            assert np.array_equal(old.acc(attrs[key])[old_ix],g.acc(attrs[key])[new_ix]),(mesh['name'],key)
        before=old.acc(attrs['POSITION'])[old_ix]
        delta=g.acc(attrs['POSITION'])[new_ix]-before
        if level==0 and prim==g.j['meshes'][0]['primitives'][1]:
            src=np.load(P/'work/uv/Head.npz')['f'].ravel()
            beard=set(map(tuple,before[names[src]=='Beard']))
        moved=np.where(np.any(delta!=0,axis=1))[0]
        if len(moved):
            assert beard and all(tuple(v) in beard for v in before[moved])
            assert np.all(delta[:,:2]==0) and delta[:,2].max()<.0052
        print(mesh['name'],'shifted beard vertices',len(np.unique(before[moved],axis=0)),'in / out mm',np.round([delta[:,2].min()*1000,delta[:,2].max()*1000],3))
print('Same rig, clocks, face order, near UVs and influences at all levels.')
