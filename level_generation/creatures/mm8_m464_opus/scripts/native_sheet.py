"""Native m464 sprites on sheets: rest views, and every action from the front and the side. The bitmaps carry one palette."""
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]; F={p.stem.lower():p for p in (P/'native').glob('*.bmp')}
def cell(n,k,W,H):
    im=Image.open(F[n]); a=np.array(im); rgb=np.array(im.convert('RGB')); rgb[a==0]=(70,74,80); im=Image.fromarray(rgb); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    o=Image.new('RGB',(W,H),(70,74,80)); o.paste(im,((W-im.width)//2,H-im.height-4)); return o
def sheet(out,rows,k,W,H):
    o=Image.new('RGB',(W*max(map(len,rows)),H*len(rows)),(70,74,80))
    for r,x in enumerate(rows):
        for c,n in enumerate(x): o.paste(cell(n,k,W,H),(c*W,r*H))
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size)
sheet('native_rest',[[f'm464sa{v}' for v in range(5)]],4,420,900)
acts={a:sorted({n[5] for n in F if n[4]==a}) for a in 'sfwand'}
for v in '02': sheet('native_'+('front' if v=='0' else 'side'),[[f'm464{a}{x}{v}' for x in acts[a]] for a in 'awfnd'],1.6,300,380)
