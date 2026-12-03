"""Lay out the captured shared-camera views at the same scale for each look and role."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
folder=P/'review/shots'
dest=P/'review/sheets'
dest.mkdir(exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
large=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
def compose(name,heading,records,cols,w,h):
    img=Image.new('RGB',(cols*w,50+((len(records)+cols-1)//cols)*(h+31)),(29,33,36)); draw=ImageDraw.Draw(img)
    draw.text((10,10),heading,font=large,fill='white')
    for i,(tag,label) in enumerate(records):
        x=i%cols*w;y=50+i//cols*(h+31)
        draw.text((x+8,y+2),label,font=font,fill='#ededed')
        im=Image.open(folder/(tag+'.png')).convert('RGB')
        im.thumbnail((w-4,h),Image.Resampling.LANCZOS)
        img.paste(im,(x+(w-im.width)//2,y+26))
    img.save(dest/(name+'.jpg'),quality=92)
skins=[f'm302_{tier}{i}' for tier in 'abc' for i in (1,2,3)]
roles={'standing':'Standing','walking':'Walking','attack_melee':'Bound melee attack → Standing','hit':'Hit','head':'Face and eyes'}
for role,title in roles.items():
    compose(role,title+'   ·   saved v1 at left, correction at right',
            [(n+'_'+role,f'{322+i}   {n}') for i,n in enumerate(skins)],3,460,295)
for i,n in enumerate(skins):
    compose(n,f'{322+i}   {n}   ·   saved v1 at left, correction at right',
            [(n+'_'+r,label) for r,label in list(roles.items())[:4]],2,570,360)
compose('motion','Gait, beard gesture and fall   ·   saved v1 at left, correction at right',
        [(p.stem,p.stem.removeprefix('motion_').replace('_','   ')) for p in sorted(folder.glob('motion*.png'))],
        2,510,295)
for part in ('right_hand','left_hand','boots'):
    compose(part,part.replace('_',' ').capitalize()+'   ·   saved v1 at left, correction at right',
            [(f'detail_{clip}_{part}',clip) for clip in ('Standing','Walking','Jog','Hit','Fidget','Death','Dead')],
            2,510,295)

for clip,duration in [('Walking',1000),('Jog',700)]:
    frames=[]
    for p in sorted(folder.glob('cycle_'+clip+'_*.png')):
        im=Image.open(p).convert('RGB');im.thumbnail((820,500));frames.append(im)
    assert len(frames)==24
    frames[0].save(dest/(clip+'.webp'),format='WEBP',save_all=True,append_images=frames[1:],duration=round(duration/24),loop=0,quality=88)
    compose('cycle_'+clip,clip+' · one full synchronized cycle, sampled every sixth of a period',
            [(f'cycle_{clip}_{i:02d}',f'{i}/24') for i in range(0,24,4)],3,395,240)
compose('coarse','Saved v1 and correction · Walking 23% · body, club hand and boots',
        [(f'lod{i}_{part}',f'LOD{i}   {part}') for i in (1,2,3) for part in ('front','right_hand','boots')],3,420,260)

for role,title in list(roles.items())[:4]:
    compose('source_'+role,title+'   ·   original source at left, correction at right',
            [('source_'+n+'_'+role,f'{322+i}   {n}') for i,n in enumerate(skins)],3,460,295)
