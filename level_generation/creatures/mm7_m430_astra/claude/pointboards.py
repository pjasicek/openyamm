"""pointboards.py: review/claude/stopE/point_<1..6>.jpg, one board for each must point of the final review: original sprite frames (upper row), final model (lower row), same views"""
import subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];N=Path('/home/pjasicek/github/OpenYAMM/assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites');O=P/'review/claude/stopE';O.mkdir(parents=True,exist_ok=True);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
G=str(P/'ready/mm7_m430.glb');b='0,0,1,2.35,460,520'
B={1:('hem',['fa0','aa0','dd0'],[f'a:Standing,0,0,4,0,-.2,.35,1.0,460,520','b:Standing,0,150,4,0,0,.35,1.0,460,520','c:Dead,0,20,12,0,.1,.15,1.5,460,520']),
2:('attack',['ab2','ab0','ae0','ae2','af2'],[f'a:Attack,8,-90,3,{b}',f'b:Attack,9,0,3,{b}',f'c:Attack,18,0,3,{b}',f'd:Attack,19,-90,3,{b}',f'e:Attack,22,-90,3,{b}']),
3:('hit',['nb0','nc0','nd0','ne0','nd2'],[f'a:Hit,2,0,3,{b}',f'b:Hit,4,0,3,{b}',f'c:Hit,6,0,3,{b}',f'd:Hit,8,0,3,{b}',f'e:Hit,7,-90,3,{b}']),
4:('idle',['fa0','fb0','fc0','fd0'],[f'a:Fidget,20,0,3,{b}',f'b:Fidget,34,0,3,{b}',f'c:Fidget,48,0,3,{b}',f'd:Fidget,62,0,3,{b}']),
5:('claws',['aa0','nb0','ac0'],['a:Standing,0,0,4,.17,-.33,1.0,.40,460,520','b:Hit,4,0,4,.38,-.1,1.72,.42,460,520','c:Attack,10,-30,5,.22,-.5,1.35,.55,460,520','d:Standing,0,-20,4,-.17,-.33,1.05,.35,460,520']),
6:('sleeves',['aa0','fa0','ab1'],['a:Standing,0,0,4,0,-.2,1.05,1.0,460,520','b:Standing,0,40,4,0,-.2,1.05,1.0,460,520','c:Standing,0,-40,4,0,-.2,1.05,1.0,460,520'])}
def native(f):
    i=Image.open(N/f'm430{f}.bmp');a=np.asarray(i.convert('RGB')).copy();k=np.asarray(i)!=0 if i.mode=='P' else a.sum(2)>0;a[~k]=(118,124,132);y,x=np.nonzero(k);return Image.fromarray(a).crop((x.min()-4,y.min()-4,x.max()+5,y.max()+5))
for n in map(int,sys.argv[1:] or '123456'):
    t,S,J=B[n];subprocess.run(['bash',str(P/'claude/look.sh'),G,f'p{n}_','',*J],check=True,env={**__import__('os').environ,'H':'520','N':str(len(J))},stdout=subprocess.DEVNULL);w=max(len(S),len(J))*460;W=Image.new('RGB',(w,1060),(40,42,46));d=ImageDraw.Draw(W);I=[native(s) for s in S];z=min(min(450/i.width,490/i.height) for i in I)
    for k,(s,i) in enumerate(zip(S,I)):i=i.resize((int(i.width*z),int(i.height*z)),Image.LANCZOS);W.paste(i,(k*460+(460-i.width)//2,515-i.height));d.text((k*460+6,2),'sprite '+s,(255,240,120),font=F)
    for k,j in enumerate(J):W.paste(Image.open(P/f"work/tmp/p{n}_{j.split(':')[0]}.png").convert('RGB'),(k*460,540));d.text((k*460+6,520),'model '+' '.join(j.split(':')[1].split(',')[:2]),(255,240,120),font=F)
    W.save(O/f'point_{n}_{t}.jpg',quality=90);print(O/f'point_{n}_{t}.jpg')
