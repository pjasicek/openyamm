"""Native lch sprites on grey: standing views, one sheet per action, tier recolours, and the standing front enlarged."""
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm6_lch/native'; V=P.parent/'mm6_lch/native_variants'
def cell(f,k,crop=None):
    i=Image.open(f).convert('RGBA'); i=i.crop(crop) if crop else i
    i=i.resize((int(i.width*k),int(i.height*k)),Image.LANCZOS); o=Image.new('RGB',i.size,(96,102,110)); o.paste(i,(0,0),i); return o
def row(fs,k,out,cols=6,crop=None):
    c=[cell(f,k,crop) for f in fs]; w,h=c[0].size; n=(len(c)+cols-1)//cols; o=Image.new('RGB',(w*cols,h*n))
    for i,x in enumerate(c): o.paste(x,((i%cols)*w,(i//cols)*h))
    o.save(P/'review/inputs'/out); print(out,o.size)
row([N/f'lchstda{v}.png' for v in range(5)],2,'native_views.png',5,(30,0,190,300))
row([N/f'lchatk{c}0.png' for c in 'abcdef']+[N/f'lchwnc{c}0.png' for c in 'abcdef'],1.4,'native_attack_hit.png')
row([N/f'lchdth{c}0.png' for c in 'abcdef']+[N/f'lchfgt{c}0.png' for c in 'abcdef'],1.4,'native_death_fidget.png')
row([N/f'lchwlk{c}2.png' for c in 'abcdef']+[N/f'lchwlk{c}0.png' for c in 'abcdef'],1.4,'native_walk.png')
row([V/f'lchatka0_{t}.png' for t in (763,764,765)],3,'native_tiers.png',3,(40,0,180,300))
row([N/'lchstda0.png',N/'lchstda4.png'],7,'native_head.png',2,(70,0,150,100))
row([N/'lchstda0.png',N/'lchstda1.png'],6,'native_torso.png',2,(55,60,165,180))
row([N/'lchstda0.png',N/'lchstda2.png'],6,'native_legs.png',2,(55,150,165,300))
