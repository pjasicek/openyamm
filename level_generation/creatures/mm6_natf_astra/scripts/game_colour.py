"""Colour of the large areas in the game pictures: original sprite against candidate, same place and light. game_colour.py -> review/claude/stop_b2/game_colour.txt and work/tmp/boxes.png (the boxes measured)."""
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]; F=P/'work/film'
def pic(a): i=Image.open(sorted(F.glob(f'[0-9][0-9]-{a}.png'))[-1]).convert('RGB'); w,h=i.size; return i.crop((int(w*.5-h*.25),0,int(w*.5+h*.25),h)).resize((620,1240),Image.LANCZOS)
B={'belly':((285,528,350,558),(290,548,345,578)),'thigh R':((250,745,280,800),(232,770,268,840)),'thigh L':((350,745,380,800),(345,760,385,820)),'shin':((235,870,265,930),(215,890,250,945)),'feathers':((185,425,240,490),(178,410,250,480)),'pelt':((262,605,372,655),(235,622,395,690)),'breast piece':((250,472,382,505),(248,488,390,525)),'cords':((250,570,380,592),(238,592,382,628)),
   'hair':((262,318,362,338),(262,290,368,316)),'strap':((455,570,487,596),(462,570,510,592)),'torc':((262,434,372,446),(288,434,360,455)),'face':((288,372,334,404),(285,352,330,400)),'loin cloth':((296,700,330,760),(278,745,335,850))}
L=np.array([.2126,.7152,.0722]); out=[]; lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
o=Image.new('RGB',(2480,1240)); x=0
for li,dy in (('day',0),('dark',10)):
    A,C=pic(f'sprite_{li}_605'),pic(f'looks_{li}_605')
    out.append(f'{li:5s} {"":13s} sprite median   luma  10/90 %      candidate median  luma  10/90 %     luma ratio')
    for k,(a,c) in B.items():
        r=[]
        for im,b in ((A,a),(C,c)):
            q=np.asarray(im.crop((b[0],b[1]+dy,b[2],b[3]+dy))).reshape(-1,3)/255.; l=q@L; r.append((tuple((np.median(q,0)*255).astype(int).tolist()),np.median(l),np.percentile(l,10),np.percentile(l,90)))
        out.append(f'{"":5s} {k:13s} {str(r[0][0]):16s} {r[0][1]:.2f} {r[0][2]:.2f}/{r[0][3]:.2f}      {str(r[1][0]):16s} {r[1][1]:.2f} {r[1][2]:.2f}/{r[1][3]:.2f}      {r[1][1]/r[0][1]:.2f}')
    for im,n in ((A,0),(C,1)):
        d=ImageDraw.Draw(im); [d.rectangle((b[n][0],b[n][1]+dy,b[n][2],b[n][3]+dy),outline=(255,0,255)) for b in B.values()]; o.paste(im,(x,0)); x+=620
o.crop((0,240,2480,1060)).save(P/'work/tmp/boxes.png'); (P/'review/claude/stop_b2/game_colour.txt').write_text('\n'.join(out)+'\n'); print('\n'.join(out))
