from PIL import Image,ImageOps
from pathlib import Path
P=Path(__file__).resolve().parents[1]
for name,pattern,n,w in [('old','before_?/0*.png',3,640),('oldfight','before_fight/*.png',6,350)]:
    paths=sorted((P/'review/ingame').glob(pattern))
    h=w*9//16
    out=Image.new('RGB',(w*n,h*((len(paths)+n-1)//n)))
    for i,f in enumerate(paths):
        with Image.open(f) as im:out.paste(ImageOps.contain(im,(w,h)),(i%n*w,i//n*h))
    out.save(P/'work/tmp'/(name+'.png'))
    print(name,len(paths))
