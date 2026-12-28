"""Grey close pictures in the bind pose for working: look2.py game|fine name az el x y z size [...] in mm (glTF axes); writes work/claude/look2.png"""
import sys
which,*q=sys.argv[1:]; sys.argv=[sys.argv[0]]+(['--fine'] if which=='fine' and 0 else [])
from common import *
import importlib.util
from PIL import Image
spec=importlib.util.spec_from_file_location('raster', W/'fast.py'); fast=importlib.util.module_from_spec(spec); spec.loader.exec_module(fast)
if which=='fine': d=np.load(W/'detail_surface.npz'); v,f,m=d['v'].astype(float),d['f'],d['mat']
elif which=='old': import runpy; d=np.load(P/'work/before_final1/detail_surface.npz'); v,f,m=d['v'].astype(float),d['f'],d['mat']
else: import shape; v,f,m=shape.verts*.001,shape.tri,A(shape.materials)
v=v[:,[0,2,1]]*[1,-1,1]; n=fast.vnormals(v,f)
tone={'Metal':.40,'Nail':.22,'Hollow':.16,'Leather':.42,'Strap':.36,'Crest':.60,'Ivory':.68,'Eye':.75,'Cord':.26}
col=np.repeat(A([tone.get(k,.56) for k in m])[:,None],3,1); ims=[]
for i in range(0,len(q),6):
    a,e,x,y,z,s=map(float,q[i:i+6]); ims.append(Image.fromarray((fast.draw(v,f,col,a,e,(x*.001,-z*.001,y*.001),s*.001,800,ss=2,N=n)*255).astype('u1')))
c=min(3,len(ims)); out=Image.new('RGB',(800*c,800*((len(ims)+c-1)//c)))
for i,k in enumerate(ims): out.paste(k,(i%c*800,i//c*800))
out.save(W/'look2.png')
