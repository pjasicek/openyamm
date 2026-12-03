"""Pair the standard viewer captures in camera order and score the identical views."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

p = Path(__file__).resolve().parents[1]
review = p/'review'
groups = {
    'poses':[f'{pose}_{view}' for pose in ('standing','walking','attack') for view in ('front','quarter','back')],
    'heads':[f'head{i}' for i in range(1,6)]+['head5_profile','jaws_low'],
    'body':['neck_roots','foot','tail','flank','belly','party']
}

def ssim(a,b):
    # Same 1.5 px Gaussian window and constants as the Hydra reduction's compare_ladder.py.
    ma,mb = gaussian_filter(a,1.5),gaussian_filter(b,1.5)
    va = gaussian_filter(a*a,1.5)-ma*ma
    vb = gaussian_filter(b*b,1.5)-mb*mb
    cov = gaussian_filter(a*b,1.5)-ma*mb
    return float(np.mean((2*ma*mb+.0001)*(2*cov+.0009)/((ma*ma+mb*mb+.0001)*(va+vb+.0009))))

scores = {}
for group,names in groups.items():
    out = Image.new('RGB',(6*310+16,len(names)*252+28),(30,33,37))
    draw = ImageDraw.Draw(out)
    for col,tier in enumerate('abc'):
        for side,tag in enumerate(('before','r20')):
            x = col*628+side*310
            title = ['Fire','Air','Chaos'][col]+' Hydra  /  '+['installed','trial'][side]
            draw.text((x+4,6),title,fill=(245,235,214))
        for row,name in enumerate(names):
            imgs = []
            for side,tag in enumerate(('before','r20')):
                im = Image.open(review/'shots'/f'm266_{tier}_{tag}_{name}.png').convert('RGB')
                imgs.append(im)
                x,y = col*628+side*310,row*252+28
                out.paste(im.resize((310,228),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+4,y+231),name.replace('_',' '),fill=(234,235,235))
            if tier == 'a' and name == 'belly':
                pair = Image.new('RGB',(imgs[0].width*2,imgs[0].height))
                pair.paste(imgs[0],(0,0))
                pair.paste(imgs[1],(imgs[0].width,0))
                pair.save(review/'walking_belly.png')
            # The revision badge occupies the bottom left of the render.
            a,b = [np.asarray(im.convert('L'),dtype=np.float32)[:700]/255 for im in imgs]
            aa,bb = [np.asarray(im,dtype=np.int16)[:700] for im in imgs]
            score = ssim(a,b)
            scores[f'{tier}_{name}'] = dict(ssim=round(score,6),
                changed_px_over_8=int((np.max(np.abs(aa-bb),axis=2)>8).sum()))
    out.save(review/f'{group}.jpg',quality=93)
(review/'gates/viewer_pixels.json').write_text(json.dumps(scores,indent=2)+'\n')
