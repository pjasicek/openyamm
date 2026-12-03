"""Publish paired cull-on renders at switch size and nearest-neighbour detail, with per-camera scores."""
import csv
import hashlib
import sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
project=Path(__file__).resolve().parents[2]
w=project/'work/review1';out=project/'review/review1'
forms=[('spread','Standing',.35),('reverse','Walking',.35),('strike','Attack',1.181),('palm','Cast',1.09),('fold','Dead',0)]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
def read(file,size,box):
    image=Image.open(file).convert('RGBA')
    if box:image=image.crop(box)
    data=np.asarray(image.resize((size,size),Image.Resampling.LANCZOS),dtype=float)
    a=data[:,:,3:]/255
    return data[:,:,:3]*a+np.array([120,120,128])*(1-a),a[:,:,0]>.5
def panel(arr):
    return Image.fromarray(arr.clip(0,255).astype('u1'))
def score(source,folder,views,tier,writing,canonical):
  sha=hashlib.sha256(source.read_bytes()).hexdigest()
  for level,size in enumerate((450,180,72),1):
    enlarged=1 if size==450 else 2 if size==180 else 4
    h=max(size,size*enlarged)+28
    width=size*3+size*enlarged*2+36
    sheet=Image.new('RGB',(width,h*len(views)+28),(30,34,40));ink=ImageDraw.Draw(sheet)
    ink.text((7,5),f'{source.stem}   {tier}   L{level-1} / L{level}   {size} px   |   previous   /   next   /   RGB difference x3   /   next {enlarged}x   /   contour {enlarged}x',font=font)
    for i,(view,role,t) in enumerate(views):
        box=None
        if canonical:
            bounds=Image.open(w/'posed'/f'signed-{tier}'/f'lod0_{view}.png').getchannel('A').getbbox()
            x0,y0,x1,y1=bounds;side=max(x1-x0,y1-y0)+2
            left=(x0+x1-side)//2;top=(y0+y1-side)//2
            box=(left,top,left+side,top+side)
        a,ma=read(folder/f'lod{level-1}_{view}.png',size,box);b,mb=read(folder/f'lod{level}_{view}.png',size,box)
        union=ma|mb
        assert union.any(),(folder,view,level)
        diff=np.abs(a-b)
        outline=100*(ma^mb).sum()/union.sum()
        color=diff.mean(axis=2)[union].mean()
        yy,xx=np.where(union)
        writing.writerow([source.stem,sha,tier,role,t,view,level-1,level,size,np.ptp(xx)+1,np.ptp(yy)+1,outline,color])
        contour=np.full_like(a,35);contour[ma&mb]=[115,123,128];contour[ma&~mb]=[255,92,42];contour[mb&~ma]=[49,202,255]
        y=28+i*h; x=4
        ink.text((5,y),f'{role} {t:.3f}s   {view}   {outline:.2f}% / {color:.2f} RGB',font=font)
        for im,scale in [(panel(a),1),(panel(b),1),(panel(diff*3),1),(panel(b),enlarged),(panel(contour),enlarged)]:
            if scale>1:im=im.resize((size*scale,)*2,Image.Resampling.NEAREST)
            sheet.paste(im,(x,y+21));x+=im.width+4
    if canonical:sheet.save(out/f'{source.stem}-{tier}-L{level}.png')
def generate(sources):
 with (out/'pose-scores.csv').open('w') as stream:
    writer=csv.writer(stream);writer.writerow(['source','sha256','skin','role','seconds','camera','mate','level','fit_px','outline_width_px','outline_height_px','outline_pct','rgb_difference'])
    for source in sources:
        for tier in range(556,559):
            score(source,w/'posed'/f'{source.stem}-{tier}',forms,tier,writer,True)
        score(source,w/'references'/source.stem if source.stem in ('signed','december') else w/'map-audit'/source.stem,
              [(v,'Standing',0) for v in ['front','q34','side']],'shared',writer,False)
if __name__=='__main__':generate(list(map(Path,sys.argv[1:])))
