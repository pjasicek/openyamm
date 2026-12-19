"""Switch-size triptychs and 300 px inspection crops of the exported meshes."""
from compare6 import *
from PIL import ImageDraw,ImageFont
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
def row(images,space=4):
    width=sum(i.width for i in images)+(len(images)-1)*space
    height=max(i.height for i in images)
    out=Image.new('RGB',(width,height),(24,28,35))
    x=0
    for im in images:
        out.paste(im,(x,(height-im.height)//2))
        x+=im.width+space
    return out
def block(images,title):
    width=max(i.width for i in images)
    out=Image.new('RGB',(width,34+sum(i.height+6 for i in images)),(24,28,35))
    ImageDraw.Draw(out).text((7,6),title,font=font,fill=(227,213,181))
    y=34
    for im in images:
        out.paste(im,((width-im.width)//2,y))
        y+=im.height+6
    return out
def switches():
    panels=[]
    for k,(clip,j) in enumerate(poses6):
        a=[0,-35,35,-80,35,80,-35,-35,80,0][k]
        group=[]
        for level,height in [(2,180),(3,72)]:
            pics=[Image.fromarray(render(k,a,height,l,o)[0]) for l,o in ((level,True),(level,False),(0,False))]
            large=[im.resize((4*im.width,4*im.height),Image.Resampling.NEAREST) for im in pics]
            group.extend([row(pics),row(large)])
        desc=f'{k+1:02d}    {clip}    {j/60:.3f} s    {a}°'
        panel=block([row([group[1],block([group[0],group[3],group[2]],'LOD2 native   /   LOD3 4× and native')],14)],
                    desc+'       •       LOD2 at 180 px, 4×       •       Each trio reads Stage 5, Stage 6, LOD0')
        panel.save(work/f'plate6_{k}.png')
        panels.append(panel)
    block(panels,'Warlock     /     Far switches     •     180 px and 72 px     •     Stage 5, Stage 6, LOD0').save(r4/'switch.png')
def forced():
    panels=[]
    for l in (2,3):
        pics=[]
        for a in angles:
            pics.append(block([Image.fromarray(render(0,a,300,l)[0])],f'{a}°'))
        panels.append(block([row(pics)],f'LOD{l}    /    300 px'))
    block(panels,'Forced levels    •    inspection only').save(r4/'forced.png')
if __name__=='__main__':
    switches()
    forced()
