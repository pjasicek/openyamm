"""Same glTF projection at the lip and throat, without the studio shadows."""
from studio import *
from sheets import Glb
from scipy.ndimage import map_coordinates
pictures=[]
for angle in (0,25):
    for path in (P/'export/mm6_dru1_astra_v1.glb',w/'s4b/stage3_candidate.glb'):
        glb=Glb(path)
        pr=glb.json['meshes'][0]['primitives'][1]
        m=glb.json['materials'][pr['material']]
        image=np.array(img(glb,m['pbrMetallicRoughness']['baseColorTexture']['index']))
        v=glb.accessor(pr['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
        t=glb.accessor(pr['indices']).astype(int).reshape(-1,3)
        coords=glb.accessor(pr['attributes']['TEXCOORD_0'])[t]
        q,_=camera(v,angle,(0,-.052,1.526),dist=1.45)
        p=q[t]*[1240/.214,-1240/.214,-1]+[360,620-755,6]
        u,b=[buffer(p,f,720,425)*1024-.5 for f in coords.transpose(2,0,1)]
        rgb=np.stack([map_coordinates(c,[b,u],order=1) for c in image.transpose(2,0,1)],-1)
        assert rgb[100:180,310:410,0].mean()>115
        pic=Image.fromarray(rgb)
        ImageDraw.Draw(pic).text((12,8),f'{angle}°   /   '+('S4' if path.parent==P/'export' else 'S4b')+'   /   base colour',fill='white',
                                 font=ImageFont.truetype('DejaVuSans-Bold.ttf',18),stroke_width=2,stroke_fill='#31261c')
        pictures.append(pic)
mosaic(pictures,2,'s4b/paint_check')
