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
checks={}
assert (work/'uv.blend').is_file()
manifest=P/'review/s3/freeze.json'
if '--verify' in sys.argv:
    frozen=json.loads(manifest.read_text())
    # Lead S2B keeps only the UV hashes. The rig, pose, uploads and paint all changed.
    for part in ('head','body'):
        name=f'work/{part}_uv.npz'
        assert hashlib.sha256((P/name).read_bytes()).hexdigest()==frozen[name],name
    print('Both UV archives match S2b.')
    sys.exit()
assert not manifest.exists()
for name in ['uv.blend','surface.npz','motion.npz','head_uv.npz','body_uv.npz']:
    checks[f'work/{name}']=hashlib.sha256((work/name).read_bytes()).hexdigest()
for part,order in [('body',[1,3,2,4]),('head',[6,8,9,10])]:
    refs=[]
    for number in order:
        original,=(P/'references_hd').glob(f'{number:02}_*.png')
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
    path=requests/f'{part}.json'
    path.write_text(json.dumps(spec,indent=2)+'\n')
    # Use the wrapper's local file expansion only. No submit, poll or balance calls.
    inputs=[]
    payload=expand_files(json.loads(path.read_text()),P,inputs)
    assert payload['model_url'].startswith('data:application/octet-stream;base64,')
    assert all(v.startswith('data:image/png;base64,') for v in payload['multiview_image_urls'])
    assert len(inputs)==5 and [int(Path(f['path']).name[:2]) for f in inputs[1:]]==order
    checks.update({f['path']:f['sha256'] for f in inputs})
    for item in [path,P/f'textures/m372_{part}_region_mask.png']:
        checks[str(item.relative_to(P))]=hashlib.sha256(item.read_bytes()).hexdigest()
    print(path,refs)
checks["textures/m372_ramps.json"]=hashlib.sha256((P/"textures/m372_ramps.json").read_bytes()).hexdigest()
manifest.write_text(json.dumps(checks,indent=2)+'\n')
