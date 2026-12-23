"""Native m428 sprites on one sheet per view (keyed on palette index 0), and the masters side by side."""
from pathlib import Path
from PIL import Image
import numpy as np, shutil
P=Path(__file__).resolve().parents[1]; R=P.parents[2]
for d in('sprites_mm8_monsters_20261019','sprites_monsters_remaining_20261021'):
    for f in (R/'assets_legacy'/d/'assets_dev/engine/sprites').glob('m428*.bmp'):
        if not (P/'native'/f.name.lower()).exists(): shutil.copy(f,P/'native'/f.name.lower())
names=sorted(p.stem for p in (P/'native').glob('m428*.bmp')); print(len(names))
for v in '0234':
    cells=[n for n in names if n[-1]==v]; W,H=300,420; cols=8
    o=Image.new('RGB',(cols*W,((len(cells)+cols-1)//cols)*H),(70,74,80))
    for i,n in enumerate(cells):
        im=Image.open(P/f'native/{n}.bmp'); a=np.array(im); m=a!=0
        im=Image.fromarray(np.where(m[...,None],np.array(im.convert('RGB')),(70,74,80)).astype('u1'))
        k=min(W/im.width,H/im.height,2); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        o.paste(im,((i%cols)*W+(W-im.width)//2,(i//cols)*H+H-im.height))
    o.save(P/f'review/inputs/native_v{v}.png'); print(v,cells)
def row(fs,out,h=1100):
    ims=[Image.open(f).convert('RGB') for f in fs]; ims=[i.resize((int(i.width*h/i.height),h)) for i in ims]
    o=Image.new('RGB',(sum(i.width for i in ims),h)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(out)
C=P.parent/'mm8_m428_claude'
row([C/'references_hd'/f for f in('02_back.png','03_left.png','04_right.png')],P/'review/inputs/masters_body.png')
row([C/'references_head'/f for f in('00_front.png','01_three_quarter.png','02_profile.png','03_back.png')],P/'review/inputs/masters_head.png',800)
