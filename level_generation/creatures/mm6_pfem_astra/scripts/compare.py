"""Preserve rendered pixels. Match reference stature at the scale of each camera."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
def master(i):
    return Image.open(next((P/'references_hd').glob(f'{i:02d}_*.png'))).convert('RGBA')
def lit(key): return Image.open(P/f'work/lit_{key}.png').convert('RGBA')
def height(im):
    x,y,r,b=im.getchannel('A').point(lambda a: 255 if a>127 else 0).getbbox()
    return b-y
def sheet(name,pairs):
    w=sum(im.width for im,label in pairs)
    h=max(im.height for im,label in pairs)
    out=Image.new('RGB',(w,h+38),'#30343a')
    draw=ImageDraw.Draw(out)
    x=0
    for im,label in pairs:
        out.paste(im,(x,38+(h-im.height)//2),im)
        draw.rectangle((x,0,x+im.width,37),fill='#21252b')
        draw.text((x+18,10),label,fill='#eee2cc',font=ImageFont.load_default(size=16))
        if x: draw.line((x,0,x,out.height),fill='#55575c')
        x+=im.width
    out.save(P/f'review/lit_{name}.png')
def crop(i,x,y,span,w,h):
    im=master(i)
    scale=height(im)/1.66*span/max(w,h)
    return im.transform((w,h),Image.Transform.AFFINE,(scale,0,x-w*scale/2,0,scale,y-h*scale/2),
                        Image.Resampling.BICUBIC)
def compare(key):
    i=int(key[1:])
    im=lit(key)
    if i<10:
        ref=master(i)
        if i<6:
            ratio=height(im)/height(ref)
            ref=ref.resize(tuple(round(x*ratio) for x in ref.size),Image.Resampling.LANCZOS)
            x,y=(ref.width-im.width)//2,(ref.height-im.height)//2
            ref=ref.crop((x,y,x+im.width,y+im.height))
    elif i in (10,11):
        ref=crop(5,609,717,.37 if i==10 else .35,*im.size)
        i=5
    elif i==12:
        ref=crop(2,512,325,.437,*im.size)
        i=2
    elif i==13:
        ref=crop(1,512,455,.53,*im.size)
        i=1
    else: raise ValueError(key)
    label={'a':'A   /   786','b':'B   /   787','c':'C   /   788'}[key[0]]
    sheet(key,[(ref,f'HD   /   {i:02d}'),(im,'Astra    /    '+label)])
if __name__=='__main__':
    for key in sys.argv[1:] or [a+v for a in 'abc' for v in ('01','00','02','06','07','10','11')]+['a05','a08','a09','a12','a13']:
        compare(key)
    if len(sys.argv)==1: sheet('distance',[(lit(t+'14'),t.upper()) for t in 'abc'])
