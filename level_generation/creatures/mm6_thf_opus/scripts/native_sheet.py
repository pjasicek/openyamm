"""Native thf sprites enlarged: all views of the stand, the walk per view, every action. Also zooms of single frames."""
import glob
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm6_thf/native'; BG=(120,124,130)
def spr(n):
    im=Image.open(N/f'{n}.png').convert('RGBA'); o=Image.new('RGB',im.size,BG); o.paste(im,(0,0),im); return o,im.getbbox()
def sheet(names,S,cols,out,box=(35,0,200,245)):
    ims=[spr(n)[0].crop(box) for n in names]; ims=[i.resize((i.width*S,i.height*S),Image.LANCZOS) for i in ims]
    w,h=ims[0].size; rows=(len(ims)+cols-1)//cols; o=Image.new('RGB',((w+6)*cols,(h+6)*rows),(40,40,40))
    for k,i in enumerate(ims): o.paste(i,((k%cols)*(w+6),(k//cols)*(h+6)))
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size)
if __name__=='__main__':
    sheet([f'thfstaa{v}' for v in '01234'],3,5,'stand',(50,0,180,245))
    for v in '01234': sheet([f'thfwal{f}{v}' for f in 'abcdef'],3,6,f'walk{v}',(40,0,176,245))
    sheet([f'thfatt{f}0' for f in 'abcdef'],4,3,'attack',(5,0,180,245))
    sheet([f'thfwin{f}0' for f in 'abcdef'],3,6,'hit',(55,0,175,245))
    sheet([f'thfdyi{f}0' for f in 'abcdef'],3,3,'death',(35,0,200,245))
    sheet([f'thffid{f}0' for f in 'abcdef'],3,6,'fidget',(55,0,175,245))
    sheet(['thfstaa0','thfstaa1','thfstaa2'],14,3,'zoom_head',(85,0,140,62))
    sheet(['thfstaa0','thfstaa1'],8,2,'zoom_trunk',(60,40,175,150))
    sheet(['thfstaa0','thfstaa1'],8,2,'zoom_legs',(60,130,175,245))
