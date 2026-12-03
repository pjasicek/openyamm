"""Build comparison contact sheets from the original viewer and native engine PNGs."""
from common import P
from PIL import Image,ImageDraw,ImageFont
r=P/'review';tiers=['mm8-A','mm8-B','mm8-C','xeen-A']
def sheet(path, groups, height, width, crop=None):
    out=Image.new('RGB',(len(groups[0])*width,len(groups)*(height+26)),(38,42,45));d=ImageDraw.Draw(out)
    for y,row in enumerate(groups):
        for x,(f,label) in enumerate(row):
            im=Image.open(f).convert('RGB')
            if crop:
                im=im.crop(crop(f) if callable(crop) else crop)
            im.thumbnail((width,height),Image.Resampling.LANCZOS)
            xx=x*width+(width-im.width)//2;yy=y*(height+26)
            out.paste(im,(xx,yy+24));d.text((x*width+6,yy+5),label,fill='white')
    out.save(path,quality=91)
for tier in tiers:
    if (r/f'matched/{tier}_hit.png').exists():
        sheet(r/f'{tier}.jpg',[[(r/f'matched/{tier}_{s}.png',f'{tier}  {s}   |   Source   /   Candidate')] for s in ['standing','walk','leap','impact','hit']],335,760,(0,104,1250,658))
if (r/'matched/mm8-A_sprint_LOD3.png').exists():
    sheet(r/'lods.jpg',[[(r/f'matched/mm8-A_{s}_LOD{lod}.png',f'LOD {lod}  {s}   |   Source   /   Candidate') for s in ['mouth','sprint']] for lod in range(4)],210,540)
for world in ['mm8','xeen']:
    if (r/f'game/after/{world}/lod3.png').exists():
        sheet(r/f'game/{world}-comparison.jpg',[[(r/f'game/{side}/{world}/{s}.png',f'{world.upper()}   {side}   {s}') for side in ['before','after']] for s in ['standing','walk2','attack','hit']],250,450)
        sheet(r/f'game/{world}-lods.jpg',[[(r/f'game/{side}/{world}/lod{lod}.png',f'{world.upper()}   {side}   LOD {lod}') for side in ['before','after']] for lod in range(4)],210,380)
if (r/'game/after/mm8/shadow-3/d1900_lod3.png').exists():
    comparisons=[[(r/f'game/{s}/mm8/shadow-{quality}/d{d}_lod{lod}.png',f'{s}  shadow {quality}   {d} units   LOD {lod}') for s in ['before','after'] for quality in [1,3]] for d,lod in [(480,0),(480,1),(480,3),(990,2),(1900,3)]]
    sheet(r/'game/shadows.jpg',comparisons,160,290)
    regions={'d480':(260,300,1320,775),'d990':(480,295,1150,660),'d1900':(606,302,1006,572)}
    sheet(r/'game/shadow-detail.jpg',comparisons,190,360,lambda f:regions[f.stem.split('_')[0]])
