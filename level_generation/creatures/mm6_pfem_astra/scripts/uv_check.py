"""Audit the actual upload / painted static diagnostic against the frozen Blender triangles."""
from pathlib import Path
import numpy as np,sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import texture_quality as quality
when=sys.argv[1]
assert when in ('before','after')
for part in ['body','head']:
    file=P/'work'/(part+('_paint' if when=='after' else '_fitted')+'.glb')
    report=quality.measure(file, str(P/'review'/part) if when=='before' else None)
    m,=report['materials']
    a=np.load(P/f'work/{part}_uv.npz')
    doc,buf=quality.read_glb(file)
    primitive,=doc['meshes'][0]['primitives']
    idx=quality.accessor(doc,buf,primitive['indices']).astype(int).reshape(-1,3)
    def data(key): return quality.accessor(doc,buf,primitive['attributes'][key])[idx]
    uv=data('TEXCOORD_0').astype(float)
    uv[:,:,1]=1-uv[:,:,1]
    pos=data('POSITION')[:,:,[0,2,1]]*[1,-1,1]
    d=np.load(P/'work/bound.npz')
    expected=d['v'][d['tri'][a['which']]]
    assert np.array_equal(a['positions'],d['uploaded'][d['tri'][a['which']]])
    delta=np.abs(uv-a['uv']).max()
    assert delta<1e-6 and np.max(np.abs(pos-expected))<1e-6,(part,delta)
    area=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))*.5
    m['zero_area']=int((area<=1e-15).sum())
    m['median_px_m']=round(m['density_p50']/np.ptp(pos.reshape(-1,3),axis=0).max())
    m['min_uv_px2']=float(area.min()*m['texture']**2)
    print(part,m,flush=True)
    (P/f'review/{part}_{when}.json').write_text(json.dumps(report,indent=2))
    if when=='after': assert m==json.loads((P/f'review/{part}_before.json').read_text())['materials'][0]
    assert m['texture']==(1024 if part=='head' else 2048)
    if 'retired_uv_pct' in a:
        # S3 review requires leaving the removed temple charts vacant without repacking.
        assert part=='head' and len(idx)==4564 and abs(a['retired_uv_pct']-2.5201)<.0001
        assert m['atlas_pct']==64.2 and abs(area.sum()*100-64.22171)<.001
    else:
        assert m['atlas_pct']>=65
    assert m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3
    assert m['zero_area']==0 and m['spread']<=1.3
