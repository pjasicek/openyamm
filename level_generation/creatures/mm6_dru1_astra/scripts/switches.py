"""FMP-style switch pairs at the three receding thresholds, plus full-resolution crops."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont,ImageStat
review=Path(__file__).resolve().parents[1]/'review'
out=review/'lods'
gate=json.loads((review/'gate_s4.json').read_text())
font=ImageFont.truetype('DejaVuSans-Bold.ttf',16)
def title(page,x,y,text):
    ImageDraw.Draw(page).text((x,y),text,fill='#ebd5af',font=font)
def sheet(width,height):
    return Image.new('RGB',(width,height),'#1c2026')
def compare(tiers,name):
    page=sheet(1192,65+486*len(tiers))
    title(page,24,17,'Tier')
    switches=[(104,266,450),(673,125,180),(975,76,72)]
    for level,(x,width,height) in enumerate(switches):
        title(page,x,17,f'LOD {level} / {level+1}     ·     {height} px')
    for row,(tier,label) in enumerate(tiers):
        top=50+486*row
        title(page,36,top+220,label)
        frames=[]
        close=sheet(1370,726)
        title(close,25,12,f'{label}    /    Standing at frame 0    ·    viewer pixels')
        for j,count in enumerate(gate['triangles']):
            im=Image.open(review/f'shots/{tier}{j}.png').convert('RGB')
            assert im.size==(1036,763)
            if tier!='rear':
                r,g,b=ImageStat.Stat(im.crop((419,542,444,583))).mean
                assert (g>r+6,r>g+8,b>r+6)['abc'.index(tier)],(tier,j,r,g,b)
            crop=im.crop((351,50,685,707))
            frames.append(crop)
            close.paste(crop,(8+j*340,63))
            title(close,25+j*340,38,f'LOD {j}     /     {count:,} triangles')
        close.save(out/f'close_{tier}.png')
        for level,(x,width,height) in enumerate(switches):
            for j in (0,1):
                # The viewer fronts measure 629 pixels from hood to sole.
                im=frames[level+j]
                thumb=im.resize((round(im.width*height/629),round(im.height*height/629)),Image.Resampling.LANCZOS)
                page.paste(thumb,(x+j*width+(width-thumb.width)//2,top+(470-thumb.height)//2))
        ImageDraw.Draw(page).line((20,top+477,1172,top+477),fill='#484e56')
    page.save(out/name)
compare([('a','A · 722'),('b','B · 723'),('c','C · 194')],'tiers.png')
compare([('rear','A rear')],'rear.png')

with Image.open(out/'tiers.png') as tiers, Image.open(out/'rear.png') as rear:
    page=sheet(tiers.width,tiers.height+rear.height)
    page.paste(tiers)
    page.paste(rear,(0,tiers.height))
    page.save(review/'s4b/lods.png')
