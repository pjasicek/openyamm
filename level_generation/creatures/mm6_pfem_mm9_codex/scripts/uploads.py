from surface import *
import json
from PIL import Image

glb,v,t = sculpt()
assembled = '--assembled' in sys.argv
if assembled:
    mesh=np.load(P/'work/assembled.npz');v,t=mesh['v'],mesh['t']
n = normals(v,t)
layout=np.load(P/'work'/('assembled-layout.npz' if assembled else 'layout.npz'))
for region in ['body','head']:
    if assembled and region=='head':continue
    tag=region+'-fitted' if assembled else region
    selection = layout['head'] if region=='head' else np.ones(len(t),bool)
    uv=layout['uv'].copy()
    if region=='body':
        uv[layout['head']] = .001
    g,_,_=sculpt()
    g.j['meshes'][0]['primitives']=[primitive(g,v,t[selection],uv[selection],n)]
    g.compact();g.save(P/'work'/f'{tag}-upload.glb')
    opts={'model_url':f'@file:work/{tag}-upload.glb','ai_model':'meshy-7','enable_original_uv':True,
          'enable_pbr':True,'texture_resolution':'4k','target_formats':['glb']}
    if region=='body':
        sheet=Image.open(P/'references_hd/turnaround.png')
        # Halfway across each gap, to retain both hands of the front and back figures.
        cuts=[0,.282,.488,.766,1]
        images=[]
        for i,(l,r) in enumerate(zip(cuts,cuts[1:])):
            crop=sheet.crop((round(l*sheet.width),0,round(r*sheet.width),sheet.height))
            crop.save(P/f'references_hd/paint-view-{i}.png')
            images.append(f'@file:references_hd/paint-view-{i}.png')
        opts['multiview_image_urls']=images
    else:
        sheet=Image.open(P/'references_hd/head.png')
        crop=sheet.crop((2,2,sheet.width//3-2,sheet.height-2));crop.save(P/'references_hd/paint-face.png')
        opts['image_style_url']='@file:references_hd/paint-face.png'
    (P/f'requests/{tag}-paint.json').write_text(json.dumps(opts,indent=2)+'\n')
