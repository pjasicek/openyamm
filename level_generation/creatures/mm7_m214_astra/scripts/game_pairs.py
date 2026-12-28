"""One-to-one crops of the actual captures. Keep the two columns at the same scale."""
from pathlib import Path
from PIL import Image,ImageDraw
B=Path(__file__).resolve().parents[1]/'review/stop_b'
def build(name,rows):
    width=max(box[2]-box[0] for _,_,_,box in rows)
    sheet=Image.new('RGB',(width*2+12,sum(box[3]-box[1]+24 for _,_,_,box in rows)),(32,38,47))
    pen=ImageDraw.Draw(sheet)
    y=0
    for label,left,right,box in rows:
        for i,path in enumerate((left,right)):
            with Image.open(B/'game'/f'{path}.png') as im:
                assert im.size==(1280,720)
                crop=im.crop(box)
            x=(width+12)*i+(width-crop.width)//2
            pen.text((x+3,y+5),('Current game' if not i else 'Candidate')+'   /   '+label,fill='white')
            sheet.paste(crop,(x,y+24))
        y+=box[3]-box[1]+24
    sheet.save(B/f'{name}.png')
build('game_groups',[
    ('Close','old/01-close','new/01-close',(180,192,1140,682)),
    ('Near','old/02-near','new/02-near',(358,246,922,566))])
build('game_distance',[(f'LOD{i}',f'old_lod{i}/01-group',f'lod{i}/01-group',box)
    for i,box in enumerate([(250,234,1030,660),(413,264,867,494),(512,288,768,424)],1)])
build('game_shot',[(label,f'old_shot/shot_{a:02}',f'shot/shot_{b:02}',(366,245,682,570))
    for label,a,b in [('Nocking',0,2),('Draw',2,4),('Flight',3,5),('Recovery',4,6)]])
