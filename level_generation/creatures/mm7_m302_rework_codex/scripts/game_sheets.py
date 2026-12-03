"""Show the cohorts and unmodified Xeen residents at equal scale in the three private roots."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
versions=['original','v1','candidate']
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
def sheet(world,groups,out,columns=3):
    width,height=460,302
    image=Image.new('RGB',(columns*width,len(versions)*height),'#1c2125');d=ImageDraw.Draw(image)
    for row,version in enumerate(versions):
        folder=P/'review/game'/version/world
        receipt=json.loads((folder/'receipt.json').read_text())
        for col,(stem,label) in enumerate(groups):
            filename=next(k for k in receipt['shots'] if k.endswith(stem+'.png'))
            with Image.open(folder/filename) as shot:
                w,h=shot.size
                crop=(.20,.31,.80,.99) if world=='mm7' else (.23,.18,.77,.99)
                im=shot.crop(tuple(round(a*b) for a,b in zip(crop,[w,h,w,h]))).convert('RGB')
                im.thumbnail((width-4,height-32),Image.Resampling.LANCZOS)
                x=width*col;y=height*row
                image.paste(im,(x+(width-im.width)//2,y+30))
                d.text((x+10,y+3),f'{version}   ·   {label}',font=font,fill='white')
    image.save(P/'review/sheets'/out,quality=94)
sheet('mm7',[(f'cohort_{g}',f'IDs {322+i*3}–{324+i*3}') for i,g in enumerate('abc')],'engine_mm7.jpg')
sheet('mm7',[(f'lod_{i}',f'forced LOD{i}') for i in range(4)],'engine_lods.jpg',4)
sheet('xeen',[('stock_322','322 front'),('stock_322_side','322 club profile'),('stock_325','325 front')],'engine_xeen.jpg')
import subprocess,sys
subprocess.run([sys.executable,P/'scripts/palette_check.py'],check=True)
versions=['candidate']
sheet('mm7',[(f'far_{group}_{level}',f'{group.upper()} · LOD{level}') for group in 'abc' for level in (2,3)],'engine_far_palettes.jpg',6)
# Keep the distant silhouettes at their actual pixel size.
canvas=Image.new('RGB',(960,462),'#1c2125');d=ImageDraw.Draw(canvas)
for row,version in enumerate(['original','v1','candidate']):
    folder=P/'review/game'/version/'distance'
    receipt=json.loads((folder/'receipt.json').read_text())
    forced=[next(v for f,v in receipt['shots'].items() if f.endswith('distance_'+level+'.png')) for level in ('0','3')]
    assert forced[0]!=forced[1],(version,'empty or identical forced distance captures')
    for col,name in enumerate(('auto','0','3')):
        file=next(f for f in receipt['shots'] if f.endswith('distance_'+name+'.png'))
        with Image.open(folder/file) as im:
            w,h=im.size
            patch=im.crop((w//2-155,h//2-60,w//2+155,h//2+64))
        x=col*320;y=row*154
        canvas.paste(patch,(x,y+28));d.text((x+5,y+2),version+'  ·  LOD '+name,font=font,fill='white')
canvas.save(P/'review/sheets/engine_distance.jpg',quality=97)
