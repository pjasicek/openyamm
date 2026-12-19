"""Validate both offline requests and record the precise files for any later paint work."""
from inputs import *
import hashlib
out=P/'review/s3'
files=[work/'uv.blend']
total=0
for name,order in [('body',[1,3,2,4]),('head',[6,8,9,10])]:
    path=P/'requests'/(name+'_retexture.json')
    data=json.loads(path.read_text())
    refs=data.pop('multiview_image_urls')
    model=data.pop('model_url')
    assert model==f'@file:work/{name}.glb'
    assert data==dict(ai_model='meshy-7',enable_original_uv=True,enable_pbr=True,
                      texture_resolution='4k',target_formats=['glb'])
    assert len(refs)==4
    for i,link in zip(order,refs):
        assert link.startswith(f'@file:requests/views/{i:02}_')
        file=P/link[6:]
        with Image.open(file) as im:
            assert im.mode=='RGB' and 'transparency' not in im.info
            assert np.max(abs(np.array(im.getpixel((0,0)))-128))<3
            im.load()
        files.append(file)
    glb=P/model[6:]
    m=Glb(glb)
    q=json.loads((out/(name+'_quality.json')).read_text())
    primitive,=m.json['meshes'][0]['primitives']
    assert len(m.json['images'])==len(m.json['materials'])==1 and 'skins' not in m.json
    n=m.json['accessors'][primitive['indices']]['count']//3
    assert n==q['triangles']
    total+=n
    files.extend([glb,work/(name+'_uv.npz'),path,P/'requests'/(name+'_prompt.txt'),out/(name+'_regions.png')])
    print(name,n,'triangles,',len(refs),'references OK')
assert total==11966
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for name,expected in json.loads((out/'frozen.json').read_text()).items():
    assert sha(work/'s2'/name)==expected
check=out/'paint_inputs.sha256'
manifest=''.join(f'{sha(f)}  {f.relative_to(P)}\n' for f in files)
if check.exists():assert check.read_text()==manifest
else:check.write_text(manifest)
print('Frozen rig and local inputs verified')
