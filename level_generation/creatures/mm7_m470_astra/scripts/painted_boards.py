"""Boards of the painted model from the wave's viewer (headless Chrome, reads ready/): sprite beside model at equal height, three tiers, close views. -> review/claude/$STOP/"""
import json,subprocess,sys,os
from common import *
from PIL import Image,ImageDraw
D=P/'review/claude'/os.environ.get('STOP','stopC2'); T=W/'tmp/shots'; T.mkdir(parents=True,exist_ok=True); M='mm7_m470'
tiers=['m470_a','m470_b','m470_c']; base="viewer.click('modes','new');"; S=[]
def add(n,view,focus,tier=0,role='standing',t=.3): S.append([n,f"{base} viewer.click('tiers','{tiers[tier]}'); viewer.selectRole('{role}'); viewer.click('focus','{focus}'); viewer.click('views','{view}'); viewer.setTime({t})"])
for v in ('front','quarter','side','back'): add('body_'+v,v,'body'); add('head_'+v,v,'head')
for i in (1,2): add(f'tier{i}','quarter','body',i); add(f'tierhead{i}','quarter','head',i); add(f'tierback{i}','back','head',i)
for f in ('feet','right','left'):
    for v in ('front','quarter','side','back'): add(f'{f}_{v}',v,f)
(T/'s.json').write_text(json.dumps({M:S}))
subprocess.run(['node',str(C/'opus_wave/viewer/shots.mjs'),str(T),M,'1600x950',str(T/'s.json')],env={**os.environ,'SET':'leadf'},timeout=200,check=True)
box=(600,96,1230,782); pic=lambda n: Image.open(T/f'{M}_{n}.png').convert('RGB').crop(box)
def board(name,cells,cols):
    w,h=cells[0][0].size; im=Image.new('RGB',(cols*w,-(-len(cells)//cols)*(h+20)),(20,20,20)); d=ImageDraw.Draw(im)
    for i,(c,t) in enumerate(cells): x,y=i%cols*w,i//cols*(h+20); im.paste(c,(x,y+20)); d.text((x+6,y+4),t,fill=(255,220,120))
    im.save(D/f'{name}.png')
def figure(im,h=660):
    a=A(im).astype(int); k=(abs(a-A([89,93,97])).max(2)>26); k&=~((a.max(2)-a.min(2)<14)&(a.mean(2)>80)&(a.mean(2)<125)); r=np.flatnonzero(k.sum(1)>3); top,bot=r[0],r[-1]; s=h/(bot-top); q=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS); c=np.flatnonzero(k.sum(0)>3); m=(c[0]+c[-1])/2*s; x,y=round(m-225),round(top*s-20); return q.crop((x,y,x+450,y+h+40))
def native(i,h=660,flip=False):
    s=Image.open(C/f'mm7_m470/native/m470sa{i}.png').convert('RGBA'); s=s.crop(s.getbbox()); s=s.resize((round(h*s.width/s.height),h),Image.NEAREST); s=s.transpose(Image.FLIP_LEFT_RIGHT) if flip else s; q=Image.new('RGB',(450,h+40),(89,93,97)); q.paste(s,((450-s.width)//2,20),s); return q
cells=[]
for i,v,f in ((0,'front',False),(1,'quarter',False),(2,'side',False),(4,'back',False)): cells+=[(native(i,flip=f),f'sprite {i}'),(figure(pic('body_'+v)),'model '+v)]
board('sprite',cells,8)
board('tiers',[(pic(n),t) for n,t in (('body_quarter','a palette 511'),('tier1','b palette 517'),('tier2','c palette 525'),('head_quarter','a'),('tierhead1','b'),('tierhead2','c'),('head_back','a'),('tierback1','b'),('tierback2','c'))],3)
board('head_1m',[(pic('head_'+v),v) for v in ('front','quarter','side','back')],4)
board('close',[(pic(f'{f}_{v}'),f'{f} {v}') for f in ('feet','right','left') for v in ('front','quarter','side','back')],4)
