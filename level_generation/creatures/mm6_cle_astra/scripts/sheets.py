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

from cameras import bust
views=['front','turn','side','rear','back']
standing=[t+'_'+v for t in 'abc' for v in views]
details=[t+'_'+v for t in 'abc' for v in ('hem','inside','slit')]
actions=[clip+'_'+v for clip in ['Attack','Cast'] for v in ('front','side','back','under','pit')]
for k in standing+actions+details+'hand_L hand_R belt bib boots'.split():
    v=get(k)
    if k in standing or (k in actions and k.split('_')[1] in views) or k.endswith('inside'):
        l,t,r,b=v.getbbox()
        assert min(l,t,v.width-r,v.height-b)>3,(k,v.getbbox())
    im=board(*v.size)
    tile(im,v,0)
    save(im,k)
pairs=board(2508,1254*5)
for j,i in enumerate(range(6,11)):
    name=f'head_{i:02}'
    v=get(name)
    assert v.size==master(i).size==(1254,1254)
    _,s,_,y,depth=bust[i]
    im=board(*v.size)
    tile(im,v.crop((0,0,1254,round(y+s*depth))),0)
    save(im,name)
    tile(pairs,master(i),0,1254*j)
    pairs.paste(im,(1254,1254*j))
save(pairs,'head_pairs')
for d in [2,4]:
    row(f'head_{d}m',[(f'eye_{d}_{a}',f'{d} m    /    {a}°') for a in [0,29,80,180,-81]])
im=board(1200,1410)
for k,x,y in [('staff',32,28),('staff_top',206,28),('staff_wood',816,28),('staff_foot',832,832)]:
    tile(im,get(k),x,y)
label(im,496,901,'Finial and crossbars')
label(im,977,728,'Shaft and collar')
label(im,977,1362,'Foot')
save(im,'staff')
# Preserve camera scale, floor and exposure. Trim only the empty margins.
company=[('pfem','Peasant woman'),('pman','Peasant man'),('line','Cleric of Baa'),('gua','Guard')]
im=board(2350,1230)
x=0
for (k,title),width in zip(company,[550,450,730,620]):
    v=get(k)
    l,t,r,b=v.getbbox()
    assert r-l<width and 1134<b<1145
    tile(im,v.crop((l,0,r,v.height)),x+(width-r+l)//2)
    label(im,x+width//2,1190,title)
    x+=width
save(im,'company')
im=board(2034,5*546+58)
for i,t in enumerate('abc'):
    x=678*i
    label(im,x+339,32,['A    /    674    Acolyte','B    /    675    Cleric','C    /    676    Priest'][i])
    for j,key in enumerate(views):
        y=58+j*546
        sprite=Image.open(P.parent/f'mm6_cle/native_variants/clesta{j}_{674+i}.png').convert('RGBA')
        sprite=sprite.crop(sprite.getbbox())
        assert sprite.height in (250,251)
        sprite=sprite.resize((sprite.width*2,sprite.height*2),Image.Resampling.NEAREST)
        v=get(t+'_'+key)
        v=v.crop(v.getbbox())
        v=v.resize((round(v.width*502/v.height),502),Image.Resampling.LANCZOS)
        assert v.width<=336
        tile(im,sprite,x+171-sprite.width//2,y+520-sprite.height)
        tile(im,v,x+504-v.width//2,y+18)
        ImageDraw.Draw(im).line((x+15,y+535,x+663,y+535),fill='#464c54')
save(im,'native')
