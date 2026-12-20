"""Audit the actual upload against the frozen Blender triangles."""
from pathlib import Path
import numpy as np,sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import texture_quality as quality
from frozen import layout
review=P/'review/s3'
d=np.load(P/'work/surface.npz')
V,T,tags=d['v']/1000,d['tri'],d['tag']
chosen=[]
for part in ['body','head']:
    file=P/'requests'/f'{part}.glb'
    report=quality.measure(file,str(review/part))
    m,=report['materials']
    a=layout(part)
    doc,buf=quality.read_glb(file)
    primitive,=doc['meshes'][0]['primitives']
    idx=quality.accessor(doc,buf,primitive['indices']).astype(int).reshape(-1,3)
    def data(key): return quality.accessor(doc,buf,primitive['attributes'][key])[idx]
    uv=data('TEXCOORD_0').astype(float)
    uv[:,:,1]=1-uv[:,:,1]
    pos=data('POSITION')[:,:,[0,2,1]]*[1,-1,1]
    assert not doc.get('animations') and not doc.get('skins') and len(doc['meshes'])==1
    chosen.extend(a['which'])
    expected=V[T[a['which']]]
    delta=np.abs(uv-a['uv']).max()
    assert delta<1e-6 and np.max(np.abs(pos-expected))<1e-6,(part,delta)
    area=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))*.5
    m['zero_area']=int((area<=1e-15).sum())
    m['median_px_m']=round(m['density_p50']/np.ptp(pos.reshape(-1,3),axis=0).max())
    m['min_uv_px2']=float(area.min()*m['texture']**2)
    if part=='head':
        pa,pb,pc=pos.transpose(1,0,2)
        physical=.5*np.linalg.norm(np.cross(pa-pc,pb-pc),axis=1)
        density=m['texture']*np.sqrt(area/physical)
        for label,mask in [('face',a['tags']=='Face'),('other',a['tags']!='Face')]:
            m[label+'_px_m']=round(quality.weighted_percentile(density[mask],physical[mask],50))
            m[label+'_area_px_m']=round(m['texture']*np.sqrt(area[mask].sum()/physical[mask].sum()))
    print(part,m,flush=True)
    (review/f'{part}_quality.json').write_text(json.dumps(report,indent=2)+'\n')
    assert m['texture']==(1024 if part=='head' else 2048) and m['zero_area']==0
    assert min(m['atlas_pct'],100*area.sum())>=65 and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3
    if part=='head':
        assert min(m['face_px_m'],m['face_area_px_m'])>=2300 and m['face_px_m']>m['other_px_m']
assert sorted(chosen)==list(range(len(T)))
