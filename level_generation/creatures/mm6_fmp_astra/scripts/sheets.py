"""Lay out unscaled inspection views on a common ground. Nearest-neighbour only for sprite enlargements."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
import os
revision=os.environ.get('FMP_S4C')
out=P/('review/s4c' if revision else 'review/s3b')
raw=P/('work/lit4c' if revision else 'work/lit3b')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
matte='#2c3138'
def board(w,h):return Image.new('RGB',(w,h),matte)
def tile(canvas,im,x,y=0):
    im=im.convert('RGBA')
    canvas.paste(im,(x,y),im)
def label(im,x,y,s):
    ImageDraw.Draw(im).text((x,y),s,font=font,fill='#ecdbc0',anchor='mm')
def get(key):return Image.open(raw/(key+'.png'))
def master(i):return Image.open(next((P/'references_hd').glob(f'{i:02}*.png')))
def save(im,key):im.save(out/(key+'.png'))
def row(name,items):
    w=sum(get(k).width for k,t in items)
    h=max(get(k).height for k,t in items)
    im=board(w,h+54)
    x=0
    for k,t in items:
        v=get(k)
        tile(im,v,x)
        label(im,x+v.width//2,h+16,t)
        x+=v.width
    save(im,name)

for t in 'abc':
    row('tier_'+t,[(t+'_'+v,t.upper()+'   /   '+v) for v in ['front','turn','side','back']])
if revision:
    row('head_2m',[(f'eye_2_{a}',f'2 m    /    {a}°') for a in [0,27,-90,90,180]])
    im=board(3*324,6*428)
    for i,d in enumerate([1,1.5]):
        for j,a in enumerate([0,-25,25]):
            y=(3*i+j)*428
            for k,name in enumerate(['pfem','fmp','pman']):
                tile(im,get(f'near_{name}_{d}_{a}'),k*324,y)
                label(im,k*324+162,y+406,f'{name}   /   {d} m   /   {a}°')
    save(im,'close')
    im=board(702,461)
    tile(im,Image.open(P/'review/ingame/user_head_shape.png'),0)
    tile(im,get('user'),351)
    label(im,175,438,'Game capture')
    label(im,526,438,'S4c   /   fitted camera')
    save(im,'user_head_shape')
else:
    for view,title in [('edge','Apron in profile'),('below','From below'),('rear','From behind')]:
        row(view,[(t+'_'+view,t.upper()+'   /   '+title) for t in 'abc'])
    for d in [2,4]:
        row(f'head_{d}m',[(f'eye_{d}_{a}',f'{d} m    /    {a}°') for a in [0,27,-90,90,180]])
    for key in ('shoes','chest'):
        im=board(*get(key).size)
        tile(im,get(key),0)
        save(im,key)
    row('hands',[('hand_L','Left'),('hand_R','Right')])
    row('cuffs',[('cuff_L','Left'),('cuff_R','Right')])
    row('ties',[('bow','Waist'),('tie','Nape')])
row('company',[('pfem','Peasant F'),('a_front','Peasant F2'),('pman','Peasant M'),('gua','Guard')])
pairs=board(2508,6270)
for i in range(6,11):
    tile(pairs,master(i),0,1254*(i-6))
    tile(pairs,get(f'head_{i:02}'),1254,1254*(i-6))
save(pairs,'head_pairs')
if revision:
    (out/'clay').mkdir(exist_ok=True)
    for i in range(6,11):
        pairs.paste(matte,(1254,1254*(i-6),2508,1254*(i-5)))
        tile(pairs,get(f'clay_head_{i:02}'),1254,1254*(i-6))
    save(pairs,'clay/head_pairs')
native=board(3*634,750)
for j,t in enumerate('abc'):
    im=Image.open(P.parent/f'mm6_fmp/native_variants/fmpstaa0_{789+j}.png').convert('RGBA')
    im=im.crop(im.getbbox())
    im=im.resize((im.width*5//2,im.height*5//2),Image.Resampling.NEAREST)
    tile(native,im,634*j+145-im.width//2,683-im.height)
    tile(native,get(t+'_front').resize((343,708),Image.Resampling.LANCZOS),634*j+276)
    label(native,634*j+311,716,f'{789+j}     /     {t.upper()}')
save(native,'native')
