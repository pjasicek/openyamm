"""Native m442 sprites on one grey sheet per group (views, front of all actions, side of all actions)."""
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm7_m442/native'; A=sorted(p.stem for p in N.glob('*.png'))
def sheet(tag,names,cols,W,H,k):
    rows=(len(names)+cols-1)//cols; o=Image.new('RGB',(cols*W*k,rows*H*k),(70,74,80))
    for i,n in enumerate(names):
        im=Image.open(N/f'{n}.png').convert('RGBA'); s=min(W/im.width,H/im.height,1)*k; im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); o.paste(im,((i%cols)*W*k+(W*k-im.width)//2,(i//cols)*H*k+H*k-im.height),im)
    o.save(P/f'review/inputs/native_{tag}.png'); print(tag,o.size)
sheet('views',[f'm442sa{v}' for v in range(5)],5,150,205,3)
sheet('front',[n for n in A if n[-1]=='0'],8,150,205,2)
sheet('side',[n for n in A if n[-1]=='2'],7,150,205,2)
