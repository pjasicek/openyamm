"""Verify the correspondence before taking any paint off the two static Meshy returns."""
import json,sys,hashlib
import numpy as np
from PIL import Image
from texels import P,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
import texture_quality as quality

def corners(path):
    doc,buf=quality.read_glb(path)
    mesh,=doc['meshes']
    p,=mesh['primitives']
    assert len(doc['materials'])==1 and not doc.get('animations') and not doc.get('skins')
    idx=quality.accessor(doc,buf,p['indices']).astype(int).reshape(-1,3)
    return [quality.accessor(doc,buf,p['attributes'][key])[idx] for key in ('POSITION','TEXCOORD_0')]

for path,expected in json.loads((P/'review/s3/freeze.json').read_text()).items():
    assert hashlib.sha256((P/path).read_bytes()).hexdigest()==expected
jobs=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']
results={}
for part in sys.argv[1:] or ['head','body']:
    job=jobs[part]
    assert job['status']=='SUCCEEDED' and job['consumed_credits']<=30
    assert job['request']==json.loads((P/f'requests/{part}_retexture.json').read_text())
    for item in [*job['inputs'],*job['downloads'].values()]:
        assert hashlib.sha256((P/item['path']).read_bytes()).hexdigest()==item['sha256']
    def path(name):return P/job['downloads'][name]['path']
    up=corners(P/f'work/{part}.glb')
    down=corners(path('model_urls_glb'))
    # Meshy returns each part independently centred and uniformly scaled to a two-unit box.
    half=np.ptp(up[0],axis=(0,1)).max()/2
    centre=(up[0].min((0,1))+up[0].max((0,1)))/2
    error=[float(abs(up[0]-(down[0]*half+centre)).max()),float(abs(up[1]-down[1]).max())]
    print(part,error,flush=True)
    assert max(error)<1e-6
    results[part]=dict(scale=float(half),centre=centre.tolist(),task=job['task_id'],credits=job['consumed_credits'],triangles=len(up[0]),
        max_position_error=error[0],max_uv_error=error[1],verified_files=len(job['inputs'])+len(job['downloads']))
    a=np.load(P/f'work/{part}_uv.npz')
    labels=a['tags']
    face,xyz,inside=sample(part,1024)
    col=Image.open(path('texture_urls_0_base_color')).convert('RGB')
    assert col.size==(4096,4096)
    im=col.resize((1024,1024),Image.Resampling.LANCZOS)
    im.save(P/f'work/{part}_draw.png')
    for label in sorted(set(labels)):
        print(label,np.mean(np.asarray(im)[(labels==label)[face]&inside],axis=0).round())
(P/'review/s3/returns.json').write_text(json.dumps(results,indent=2))
