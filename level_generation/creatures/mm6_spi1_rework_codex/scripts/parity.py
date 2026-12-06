"""Numerical geometry and clip parity checks on the actual desktop mount, covering all four colour and shadow levels."""
from common import *
from surface import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image
import yaml
sys.path.insert(0,str(P.parent/'audit_mm678_20261111/lod_audit'))
from lod_static import surface_samples,signed_outside
tier=json.loads((P/'review/tiers.json').read_text())
results={}
versions=[('before',OLD),('after',OUT)]
if sys.argv[1:]==['after']:
    results['before']=json.loads((P/'review/parity-and-shadows.json').read_text())['before']
    assert results['before']['source']==sha(OLD)
    versions=[('after',OUT)]
for version,source in versions:
    path=P/f'work/stage/roots/{version}/worlds/mm6/models/mm6_spi1.glb'
    m=Model(Glb(source));cm=Model(Glb(path));src=surfaces(m);cook=surfaces(cm)
    assert cm.glb.json['nodes']==m.glb.json['nodes']
    assert np.array_equal(m.inverse_binds,cm.inverse_binds)
    assert list(m.clips)==list(cm.clips)
    for a,b in zip(m.glb.json['animations'],cm.glb.json['animations']):
        for x,y in zip(a['channels'],b['channels']):
            assert x['target']==y['target']
            sx,sy=a['samplers'][x['sampler']],b['samplers'][y['sampler']]
            for field in ['input','output']:assert np.array_equal(m.glb.accessor(sx[field]),cm.glb.accessor(sy[field]))
    observed={}
    for l,(a,b) in enumerate(zip(src,cook)):
        def unique_rows(surface):
            weights=np.zeros((len(surface.j),len(m.joints)))
            for k in range(surface.j.shape[1]):np.add.at(weights,(np.arange(len(weights)),surface.j[:,k]),surface.w[:,k])
            return np.unique(np.c_[surface.xyz,surface.uv,weights].round(6),axis=0)
        assert np.array_equal(unique_rows(a),unique_rows(b)),(l,'vertex influence or UV mismatch')
        observed[l]=[len(a.tri),len(b.tri)]
    report={'source':sha(source),'mount':sha(path),'mesh_triangles_source_cooked':observed,'ranges':{},'shadows':{}}
    for role,t in [('Walk2',.075),('Attack',.272),('Attack',.442),('Dead',0)]:
        pal=palette(m,role,t);pos=[a.skin(pal) for a in src];rng=np.random.default_rng(19)
        for sl in range(4):
            samples=surface_samples(pos[sl+4],src[sl+4].tri,3000,rng)
            for cl in range(sl+1):
                dx=signed_outside(samples,pos[cl],src[cl].tri)
                report['shadows'][f'{role} {t:.3f} S{sl} C{cl}']={r['descriptor']:dict(pct_over_unit=float((dx*r['model_scale']>1).mean()*100),p99_world=float(np.percentile(dx,99)*r['model_scale'])) for r in tier}
    results[version]=report
save(P/'review/parity-and-shadows.json',results)
