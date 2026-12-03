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
for version,source in [('before',OLD),('after',OUT)]:
    path=P/f'work/stage/roots/{version}/worlds/mm6/models/mm6_bat.glb'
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
    # Pick the skin points physically joining the separate wing-sheet components to the body at bind.
    a=src[0];v,inv,rev=np.unique(a.xyz.round(6),axis=0,return_index=True,return_inverse=True)
    tr=rev[a.tri];e=np.vstack([tr[:,[0,1]],tr[:,[1,2]]]);_,lab=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(v),len(v))),directed=False)
    groups=sorted(np.unique(lab),key=lambda l:-np.count_nonzero(lab==l))
    body=inv[lab==groups[0]];tree=cKDTree(a.xyz[body])
    roots=[]
    for group in groups[1:3]:
        wing=inv[lab==group];near=wing[abs(a.xyz[wing,0])<.17];dist,ix=tree.query(a.xyz[near])
        chosen=np.argsort(dist)[:min(12,len(near))]
        assert len(chosen)>0
        roots.append((near[chosen],body[ix[chosen]]))
    for role in m.clips:
        end=m.clip_times(role)[-1];times=np.unique(np.r_[np.linspace(0,end,round(96*end)+1),.393 if role=='Attack' else 0])
        bounds=[[] for _ in src];gaps=[[],[]]
        for t in times:
            pal=palette(m,role,t)
            pos=[a.skin(pal) for a in src]
            for i,v in enumerate(pos):bounds[i].append([v[:,1].min(),v[:,1].max()])
            for i,(r,b) in enumerate(roots):gaps[i].append(np.linalg.norm(pos[0][r]-pos[0][b],axis=1))
        report['ranges'][role]=dict(all_lods_minmax_world={r['descriptor']:[[np.min(b,axis=0)[0]*r['model_scale'],np.max(b,axis=0)[1]*r['model_scale']] for b in bounds] for r in tier},
           sheet_root_nearest_and_p90_gap_mm=[[1000*np.max(np.min(gg,axis=1)),1000*np.percentile(gg,90)] for gg in gaps])
    for t in [0,.24,.49]:
        pal=palette(m,'Fly',t);pos=[a.skin(pal) for a in src];rng=np.random.default_rng(19)
        for sl in range(4):
            samples=surface_samples(pos[sl+4],src[sl+4].tri,3000,rng)
            for cl in range(sl+1):
                dx=signed_outside(samples,pos[cl],src[cl].tri)
                report['shadows'][f'{t:.2f} S{sl} C{cl}']={r['descriptor']:dict(pct_over_unit=float((dx*r['model_scale']>1).mean()*100),p99_world=float(np.percentile(dx,99)*r['model_scale'])) for r in tier}
    results[version]=report
save(P/'review/parity-and-shadows.json',results)
