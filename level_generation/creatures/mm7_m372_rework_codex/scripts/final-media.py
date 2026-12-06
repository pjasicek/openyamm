"""Build compact, consistently cropped evidence sheets from the exact game and browser captures."""
from pathlib import Path
from PIL import Image,ImageDraw
import json
p=Path(__file__).resolve().parents[1];r=p/'review'
def sheet(rows,dest,w,h):
    cv=Image.new('RGB',(len(rows[0])*w,len(rows)*(h+18)),'#282a2b');paint=ImageDraw.Draw(cv)
    for y,row in enumerate(rows):
        for x,(f,label,box) in enumerate(row):
            a=Image.open(f).convert('RGB')
            if box:a=a.crop(tuple(int(a.size[i%2]*v) for i,v in enumerate(box)))
            a.thumbnail((w,h));cv.paste(a,(x*w+(w-a.width)//2,y*(h+18)+18))
            paint.text((x*w+4,y*(h+18)+2),label,fill='white')
    cv.save(r/dest,quality=91)
rows=[]
for tag in ('native','before','after'):
    imgs=sorted((r/'game'/tag).glob('*.png'))
    assert len(imgs)==9
    rows.append([(f,tag+' '+f.stem.split('_')[-1],(.385,.22,.615,.79)) for f in imgs])
sheet(rows,'mm7-nine.jpg',150,225)
rows=[]
for tag in ('princess','town'):
    rows.append([(r/'game'/(tag+suffix)/(tag+suffix+'_standing.png'),name,None) for suffix,name in [('-native','Native'),('-before','Installed'),('','Candidate')]])
sheet(rows,'xeen-consumers.jpg',410,231)
rows=[]
for tag in ('face','standing','attack_melee','hit','death'):
    rows.append([(r/'matched'/f'{i}_{tag}.png',f'{i} '+tag,(.50,0,1,1)) for i in range(376,382)])
sheet(rows,'six-looks.jpg',177,198)
for band,distance,levels in [('near',290,(0,1,2,3)),('middle',720,(1,2)),('far',1800,(2,3))]:
    for j in range(3):
        data=[]
        for i in range(376+3*j,379+3*j):
            row=[]
            for tag in ('levels_before','levels'):
                for level in levels:
                    f=next((r/'game'/tag).glob(f'*{band}_{i}_lod{level}.png'))
                    box={'near':(.40,.16,.60,.82),'middle':(.445,.34,.555,.65),'far':(.469,.424,.531,.57)}[band]
                    row.append((f,('old' if tag.endswith('before') else 'new')+f' {i} L{level}',box))
            data.append(row)
        sheet(data,f'levels/{band}_{j+1}.jpg',138,220 if band=='near' else 150)
