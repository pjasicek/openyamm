"""Close crops of single native frames: head and trunk at eight times size."""
import sys
sys.argv=['x']
from pathlib import Path
exec(Path(__file__).with_name('native_sheet.py').read_text().split("names=sorted")[0])
def crop(n,box,S):
    im,m=spr(n); ys,xs=np.nonzero(m); x0,y0,x1,y1=xs.min(),ys.min(),xs.max(),ys.max(); H=y1-y0
    c=im.crop((int(x0+box[0]*(x1-x0)),int(y0+box[1]*H),int(x0+box[2]*(x1-x0)),int(y0+box[3]*H))); return c.resize((c.width*S,c.height*S),Image.LANCZOS)
def row(cells,out,S=8):
    ims=[crop(n,b,S) for n,b in cells]; o=Image.new('RGB',(sum(i.width+10 for i in ims),max(i.height for i in ims)),BG); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+10
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size)
row([('m444Sa0',(.2,0,.75,.3)),('m444Sa1',(.25,0,.75,.35)),('m444Sa2',(0,0,.85,.35)),('m444Ad0',(.2,0,.75,.35))],'zoom_head',9)
row([('m444Sa0',(0,.1,1,.5)),('m444Ag0',(0,.1,1,.5)),('m444Sa2',(0,.08,1,.7))],'zoom_trunk',7)
row([('m444Sa0',(0,.4,1,1)),('m444Sa3',(0,.3,1,1)),('m444Sa4',(0,.05,1,.7))],'zoom_legs',7)
