"""Native m294 sprites on sheets: rest views, and every action from the front, three-quarter and the side."""
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]; F={p.stem.lower():p for p in (P.parent/'mm7_m294/native').glob('*.png')}
def cell(n,k,W,H):
    im=Image.open(F[n]).convert('RGBA'); b=Image.new('RGBA',im.size,(96,104,112,255)); im=Image.alpha_composite(b,im).convert('RGB'); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    o=Image.new('RGB',(W,H),(96,104,112)); o.paste(im,((W-im.width)//2,H-im.height)); return o
def sheet(out,rows,k,W,H):
    o=Image.new('RGB',(W*max(map(len,rows)),H*len(rows)),(96,104,112))
    for r,x in enumerate(rows):
        for c,n in enumerate(x): o.paste(cell(n,k,W,H),(c*W,r*H))
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size)
sheet('native_rest',[[f'm294sa{v}' for v in range(5)]],4,480,860)
acts={a:sorted({n[5] for n in F if n[4]==a}) for a in 'sfwandx'}; print(acts)
for v in '012': sheet(f'native_view{v}',[[f'm294{a}{x}{v}' for x in acts[a] if f'm294{a}{x}{v}' in F] for a in ('awfnd' if v=='0' else 'awn')],1.6,300,400)
