"""Show the accepted references and the lit Standing renders without shrinking the guard."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
P=Path(__file__).resolve().parents[1]
folder=P/'review/s3'
paper=(36,40,47)
def lit(key):
    im=Image.open(P/f'work/lit/{key}.png').convert('RGBA')
    x,y,a,b=im.getbbox()
    if key[1:] in ('front','turn','back','3','6','12'):
        assert min(x,y,im.width-a,im.height-b)>2,(key,(x,y,a,b))
    return im

def row(key,cells):
    W=sum(im.width+6 for name,im in cells)+6
    H=max(im.height for name,im in cells)
    page=Image.new('RGB',(W,H+52),(22,25,30))
    draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
    x=6
    for name,im in cells:
        draw.rectangle((x,46,x+im.width-1,H+45),fill=paper)
        page.paste(im,(x,46+(H-im.height)//2),im)
        draw.text((x+10,12),name,font=font,fill=(227,204,167))
        x+=im.width+6
    page.save(folder/(key+'.png'))

def trim(im,pad=21):
    x,y,a,b=im.getbbox()
    return im.crop((max(x-pad,0),0,min(im.width,a+pad),im.height))

def hd(i):
    return trim(Image.open(next((P/'references_hd').glob('%02d_*.png'%i))).convert('RGBA'))
def native(i,pal):
    file=P.parent/f'mm6_gua/native_variants/guastaa{i}_{pal}.png'
    a=np.array(Image.open(file).convert('RGBA'))
    a[(a[:,:,0]==0)&(a[:,:,1]>240)&(a[:,:,2]>240),3]=0
    im=trim(Image.fromarray(a),10)
    return im.resize((im.width*4,im.height*4),Image.Resampling.NEAREST)
for key,master,camera in [('front',1,0),('turn',0,1),('back',2,4)]:
    for j,k in enumerate('abc'):
        cells=[(f'Guard {k.upper()}    /    Standing',trim(lit(k+key))),
               (f'MM6    /    {748+j}    ×4',native(camera,748+j))]
        if j==0: cells.insert(0,(f'HD    /    {master:02d}',hd(master)))
        row(k+'_'+key,cells)
for key,j in [('face',6),('profile',7)]:
    row(key,[('HD    /    0'+str(j),hd(j)),('Guard A    /    Standing',trim(lit('a'+key)))])
for key in ['grip','hand','seam','nape','shoes','hem']:
    row(key,[('Guard A    /    '+key,lit('a'+key))])
cells=[]
for distance in ['3','6','12']:
    for k,name in [('i','Installed'),('a','Astra')]:
        cells.append((name+'  ·  '+distance+' m',trim(lit(k+distance),45)))
row('distance',cells)
