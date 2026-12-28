"""boards.py: review/stop/*.jpg from the game pictures and the Maestro sprites"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];G=P/'review/game';O=P/'review/stop';N=P.parent/'rise_of_baa/native';O.mkdir(parents=True,exist_ok=True);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26)
NAME=dict(a='A Plague Wight',b='B Fester Wraith',c='C Tormented Wraith');X=dict(a='1223',b='1224',c='1225');FR=dict(c=(.17,.36,.38,.98),b=(.40,.36,.60,.98),a=(.62,.36,.83,.98));BK=dict(a=(.19,.36,.39,.98),b=(.41,.36,.60,.98),c=(.61,.36,.81,.98))
def crop(f,b):i=Image.open(f).convert('RGB');return i.crop((int(b[0]*i.width),int(b[1]*i.height),int(b[2]*i.width),int(b[3]*i.height)))
def sprite(t,g,k):
    i=Image.open(N/f'xm{X[t]}/{g}/xm{X[t]}{k}.png').convert('RGBA');i=i.crop(i.getchannel('A').getbbox());o=Image.new('RGB',(i.width+12,i.height+12),(92,100,112));o.paste(i,(6,6),i);return o
def board(name,rows,h):
    R=[[(t,i.resize((round(i.width*h/i.height),h),Image.LANCZOS)) for t,i in r] for r in rows];w=max(sum(i.width+8 for _,i in r) for r in R);W=Image.new('RGB',(w,len(R)*(h+42)),(20,20,20));d=ImageDraw.Draw(W)
    for y,r in enumerate(R):
        x=0
        for t,i in r:W.paste(i,(x,y*(h+42)+36));d.text((x+6,y*(h+42)+3),t,(235,235,235),F);x+=i.width+8
    W.save(O/f'{name}.jpg',quality=92);print(name,W.size)
one=lambda r,k:next(iter(sorted((G/r).glob(f'*{k}.png'))))
W_=(.12,.3,.88,1.)
board('all_three',[[(NAME[t]+', Maestro',sprite(t,'stand','sa0')),('Maestro, back',sprite(t,'stand','sa4')),('old',crop(one('old_day','front'),FR[t])),('new',crop(one('day1','front'),FR[t])),('old, back',crop(one('old_day','behind'),BK[t])),('new, back',crop(one('day1','behind'),BK[t]))] for t in 'abc'],760)
H=(.28,.22,.72,1.);board('heads',[[(NAME[t]+' '+k,crop(one('day1',f'{t}_{k}'),H)) for k in('head','head34','back')] for t in 'abc'],760)
for n,r in(('game_day','day1'),('game_dungeon','dungeon1')):board(n,[[(k,Image.open(one(r,k)).convert('RGB')) for k in('front','quarter')],[(k,Image.open(one(r,k)).convert('RGB')) for k in('behind','back34')]],760)
C=(.2,.4,.85,1.);board('attack',[[(f'{k}',crop(G/f'fight1/{k}.png',C)) for k in ks] for ks in (('approach_01','approach_05','approach_12'),('fight_03','fight_05','fight_08'),('fight_11','fight_12','fight_13'))]+[[(NAME[t]+', Maestro attack' if n==0 else '',sprite(t,'attack',f'a{f}0')) for t in 'abc' for n,f in enumerate('ceg')]],520)
D=(.2,.05,.95,.85);board('death',[[('falling',crop(G/'corpse1/fall_01.png',D)),('',crop(G/'corpse1/fall_02.png',D)),('',crop(G/'corpse1/corpse.png',D))],[(NAME[t]+', corpse',crop(G/f'corpse_{i}/corpse.png',(.35,.2,.8,.75))) for t,i in zip('abc',(14113,14114,14115))],[(NAME[t]+', Maestro dead',sprite(t,'dead','xa0')) for t in 'abc']],560)
board('far',[[(f'LOD{l} front',crop(one(f'day_l{l}','front'),W_)),('behind',crop(one(f'day_l{l}','behind'),W_)),('at the distance of use',crop(one(f'day_l{l}','real'),(.28,.33,.72,.66)))] for l in (1,2,3)],620)
