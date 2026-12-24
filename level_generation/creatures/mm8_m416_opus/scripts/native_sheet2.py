"""Native sprite sheets: rows = views 0-4, columns = frames of one action, 2x; plus the three tiers standing (palettes)."""
from PIL import Image
from pathlib import Path
import glob, sys
P=Path(__file__).resolve().parents[1]; S=P.parent/'mm8_m416_claude/references_native'
def sheet(letter, out, z=2):
    fr=sorted({Path(f).name[4:6] for f in glob.glob(f'{S}/m416{letter}[a-z]0.png')})
    box=(40,60,216,256)
    W=(box[2]-box[0])*z; H=(box[3]-box[1])*z
    im=Image.new('RGB',(W*len(fr),H*5),(70,70,70))
    for i,a in enumerate(fr):
        for v in range(5):
            f=S/f'm416{a}{v}.png'
            if not f.exists(): continue
            q=Image.open(f).convert('RGBA'); q=q.crop((box[0]*q.width//256,box[1]*q.height//256,box[2]*q.width//256,box[3]*q.height//256)).resize((W,H),0)
            im.paste(q,(i*W,v*H),q)
    im.save(out); print(out,im.size,fr)
for l,n in [('s','stand'),('w','walk'),('a','attack'),('n','hit'),('d','death'),('f','fidget'),('x','dead')]:
    try: sheet(l,P/f'review/native_{n}.png')
    except Exception as e: print(l,e)
