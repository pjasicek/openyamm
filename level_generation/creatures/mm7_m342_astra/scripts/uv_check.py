"""Audit the local GLBs with the shared texture quality measurements."""
import sys,json,io,numpy as np
from PIL import Image
from pathlib import Path
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.path.insert(0,str(P.parent/'claude_shared'))
import texture_quality as quality
out=P/'review/s2c'
density={'body':json.loads((P/'review/s2b/body_quality.json').read_text())['materials'][0]['median_px_m']}
for name in ('head',):
    size=4096
    path=(P/'requests')/(name+'.glb')
    report=quality.measure(path,str(work/name))
    doc,buf=quality.read_glb(path)
    assert 'skins' not in doc and 'animations' not in doc
    image,=doc['images']
    view=doc['bufferViews'][image['bufferView']]
    start=view.get('byteOffset',0)
    with Image.open(io.BytesIO(buf[start:start+view['byteLength']])) as bitmap:
        r,g,b,a=bitmap.convert('RGBA').getextrema()
        assert r==g==b and r[0]==r[1] and 0<r[0]<255 and a==(255,255)
        report['neutral_rgb']=[r[0],g[0],b[0]]
    prim,=doc['meshes'][0]['primitives']
    assert not {'JOINTS_0','WEIGHTS_0','COLOR_0'}.intersection(prim['attributes'])
    idx=quality.accessor(doc,buf,prim['indices']).astype(int).reshape(-1,3)
    uv=quality.accessor(doc,buf,prim['attributes']['TEXCOORD_0'])[idx].copy()
    uv[:,:,1]=1-uv[:,:,1]
    d=np.load(work/f'{name}_uv.npz')
    assert np.abs(uv-d['uv']).max()<1e-6 and np.linalg.det(uv[:,1:]-uv[:,:1]).min()>0
    m,=report['materials']
    density[name]=m['median_px_m']=round(m['density_p50']/np.ptp(d['positions'].reshape(-1,3),axis=0).max())
    print(name,m)
    (out/f'{name}_quality.json').write_text(json.dumps(report,indent=2))
    assert m['texture']==size and m['atlas_pct']>=65 and m['fragment_surface_pct']<=3
    assert m['stretch_p90']<=1.5
assert density['head']>density['body']
