"""Local request manifests and neutral-background HD references. Never access a service."""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parents[2]/'tools'))
from creature_meshy import expand_files
work=P/'work'
import hashlib
requests=P/'requests'
references=requests/'references'
references.mkdir(exist_ok=True,parents=True)
state=json.loads((P/'creature_3d_progress.json').read_text())
assert state['creature_3d_identity']=='mm7:m332' and state['meshy']==dict(jobs={},credit_limit=60)
assert not (work/'uv.blend').exists()
assert sum(r['samples'] for r in json.loads((P/'review/uv_rig.json').read_text()).values())==647
for part in ('head','body'):
    m,=json.loads((P/f'review/{part}_quality.json').read_text())['materials']
    assert m['atlas_pct']>=65 and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3
    assert part=='head' or m['spread']<=1.3
    assert json.loads((P/f'review/{part}_overlap.json').read_text())['overlaps']==0
checks=dict(state['frozen_stage2b'])
for key,digest in checks.items():
    assert hashlib.sha256((P/key).read_bytes()).hexdigest()==digest
(work/'mapped.blend').rename(work/'uv.blend')
for name in ['uv.blend','bound.npz','head_uv.npz','body_uv.npz']:
    checks[f'work/{name}']=hashlib.sha256((work/name).read_bytes()).hexdigest()
for part,order in [('body',[1,3,2,4]),('head',[6,7,10,9])]:
    refs=[]
    for number in order:
        original,=(P/'references_hd').glob(f'{number:02}_*.png')
        expected=state['references_hd'][original.name]['sha256']
        assert hashlib.sha256(original.read_bytes()).hexdigest()==expected
        a=np.array(Image.open(original).convert('RGBA'))
        # Silhouette threshold from the master gate. Reject the red fringe and transparent glow.
        fg=a[:,:,3]>=128
        out=references/original.name
        rgb=np.where(fg[:,:,None],a[:,:,:3],128).astype('uint8')
        Image.fromarray(rgb).save(out)
        assert np.array_equal(np.array(Image.open(out)),rgb)
        assert fg.any() and not fg.all()
        refs.append('@file:'+str(out.relative_to(P)))
    model=requests/(part+'.glb')
    spec=dict(model_url='@file:'+str(model.relative_to(P)),ai_model='meshy-7',enable_original_uv=True,
              enable_pbr=True,texture_resolution='4k',target_formats=['glb'],multiview_image_urls=refs)
    path=requests/f'{part}_retexture.json'
    path.write_text(json.dumps(spec,indent=2)+'\n')
    # Use the wrapper's local file expansion only. No submit, poll or balance calls.
    inputs=[]
    payload=expand_files(json.loads(path.read_text()),P,inputs)
    assert payload['model_url'].startswith('data:application/octet-stream;base64,')
    assert all(v.startswith('data:image/png;base64,') for v in payload['multiview_image_urls'])
    assert len(inputs)==5 and [int(Path(f['path']).name[:2]) for f in inputs[1:]]==order
    checks.update({f['path']:f['sha256'] for f in inputs})
    for item in [path]:
        checks[str(item.relative_to(P))]=hashlib.sha256(item.read_bytes()).hexdigest()
    print(path,refs)
(P/'review/freeze.json').write_text(json.dumps(checks,indent=2)+'\n')
