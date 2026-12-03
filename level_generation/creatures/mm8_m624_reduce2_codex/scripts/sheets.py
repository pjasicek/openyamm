"""Pair original-size viewer shots and make navigation sheets and image comparisons for the three painted tiers."""
import json
from pathlib import Path
from html import escape

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

p=Path(__file__).resolve().parents[1]
review=p/'review'
groups={
    'poses':[f'{pose}_{direction}' for pose in ('standing','walk','attack','hit') for direction in ('front','quarter','back')]+['strike','party'],
    'face':['head_front','head_quarter','head_profile','head_low','head_back'],
    'grips':[f'{side}{k}' for side in ('left','right') for k in (1,2,3)],
    'body':['torso','torso_back','coil','coil_above']
}
scores={}
index=['<!doctype html><meta charset="utf-8"><title>MM8 Naga second reduction</title>',
       '<style>body{font:16px system-ui;background:#1a1d21;color:#eee;margin:24px}a{color:#bcd8ff}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:16px}figure{margin:0}img{width:100%;height:auto}</style>',
       '<h1>MM8 Naga second reduction</h1><p>Installed on the left, deepest trial on the right. Select a pair for the full-size view. <a href="viewer/">Open the animated comparison</a>.</p>']
(review/'pairs').mkdir(exist_ok=True)
for group,names in groups.items():
    sheet=Image.new('RGB',(3*2*250,len(names)*201+26),(32,34,38))
    draw=ImageDraw.Draw(sheet)
    for k,tier in enumerate('abc'):
        name=['Naga','Naga Warrior','Naga Queen'][k]
        index.append(f'<h2>{name} · {group}</h2><section>')
        for side,tag in enumerate(('before','r20')):
            draw.text(((2*k+side)*250+3,6),f'{name} / '+('installed' if side==0 else 'trial'),fill='white')
        for r,view in enumerate(names):
            paths=[review/'shots'/f'naga_{tier}_{tag}_{view}.png' for tag in ('before','r20')]
            images=[Image.open(path).convert('RGB') for path in paths]
            w,h=images[0].size
            pair=Image.new('RGB',(w*2,h+24),(32,34,38))
            pd=ImageDraw.Draw(pair)
            for side,im in enumerate(images):
                assert im.size==(w,h)
                pair.paste(im,(w*side,24))
                pd.text((w*side+5,5),name+' / '+('installed' if side==0 else '11,477-triangle trial')+' / '+view,fill='white')
                x=(2*k+side)*250
                y=26+r*201
                sheet.paste(im.resize((250,184),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+4,y+185),view.replace('_',' '),fill='white')
            target=f'pairs/{tier}_{view}.jpg'
            pair.save(review/target,quality=95,subsampling=0)
            index.append(f'<figure><a href="{target}"><img loading="lazy" src="{target}" alt="{escape(name+" "+view)}"></a><figcaption>{escape(view.replace("_"," "))}</figcaption></figure>')
            a,b=[np.asarray(im.convert('L'),dtype=np.float32)/255 for im in images]
            ma,mb=gaussian_filter(a,1.5),gaussian_filter(b,1.5)
            va=gaussian_filter(a*a,1.5)-ma*ma
            vb=gaussian_filter(b*b,1.5)-mb*mb
            cov=gaussian_filter(a*b,1.5)-ma*mb
            ssim=(2*ma*mb+.0001)*(2*cov+.0009)/((ma*ma+mb*mb+.0001)*(va+vb+.0009))
            mask=np.ones((h,w),bool)
            mask[-80:,:370]=False
            rgb=[np.asarray(im,dtype=np.int16) for im in images]
            diff=np.abs(rgb[1]-rgb[0]).max(2)
            scores[f'{tier}_{view}']=dict(ssim=float(ssim[mask].mean()),diff_gt8=int((diff[mask]>8).sum()),max_delta=int(diff[mask].max()))
        index.append('</section>')
    sheet.save(review/f'{group}.jpg',quality=94)
(review/'index.html').write_text('\n'.join(index)+'\n')
(review/'gates/viewer_pixels.json').write_text(json.dumps(scores,indent=2)+'\n')
