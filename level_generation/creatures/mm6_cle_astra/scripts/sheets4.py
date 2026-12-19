from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,json,sys
P=Path(__file__).resolve().parents[1]
src=P/('work/lit4b' if 's4b' in sys.argv else 'work/lit4')
out=P/('review/s4b' if 's4b' in sys.argv else 'review/s4')
bg='#2c3138'
def pic(name):
    im=Image.open(src/(name+'.png'))
    canvas=Image.new('RGB',im.size,bg)
    canvas.paste(im,mask=im.getchannel('A'))
    return canvas
def sheet(name,pairs,n):
    w,h=pairs[0][0].size
    frame=Image.new('RGB',(n*w,((len(pairs)+n-1)//n)*(h+26)),bg)
    for i,(im,label) in enumerate(pairs):
        x,y=(i%n)*w,(i//n)*(h+26)
        frame.paste(im,(x,y+26))
        ImageDraw.Draw(frame).text((x+10,y+5),label,font=ImageFont.truetype('DejaVuSans.ttf',14),fill='#e8cc9a')
    frame.save(out/(name+'.png'))
if 'hands' in sys.argv:
    pic('hand_L').save(out/'hand_L.png')
    for side in ['Left','Right']:
        sheet(side,[(pic(f'{side}_{a}'),f'{side}    {a}°') for a in range(0,360,45)],4)
    for i,group in enumerate([['Standing','Walking','Jog'],['Attack','Cast','Hit'],['Fidget','Death','Dead']]):
        pairs=[]
        for action in group:
            for side in ('Left','Right'):
                shots=sorted(src.glob(f'{action}_{side}_*.png'),key=lambda p:int(p.stem.split('_')[-1]))
                if action=='Dead':shots=[shots[j] for j in (0,0,1,1,2)]
                assert len(shots)==5
                pairs.extend((pic(path.stem),f"{action}  {side[0]}   {int(path.stem.split('_')[-1])/60:.2f} s") for path in shots)
        sheet(f'strips_{i+1}',pairs,5)
if 'head' in sys.argv:
    for i in range(6,11):pic(f'head_{i:02}').save(out/f'head_{i:02}.png')
    sheet('portrait_distance' if 's4b' in sys.argv else 'distance',[(pic(f'eye_{d}_{a}'),f'{d} m    {a}°') for d in (2,4,8) for a in (0,29,-81)],3)
