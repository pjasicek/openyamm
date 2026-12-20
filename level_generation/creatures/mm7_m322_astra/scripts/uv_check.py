"""Audit open uploads and final two-set preview on their actual UVs."""
from pathlib import Path
import numpy as np,sys,json,hashlib
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import texture_quality as quality
when=sys.argv[1]
assert when in ('before','after')
out=P/'review/s4'
w=P/'work'
d=np.load(w/'motion.npz')
for i,part in enumerate(['body','head']):
    painted=when=='after'
    file=w/'lod0.glb' if painted else w/f'{part}.glb'
    report=quality.measure(file,None if painted else str(out/part))
    m=report['materials'][i if painted else 0]
    a=np.load(w/f'{part}_uv.npz')
    doc,buf=quality.read_glb(file)
    primitive=doc['meshes'][0]['primitives'][i if painted else 0]
    idx=quality.accessor(doc,buf,primitive['indices']).astype(int).reshape(-1,3)
    def data(key): return quality.accessor(doc,buf,primitive['attributes'][key])[idx]
    uv=data('TEXCOORD_0')
    uv[:,:,1]=1-uv[:,:,1]
    pos=data('POSITION')[:,:,[0,2,1]]*[1,-1,1]
    tri=d['tri'][a['which']]
    expected=d['v'] if painted else np.load(w/'surface.npz')['v']/1000
    assert np.array_equal(a['positions'],d['v'][tri])
    assert np.max(abs(uv-a['uv']))<1e-6 and np.max(abs(pos-expected[tri]))<1e-6
    area=np.linalg.det(uv[:,1:]-uv[:,:1])*.5
    m['zero_area']=int((abs(area)<=1e-15).sum())
    m['min_uv_px2']=float(abs(area).min()*m['texture']**2)
    m['file_sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
    if part=='head':
        face=quality.islands(uv,pos)[a['front']]
        m['portrait_triangles']=len(face)
        assert np.ptp(face)==0
    print(part,m,flush=True)
    (out/f'{part}_{when}.json').write_text(json.dumps(m,indent=2))
    assert m['texture']==(1024 if part=='head' else 2048)
    assert m['atlas_pct']>=65 and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3
    assert m['zero_area']==0 and m['spread']<=1.3 and (area>0).all()
    assert abs(m['atlas_pct']-m['uv_sum_pct'])<=.11
