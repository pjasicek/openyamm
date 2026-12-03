"""One-pixel-per-pixel crops of every matched pose, centered on the actor's occupied rows."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1];r=P/'review'
roles=['standing','walking','attack_melee','attack_ranged','hit','face']
def bbox(im):
    x=np.asarray(im)
    # Canvas background is blue-grey. Skin and cloth occupy the central region of each viewport.
    h,w=x.shape[:2];zone=x[h//10:9*h//10,w//3:2*w//3]
    mask=(zone.max(2)-zone.min(2)>13)&((zone[:,:,0].astype(int)>zone[:,:,2].astype(int)+12)|(zone[:,:,1].astype(int)>zone[:,:,2].astype(int)+14))
    ys,xs=np.where(mask)
    return (int(np.median(xs)+w//3),int(np.median(ys)+h//10)) if len(xs)>20 else (w//2,h//2)
for tier in range(349,358):
    for group in range(2):
        out=Image.new('RGB',(3*255,2*248),'#242529');d=ImageDraw.Draw(out)
        for ix,role in enumerate(roles[group*3:group*3+3]):
            im=Image.open(r/f'matched/{tier}_{role}.png').convert('RGB');w,h=im.size
            for side in range(2):
                half=im.crop((side*w//2,0,(side+1)*w//2,h));cx,cy=bbox(half)
                if role=='face':
                    cx,cy=((int(half.width*.35),int(h*.335)) if side==0 else (int(half.width*.46),int(h*.32)))
                crop=half.crop((cx-126,cy-113,cx+127,cy+112));y=side*248
                out.paste(crop,(ix*255,y+20));d.text((ix*255+5,y+3),f"{tier}  {role}  {['before','candidate'][side]}",fill='white')
        out.save(r/f'sheets/native_{tier}_{group}.jpg',quality=97)
