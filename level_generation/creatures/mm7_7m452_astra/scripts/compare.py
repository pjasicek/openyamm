"""Matched scales using the crown and chin for close-ups, lock and sole for body views."""
from rows import sprite
from pathlib import Path
import json
from PIL import Image,ImageFont,ImageDraw
P=Path(__file__).resolve().parents[1]
F=P/'work/film'
O=P/'review/stop_b'
rows=json.loads((O/'checks/rows.json').read_text())
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
def raw(run,name):
    f,=(F/run).glob(f'*-{name}.png')
    return Image.open(f).convert('RGB')
def reg(im,x,y,y2,face,native):
    scale=(y2-y)/(151 if face else 322)
    top=y-(76 if face else 16)*scale
    w,h=(284,284) if face else (300,358)
    return im.transform((w,h),Image.Transform.EXTENT,(x-scale*w*.5,top,x+scale*w*.5,top+h*scale),
                  Image.Resampling.NEAREST if native else Image.Resampling.BICUBIC,fillcolor=(102,102,102))
def panel(i,j=0):
    row=rows[i]
    native=sprite(row['palette'],j)
    grey=Image.new('RGB',native.size,(102,102,102));grey.paste(native,(0,0),native)
    out=Image.new('RGB',(1752,400),(36,38,44))
    d=ImageDraw.Draw(out)
    d.text((14,9),f"MM7 {439+i}   /   Baa {14245+i}      {row['sprite']}     {row['skin']}     palette {row['palette']}       Installed    •    Candidate    •    Bitmap",font=font,fill='#ece7d7')
    for close in (0,1):
        key=(['body','face'][close]+str(i)) if not j else (['turn','head'][close]+str(j-1))
        pair=[raw(q,key) for q in ('old','new')]
        if close:
            marks=[[(488,224,339),(504,223,341),(503,218,341)][j],
                   [(486,230,394),(512,230,380),(538,227,372)][j],([69,36,29][j],7.5,37.5)]
        else:
            marks=[([463,511,554][j],158,448),([455,470,478][j],157,456),(native.width/2,0,native.height)]
        for col,im in enumerate(pair+[grey]):
            q=reg(im,*marks[col],close,col==2)
            out.paste(q,(900*close+col*q.width,36 if not close else 72))
    return out
def sheet(name,pictures):
    out=Image.new('RGB',(pictures[0].width,sum(q.height for q in pictures)))
    y=0
    for im in pictures:out.paste(im,(0,y));y+=im.height
    out.save(O/f'{name}.png')
sheet('first',[panel(7,j) for j in range(3)])
for i in range(3):sheet(f'looks{i+1}',[panel(j) for j in range(3*i,3*i+3)])
out=Image.new('RGB',(1130,457),(32,34,37))
for j,(run,name,x,title) in enumerate([('old','body7',462,'Installed 446'),('new','body7',464,'Candidate 446'),('new','bar',480,'Reference 404')]):
    q=raw(run,name).crop((x-188,76,x+188,490))
    out.paste(q,(j*377,40))
    ImageDraw.Draw(out).text((j*377+12,10),title,fill='#fcf1d8',font=font)
out.save(O/'bar.png')

out=Image.new('RGB',(1260,1960),(32,34,37))
draw=ImageDraw.Draw(out)
for i,title in enumerate(['Installed 446','Candidate 446','m406   /   404']):
    draw.text((420*i+12,9),title,fill='#fcf1d8',font=font)
    run='oldref' if not i else 'newref'
    im=raw(run,'standard' if i==2 else 'close')
    out.paste(im.crop((270,108,690,528)),(420*i,36))
    for lod in range(4):
        x=450 if i==2 else 60
        y=460+375*lod
        out.paste(raw(run,f'level{lod}').crop((x,108,x+420,480)),(420*i,y))
        draw.text((420*i+10,y+9),f'LOD{lod}',fill='#fcf1d8',font=font,stroke_width=2,stroke_fill='#18181b')
out.save(O/'comparison.png')
