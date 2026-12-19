"""Local request manifests and neutral-background HD references. Never access a service."""
from inputs import *
import hashlib
requests=P/'requests'
references=requests/'references'
references.mkdir(exist_ok=True,parents=True)
checks={}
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
        assert np.ptp(np.nonzero(fg)[0])+1==json.loads((P/'work/inputs.json').read_text())['occupied_height_px'][original.name]
        refs.append('@file:'+str(out.relative_to(P)))
    model=requests/(part+'.glb')
    spec=dict(model_url='@file:'+str(model.relative_to(P)),ai_model='meshy-7',enable_original_uv=True,
              enable_pbr=True,texture_resolution='4k',target_formats=['glb'],multiview_image_urls=refs)
    path=requests/f'{part}_retexture.json'
    path.write_text(json.dumps(spec,indent=2)+'\n')
    for item in [spec['model_url'],*refs]:
        f=P/item.removeprefix('@file:')
        checks[str(f.relative_to(P))]=hashlib.sha256(f.read_bytes()).hexdigest()
    print(path,refs)
checks['work/s3a/uv.blend']=hashlib.sha256((work/'uv.blend').read_bytes()).hexdigest()
(P/'review/s3a/freeze.json').write_text(json.dumps(checks,indent=2))
