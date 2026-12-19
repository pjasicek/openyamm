from shoulders import w,poses
from PIL import Image,ImageDraw,ImageFont
src=w/'s6/crops'
dst=w.parent/'review/s6'
font=ImageFont.truetype('DejaVuSans-Bold.ttf',24)
def pairs(name,items):
    bg=(31,36,43)
    tile=Image.open(src/(items[0][0]+'.png'))
    width,height=tile.width+10,tile.height+57
    sheet=Image.new('RGB',(width*2,height*(len(items)//2)),bg)
    draw=ImageDraw.Draw(sheet)
    for i,(key,title) in enumerate(items):
        tile=Image.open(src/(key+'.png')).convert('RGBA')
        x,y=(i%2)*width+5,(i//2)*height
        draw.rectangle((x,y+46,x+tile.width,y+46+tile.height),fill=(88,100,115))
        draw.text((x+15,y+9),title,font=font,fill=(229,205,158) if i%2 else (225,232,240))
        sheet.paste(tile,(x,y+46),tile)
    sheet.save(dst/name)
pairs('camera.png',[(key+str(f),f'{title}    /    Attack     {f/60:.3f} s') for f in [54,58,63] for key,title in [('5b','Installed'),('new','Stage 6')]])
pairs('shoulders.png',[(f'plate{i}',f'{k}     {f/60:.3f} s') for i,(k,f) in enumerate(poses)])
