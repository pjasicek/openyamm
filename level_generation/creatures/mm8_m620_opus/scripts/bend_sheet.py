"""bend_sheet.py <tag> <out.png> [frames] [views] [LOD columns]: the frozen frames of froz.py, rows frame x view, columns LOD0..3."""
import sys, glob; from PIL import Image, ImageDraw
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/review/'; tag,out=sys.argv[1:3]
F=(sys.argv[3] if len(sys.argv)>3 else 'run1,run2,blow,fall1,fall2,fall3').split(','); V=(sys.argv[4] if len(sys.argv)>4 else 'front,side').split(','); L=(sys.argv[5] if len(sys.argv)>5 else '0,1,2,3').split(',')
W=560; rows=[(f,v) for f in F for v in V]; H=[W if f not in ('fall2','fall3') else 340 for f,_ in rows]; S=Image.new('RGB',(len(L)*(W+6),sum(H)+6*len(H))); d=ImageDraw.Draw(S); y=0
for (f,v),h in zip(rows,H):
    for k,l in enumerate(L):
        g=glob.glob(f'{P}ingame/fz_{tag}_{f}_L{l}/*-{v}.png')
        if g:
            im=Image.open(g[0]).convert('RGB'); box=(420,140,1180,900) if h==W else (180,150,1420,903); S.paste(im.crop(box).resize((W,h),3),(k*(W+6),y))
        d.text((k*(W+6)+6,y+4),f'{f} {v}, LOD{l}',fill='yellow',font_size=20,stroke_width=2,stroke_fill='black')
    y+=h+6
S.save(out if out.startswith('/') else P+out); print(S.size)
