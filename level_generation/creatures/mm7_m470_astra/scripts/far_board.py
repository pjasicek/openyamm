"""One board per switch: far_board.py <day film> <dungeon film> <out folder>. Rows: standing, standing from behind, walking, attacking, dead. Columns: colours a, b, c by day, a in the dungeon. Each pair: nearer level left, farther level right, same frame and camera, enlarged."""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]; F={'day':P/'work/reduce/film'/sys.argv[1],**{'dungeon_'+k:P/'work/reduce/film'/(sys.argv[2]+'_'+k) for k in ('stand','walk','raise_','dead')}}; O=Path(sys.argv[3]); O.mkdir(parents=True,exist_ok=True); X={k:{p.stem.split('-',1)[1]:p for p in (d/'shots').glob('*.png')} for k,d in F.items()}; I={k:{i['name']:i for i in json.loads((d/'info.json').read_text())['info']} for k,d in F.items()}
ROWS=[('stand','front'),('stand','back'),('walk','front'),('raise_','front'),('dead','front')]; COL=[('day','a'),('day','b'),('day','c')]; BOX=300
for sw in (1,2,3):
    cells=[]
    for pose,view in ROWS:
        for place,s in COL:
            nm=[f'S{sw}_{pose}_{s}_{view}_{l}' for l in (sw-1,sw)]
            if not all(n in X[place] for n in nm): cells.append(None); continue
            px=I[place][nm[0]]['px']; r=px*.5; ims=[]
            for n in nm: m=Image.open(X[place][n]).convert('RGB'); w,h=m.size; ims.append(m.crop((int(w/2-r*.72),int(h/2-r),int(w/2+r*.72),int(h/2+r))).resize((int(BOX*.72),BOX),Image.LANCZOS if px>BOX else Image.BICUBIC))
            c=Image.new('RGB',(2*ims[0].width+3,BOX+13),(18,18,22)); c.paste(ims[0],(0,13)); c.paste(ims[1],(ims[0].width+3,13)); ImageDraw.Draw(c).text((2,1),f'LOD{sw-1} | LOD{sw}  {pose.strip("_")} {view}, colour {s}, {place}, {px:.0f} px in the game',fill=(255,240,90)); cells.append(c)
    keep=[k for k in range(len(COL)) if any(cells[r*len(COL)+k] for r in range(len(ROWS)))]; W_=2*int(BOX*.72)+3; o=Image.new('RGB',(len(keep)*(W_+8),len(ROWS)*(BOX+19)),(8,8,10))
    for r in range(len(ROWS)):
        for j,k in enumerate(keep):
            if cells[r*len(COL)+k]: o.paste(cells[r*len(COL)+k],(j*(W_+8),r*(BOX+19)))
    strips=[]
    for k in ('stand','walk','raise_','dead'):
        nm=[f'S{sw}_{k}_abc_{l}' for l in (sw-1,sw)]; px=I['dungeon_'+k][nm[0]]['px']; ims=[]
        for n in nm: m=Image.open(X['dungeon_'+k][n]).convert('RGB'); w,h=m.size; r=px*.55; ww=min(w/2,px*(2.1 if k=='dead' else 1.3)); ims.append(m.crop((int(w/2-ww),int(max(h/2-r,0)),int(w/2+ww),int(min(h/2+r,h))))); 
        f_=(o.width/2-4)/ims[0].width; ims=[q.resize((int(q.width*f_),int(q.height*f_)),Image.BICUBIC) for q in ims]; c=Image.new('RGB',(o.width,ims[0].height+14),(18,18,22)); c.paste(ims[0],(0,14)); c.paste(ims[1],(ims[0].width+6,14)); ImageDraw.Draw(c).text((2,1),f'LOD{sw-1} | LOD{sw}  {k.strip("_")}, dungeon, colours a b c, filmed at {px:.0f} px (switch at {I["dungeon_"+k][nm[0]]["want"]:.0f} px)',fill=(255,240,90)); strips.append(c)
    big=Image.new('RGB',(o.width,o.height+sum(c.height+6 for c in strips)),(8,8,10)); big.paste(o,(0,0)); y=o.height
    for c in strips: big.paste(c,(0,y)); y+=c.height+6
    o=big; o.save(O/f'switch_LOD{sw-1}_LOD{sw}.png'); print('BOARD',O/f'switch_LOD{sw-1}_LOD{sw}.png',o.size)
