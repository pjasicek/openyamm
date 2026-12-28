"""Game crops at 1:1, HUD off. Retain the frame ID for matching the traces."""
from pathlib import Path
import re
from PIL import Image,ImageFont,ImageDraw

P=Path(__file__).resolve().parents[1]
F=P/'work/film'
O=P/'review/stop_b'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
def plate(label,runs,frames):
    out=Image.new('RGB',(420*4,570*len(runs)*len(frames)//4),(36,38,44))
    assert len(frames)%4==0
    for i,run in enumerate(runs):
        log=(F/run/'game.log').read_text()
        hp=re.findall(r'Ann HP (\d+)/45',log)[1:]
        if run in ['ai','baa']:
            assert len(hp)==11
        for j,(clip,index) in enumerate(frames):
            tag=f'{clip}_{index:02d}'
            im=Image.open(F/run/(tag+'.png'))
            assert im.size==(960,540)
            centre=405 if clip=='strike' and index==11 else 480
            pos=(420*(j%4),570*((len(frames)*i+j)//4))
            out.paste(im.crop((centre-210,0,centre+210,540)),(pos[0],pos[1]+30))
            title={'day':'7out01','dungeon':'7d29','ai':'446','baa':'Baa 14252'}[run]
            if hp:tag+=f'      Ann {hp[index-1]} HP'
            ImageDraw.Draw(out).text((pos[0]+10,pos[1]+6),f'{title}     {tag}',fill='#f8efd9',font=font)
    out.save(O/(label+'.png'))

both=['day','dungeon']
plate('travel',both,[(c,i) for c in ('Walking','Jog') for i in (2,3,4)]+[('Fidget',1),('Fidget',2)])
plate('stroke',both,[('Attack',i) for i in range(1,9)])
plate('fall',both,[('Hit',i) for i in (1,2,3,4)]+[('Death',i) for i in (1,2,3)]+[('Corpse',1)])
plate('fight',['ai','baa'],[('strike',i) for i in range(1,9)])
plate('recover',['ai','baa'],[('strike',i) for i in (8,9,10,11)])
