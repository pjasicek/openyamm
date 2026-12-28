"""Grey pictures of the two meshes in the bind pose, for working (not for the lead): look.py game|fine <view name...>"""
import sys
which,*views=sys.argv[1:]
sys.argv=[sys.argv[0]]
from common import *
import importlib.util
from PIL import Image
spec=importlib.util.spec_from_file_location('raster', W/'fast.py'); fast=importlib.util.module_from_spec(spec); spec.loader.exec_module(fast)
if which=='fine': d=np.load(W/'detail_surface.npz'); v,f,m=d['v'].astype(float),d['f'],d['mat']
else:
    import shape; v,f,m=shape.verts*.001,shape.tri,A(shape.materials)
v=v[:,[0,2,1]]*[1,-1,1]; n=fast.vnormals(v,f)
tone={'Metal':.40,'Nail':.22,'Hollow':.16,'Leather':.42,'Strap':.36,'Crest':.60,'Ivory':.68,'Eye':.7}
col=np.repeat(A([tone.get(k,.56) for k in m])[:,None],3,1)
V=dict(front=(0,4,(0,0,.88),1.86),back=(180,4,(0,0,.88),1.86),side=(-90,3,(0,0,.88),1.86),quarter=(-40,4,(0,0,.88),1.86),
       hips=(-20,2,(0,-.02,.92),.62),hipsb=(160,2,(0,.02,.92),.62),chest=(12,6,(0,-.05,1.22),.56),chestb=(180,4,(0,.05,1.22),.56),knee=(-25,2,(-.12,0,.5),.42),kneeb=(-150,2,(-.12,0,.5),.42),
       legside=(-90,3,(-.13,0,.62),.62),cuff=(-70,6,(-.35,.03,1.05),.34),cuffin=(20,6,(-.35,.03,1.05),.34),foot=(-60,14,(-.18,-.07,.09),.36),footin=(60,14,(-.18,-.07,.09),.36),
       mouth=(0,2,(0,-.13,1.52),.15),mouthl=(40,2,(0.03,-.12,1.52),.15),maneu=(-110,-12,(0,.05,1.50),.46),mane=(-90,8,(0,.02,1.55),.56),maneb=(180,10,(0,.05,1.52),.56),maneq=(-140,14,(0,.02,1.55),.56),manef=(-30,6,(0,-.02,1.60),.44),armb=(170,6,(-.20,.02,1.33),.34),front3=(0,2,(0,-.05,1.62),.44),arm=(-20,4,(-.25,.02,1.27),.42))
ims=[Image.fromarray((fast.draw(v,f,col,a,e,at,s,1000,ss=2,N=n)*255).astype('u1')) for a,e,at,s in (V[k] for k in views)]
w=sum(i.width for i in ims); out=Image.new('RGB',(w,1000)); x=0
for i in ims: out.paste(i,(x,0)); x+=i.width
out.save(W/f'look_{which}.png'); print(W/f'look_{which}.png')
