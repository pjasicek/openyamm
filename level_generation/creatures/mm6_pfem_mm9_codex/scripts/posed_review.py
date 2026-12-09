from surface import *
from soft_render import render
from pose import pose_prims
from PIL import Image,ImageDraw
g=Glb(Path(sys.argv[1]));dest=Path(sys.argv[2])
samples=[('Standing',.7,8),('Walk2',.22,20),('Running',.24,42),('Fidget',1.65,15),('Attack',.45,8),('Hit',.38,38),('Death',1.2,60),('Dead',0,30)]
out=Image.new('RGB',(1000,550),'#454b50');d=ImageDraw.Draw(out)
for i,(clip,sec,az) in enumerate(samples):
    prims=pose_prims(g,clip,sec); v=np.vstack([q[0] for q in prims]);cen=(v.min(0)+v.max(0))/2;rad=max(np.ptp(v,axis=0))*.55
    im=Image.fromarray(render(prims,az,8,cen,rad,250)[0])
    x,y=(i%4)*250,(i//4)*275;out.paste(im,(x,y));d.text((x+6,y+254),f'{clip} {sec:g} s',fill='white')
out.save(dest)
