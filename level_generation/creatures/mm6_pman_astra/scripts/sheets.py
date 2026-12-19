"""Lay out unscaled inspection views on a common ground. Nearest-neighbour only for sprite enlargements."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
out=P/'review/s3'
raw=P/'work/lit3'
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

views=['front','turn','side','back','hem','inside']
heads=[6,7,8,10,9]
for k in ([t+'_'+v for t in 'abc' for v in views]+[f'head_{i:02}' for i in heads]+
          'neck hand_L hand_R belt band chest shoes check_head_07'.split()):
    v=get(k)
    im=board(*v.size)
    tile(im,v,0)
    save(im,k)
pairs=board(2508,1254*5)
for j,i in enumerate(heads):
    v=get(f'head_{i:02}')
    assert v.size==master(i).size==(1254,1254)
    tile(pairs,master(i),0,1254*j)
    tile(pairs,v,1254,1254*j)
save(pairs,'head_pairs')
for i in [1,2]:
    im=board(2048,1536)
    tile(im,master(i),0)
    tile(im,get('bind0'+str(i)),1024)
    save(im,'body_pair_0'+str(i))
for d in [2,4]:
    row(f'head_{d}m',[(f'eye_{d}_{a}',f'{d} m    /    {a}°') for a in [0,27,-90,90,180]])
row('company',[('pfem','PeasantF1'),('a_front','PeasantM1'),('gua','Guard')])
row('checker',[('check_a_turn','Body    /    32 px'),('check_a_back','Back    /    32 px')])
row('movement',[('Walking','Walking    /    0'),('Jog','Jog    /    0')])
row('distance',[(f'mip{d}',f'{d} m') for d in [3,6,12]])
im=board(3*992,1590)
for i,t in enumerate('abc'):
    sprite=Image.open(P.parent/f'mm6_pman/native_variants/pmansta0_{798+i}.png').convert('RGBA')
    sprite=sprite.crop(sprite.getbbox())
    assert sprite.size==(80,254)
    v=sprite.resize((sprite.width*5,sprite.height*5),Image.Resampling.NEAREST)
    x=i*992
    tile(im,v,x+223-v.width//2,1490-v.height)
    tile(im,get(t+'_front').crop((90,0,630,1536)),x+442)
    label(im,x+223,1551,f'{798+i}    /    5×')
    label(im,x+712,1551,['A    Green','B    Charcoal slate','C    Muted red'][i])
save(im,'native')
