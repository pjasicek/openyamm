"""Audit the actual upload / painted static diagnostic against the frozen Blender triangles."""
from pathlib import Path
import numpy as np,sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import texture_quality as quality
when=sys.argv[1]
assert when in ('before','after')
for part in sys.argv[2:] or ['body','head']:
    file=P/'work'/(part+('_paint' if when=='after' else '')+'.glb')
    report=quality.measure(file, str(P/'review/s3'/part) if when=='before' else None)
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
    assert np.array_equal(a['positions'],expected)
    delta=np.abs(uv-a['uv']).max()
    assert delta<1e-6 and np.max(np.abs(pos-expected))<1e-6,(part,delta)
    area=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))*.5
    m['zero_area']=int((area<=1e-15).sum())
    m['median_px_m']=round(m['density_p50']/np.ptp(pos.reshape(-1,3),axis=0).max())
    m['min_uv_px2']=float(area.min()*m['texture']**2)
    if part=='body':
        x,y,z=pos.mean(1).T
        cloth=(a['tags']=='Tabard')&(y<-.08)&(abs(x)<.1)&(z>1.125)&(z<1.35)
        e,f=(pos[:,1:]-pos[:,:1]).transpose(1,0,2)
        surface=np.linalg.norm(np.cross(e,f),axis=1)*.5
        density=m['texture']*np.sqrt(area.sum()/surface.sum())
        serpent=m['texture']*np.sqrt(area[cloth].sum()/surface[cloth].sum())
        m.update(mean_px_m=density,serpent_px_m=serpent,serpent_ratio=serpent/density)
    print(part,m,flush=True)
    (P/'review'/('s4c' if when=='after' else 's3')/f'{part}_{when}.json').write_text(json.dumps(report,indent=2))
    if when=='after':
        prev=json.loads((P/f'review/s3/{part}_before.json').read_text())['materials'][0]
        for k in ('atlas_pct','triangles','min_uv_px2','islands','zero_area'):
            assert m[k]==prev[k]
    assert m['texture']==(1024 if part=='head' else 2048)
    assert m['atlas_pct']>=65
    assert m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3
    assert m['zero_area']==0
    if part=='body':assert m['serpent_ratio']>=1.3
