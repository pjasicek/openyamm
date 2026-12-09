from surface import *
from soft_render import render
from pose import pose_prims
from PIL import Image,ImageDraw
g=Glb(Path(sys.argv[1])); out=Image.new('RGB',(960,760))
for i,(clip,sec,az,style) in enumerate([('Standing',.6,0,'face'),('Standing',.6,28,'face'),('Standing',.6,100,'face'),('Standing',.6,0,'chest'),('Walk2',.22,10,'full'),('Attack',.44,12,'chest')]):
 prims=pose_prims(g,clip,sec); v=prims[1][0]; cen=(v.min(0)+v.max(0))/2;rad=.176
 if style=='chest':cen[1]-=.18;rad=.335
 if style=='full':
    body=prims[0][0];cen=(body.min(0)+v.max(0))*.5;cen[0]=0;rad=.94
 im=Image.fromarray(render(prims,az,3,cen,rad,370)[0]).crop((25,0,345,370));out.paste(im,((i%3)*320,(i//3)*380))
out.save(Path(sys.argv[2]))
