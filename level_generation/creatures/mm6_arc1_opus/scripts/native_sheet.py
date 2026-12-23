"""Contact sheets of the native sprites: native_sheet.py. Writes review/native_*.png."""
from PIL import Image
from pathlib import Path
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm6_arc1/native'; V=P.parent/'mm6_arc1/native_variants'
def sheet(fs,out,h,cols):
    ims=[]
    for f in fs:
        im=Image.open(f).convert('RGBA'); b=im.getbbox(); ims.append(im)
    w=max(i.width for i in ims); hh=max(i.height for i in ims); s=h/hh; W=round(w*s); rows=-(-len(ims)//cols)
    o=Image.new('RGB',(W*cols,h*rows),(70,75,85))
    for k,i in enumerate(ims):
        q=i.resize((round(i.width*s),round(i.height*s)),Image.LANCZOS); o.paste(q,(k%cols*W+(W-q.width)//2,(k//cols+1)*h-q.height),q)
    o.save(P/'review'/out); print(out,o.size,w,hh)
g=lambda *p:[N/f'arc1{x}.png' for x in p]
sheet(g('sta0','sta1','sta2','sta3','sta4'),'native_stand.png',900,5)
sheet(g('atk','atl','atm','atn','ato','atp'),'native_attack.png',700,6)
sheet(g('wif','wig','wih','wii','wij','diq','dir','dis','dit','diu','div'),'native_hit_death.png',600,6)
sheet(g('fia0','fib0','fic0','fid0','fie0','fif0')+g(*[f'wk{c}2' for c in 'abcdef']),'native_fidget_walk.png',600,6)
sheet([V/f'arc1sta{i}_{t}.png' if (V/f'arc1sta{i}_{t}.png').exists() else V/f'arc1sta0_{t}.png' for i in (0,2) for t in (660,661,662)],'native_tiers.png',900,6)
