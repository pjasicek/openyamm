"""Prepare the two static Meshy-7 requests from the checked A masters."""
from inputs import *
from PIL import ImageOps
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
state=json.loads((P/'creature_3d_progress.json').read_text())
assert not state['meshy']['jobs'] and state['meshy']['credit_limit']>=20
for r in state['references_hd']:assert digest(P/r['path'])==r['sha256']
lock=out/'s3/freeze.json'
assert not lock.exists()
requests=P/'requests'
requests.mkdir(exist_ok=True)
checks={}
for part,order in [('head',[6,8,9,10]),('body',[1,3,2,4])]:
    refs=[]
    for number in order:
        original,=(P/'references_hd').glob(f'{8 if number==10 else number:02}_*.png')
        im=Image.open(original).convert('RGBA')
        if number==10:im=ImageOps.mirror(im)
        a=np.array(im)
        # Match the checked silhouette, omitting the transparent fringe.
        rgb=np.where(a[:,:,3:]>=128,a[:,:,:3],128).astype('uint8')
        dest=work/f'view_{number:02}.png'
        Image.fromarray(rgb).save(dest)
        refs.append('@file:'+str(dest.relative_to(P)))
    spec=dict(model_url=f'@file:work/{part}.glb',ai_model='meshy-7',enable_original_uv=True,
              enable_pbr=True,texture_resolution='4k',target_formats=['glb'],multiview_image_urls=refs)
    path=requests/f'{part}_retexture.json'
    path.write_text(json.dumps(spec,indent=2)+'\n')
    for f in [path,work/f'{part}_uv.npz',work/f'{part}.glb',*[P/r[6:] for r in refs]]:
        checks[str(f.relative_to(P))]=digest(f)
for name in ['uv.blend','bound.npz','stage2.blend']:checks['work/'+name]=digest(work/name)
lock.write_text(json.dumps(checks,indent=2))
