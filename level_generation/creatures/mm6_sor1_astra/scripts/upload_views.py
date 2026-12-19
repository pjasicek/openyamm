"""Prepare the local four-view requests. Never submit them."""
from inputs import *
import subprocess
req=P/'requests'
flat=req/'views'
flat.mkdir(exist_ok=True,parents=True)
for path in sorted((P/'references_hd').glob('[01]*.png')):
    im=Image.open(path)
    body=int(path.name[:2])<5
    args=['magick',str(path),'-background','#808080','-alpha','remove','-alpha','off']
    if body:
        x,y,r,b=im.getchannel('A').point(lambda a:255 if a>=128 else 0).getbbox()
        args+=['-crop',f'{r-x}x{b-y}+{x}+{y}','+repage','-resize','x1490','-gravity','center','-extent','1024x1536']
        assert (r-x)*1490/(b-y)<1024
    dest=flat/path.name
    subprocess.run(args+['-strip','PNG24:'+str(dest)],check=True)
    view=Image.open(dest)
    assert view.mode=='RGB' and view.size==((1024,1536) if body else im.size)
    assert 'transparency' not in view.info
    print(path.name,view.size)
for name,order in [('body',[1,3,2,4]),('head',[6,8,9,10])]:
    refs=[next(flat.glob(f'{i:02}_*.png')) for i in order]
    data=dict(model_url=f'@file:work/{name}.glb',ai_model='meshy-7',enable_original_uv=True,
              enable_pbr=True,texture_resolution='4k',target_formats=['glb'],
              multiview_image_urls=['@file:'+str(view.relative_to(P)) for view in refs])
    assert (req/(name+'_prompt.txt')).stat().st_size>100
    (req/(name+'_retexture.json')).write_text(json.dumps(data,indent=2)+'\n')
