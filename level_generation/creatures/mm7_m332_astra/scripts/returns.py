"""Verify the frozen job inputs and both original-UV returns before using the paint."""
from pathlib import Path
import numpy as np,sys,json,hashlib
from PIL import Image
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import texture_quality as quality
def check(path,digest):
    assert hashlib.sha256((P/path).read_bytes()).hexdigest()==digest,path
for name,digest in json.loads((P/'review/freeze.json').read_text()).items():check(name,digest)
jobs=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']
assert set(jobs)=={'head','body'}
for name,item in jobs.items():
    assert item['status']=='SUCCEEDED' and item['consumed_credits']==10
    for d in item['downloads'].values():check(d['path'],d['sha256'])
    for k in ('base_color','normal','roughness','metallic'):
        size=4096 if k in ('base_color','normal') else 2048
        assert Image.open(P/f'meshy/{name}/texture_urls_0_{k}.png').size==(size,size)
    path=P/f'meshy/{name}/model_urls_glb.glb'
    report=quality.measure(path)
    doc,buf=quality.read_glb(path)
    prim,=doc['meshes'][0]['primitives']
    idx=quality.accessor(doc,buf,prim['indices']).astype(int).reshape(-1,3)
    uv=quality.accessor(doc,buf,prim['attributes']['TEXCOORD_0'])[idx].copy()
    uv[:,:,1]=1-uv[:,:,1]
    expected=np.load(P/f'work/{name}_uv.npz')['uv']
    m,=report['materials']
    print(name,m,'layout',abs(uv-expected).max())
    report['max_uv_error']=float(abs(uv-expected).max())
    assert report['max_uv_error']<1e-6
    (P/f'review/{name}_return.json').write_text(json.dumps(report,indent=2))
