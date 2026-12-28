"""Before/after of the paint faults: Astra's last candidate (opus_wave/review_astra_vs_claude, review/stopB3), the first painted candidates of this round (work/claude/boards1, boards2), the present one (review/claude). -> review/claude/fixes/"""
from common import *
from PIL import Image
R=P/'review/claude'; F_=R/'fixes'; B=R/'stopB'; O=W/'boards2'; V=C/'opus_wave/review_astra_vs_claude'
def cut(src,box,name,size=None):
    im=Image.open(src).convert('RGB').crop(box); im=im.resize(size,Image.LANCZOS) if size else im; im.save(F_/f'{name}.jpg',quality=86)
for n,a,b in (('body','body','body'),('head','head','head'),('cuff','hand','hand')):
    cut(V/f'{a}.png',(500,18,1000,560),f'paint_{n}_before'); cut(R/f'compare_{b}.png',(0,20,630,706),f'paint_{n}_after',(500,544))
im=Image.open(P/'review/stopB3/game_dungeon.png').convert('RGB'); im.crop((1330,24,2660,664)).save(F_/'dungeon_before.jpg',quality=86); cut(B/'game/dungeon/01-close.png',(180,300,1480,900),'dungeon_after',(1330,614))
for n,d in (('before',O),('after',B)):
    cut(d/'head_1m.png',(200,190,440,340),f'forehead_{n}',(960,600)); cut(d/'tiers.png',(840,1580,1050,1900),f'mane_lines_{n}',(630,960)); cut(d/'close.png',(0,1690,630,1850),f'wrist_{n}',(1260,320))
for n,p in (('before',W/'rejected/chest_front.png'),('after',P/'references_repaint_claude/chest_front.png')): im=Image.open(p).convert('RGB'); im.thumbnail((640,640)); im.save(F_/f'chestpaint_{n}.jpg',quality=86)
if (W/'boards1/close.png').exists():
    for n,d in (('before',W/'boards1'),('after',B)): cut(d/'close.png',(630,706,1260,1412),f'first_hand_{n}')
    for n,d in (('before',W/'boards1'),('after',B)): cut(d/'head_1m.png',(210,300,420,560),f'face_sharp_{n}',(840,1040))
