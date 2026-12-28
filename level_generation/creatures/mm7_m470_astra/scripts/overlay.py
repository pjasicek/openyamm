"""The sprite's outline laid over the grey figure at equal height: overlay.py bind|glb [out name]. Head from the front, side and back, body from the front and side.
bind = mesh of shape.py in the bind pose (fast, for working); glb = Standing f0 of MODEL. Cyan = edge of the sprite's silhouette, 1 sprite pixel = figure height / 198."""
import sys
which=sys.argv[1]; name=sys.argv[2] if len(sys.argv)>2 else 'overlay'; sys.argv=sys.argv[:1]
from common import *
from PIL import Image,ImageDraw
import importlib.util
spec=importlib.util.spec_from_file_location('raster', W/'fast.py'); fast=importlib.util.module_from_spec(spec); spec.loader.exec_module(fast)
TONE={'Metal':.40,'Nail':.22,'Hollow':.16,'Leather':.42,'Strap':.36,'Crest':.60,'Ivory':.68,'Eye':.7,'Cord':.26}
if which=='bind':
    import shape; v,f,m=shape.verts*.001,shape.tri,A(shape.materials)
else:
    import posed as q; t,w=q.g.world('Standing'); v,f=q.skin(w,0),q.F; m=np.repeat([q.g.j['materials'][p['material']]['name'] for p in q.g.j['meshes'][0]['primitives']],[len(q.g.acc(p['indices']))//3 for p in q.g.j['meshes'][0]['primitives']])
v=v-[0,v[:,1].min(),0]; H=v[:,1].max(); print('height',round(H*1000))
v=v[:,[0,2,1]]*[1,-1,1]; n=fast.vnormals(v,f); col=np.repeat(A([TONE.get(str(k),.56) for k in m])[:,None],3,1)
def native(i,frame='sa'):
    s=Image.open(C/f'mm7_m470/native/m470{frame}{i}.png').convert('RGBA'); return s.crop(s.getbbox())
def panel(i,ang,at,size,res,xc,ref='sa'):
    """at = (height of the middle, size) in m; xc = sprite column (pixels) that lies on the middle of the picture"""
    s=native(i,ref); k=H/s.height*res/size; big=s.resize((round(s.width*k),round(s.height*k)),Image.Resampling.NEAREST); a=np.radians(ang)
    top=round(res/2-(H-at[1])*res/size); left=round(res/2-xc*k)
    card=Image.new('RGB',(res,res),(89,95,103)); card.paste(big.convert('RGB').point(lambda q:255*(q/255)**(1/1.4)),(left,top),big)
    mask=Image.new('L',(res,res)); mask.paste(big.getchannel('A').point(lambda q:255*(q>0)),(left,top)); mk=A(mask)>0
    im=(fast.draw(v,f,col,ang,0,(at[0][0],at[0][1],at[1]),size,res,ss=2,N=n)*255).astype('u1'); im[(im==im[1,1]).all(2)]=(89,95,103)
    e=np.zeros_like(mk); e[1:]|=mk[1:]!=mk[:-1]; e[:,1:]|=mk[:,1:]!=mk[:,:-1]; e[:-1]|=e[1:]; im[e]=(60,240,240)
    mod=(im!=[89,95,103]).any(2)|e
    return card,Image.fromarray(im)
R=[]
f0=native(0); f2=native(2); f4=native(4)
for i,ang,mid,size,xc,h in ((0,0,(0,0),.46,None,1.56),(2,-90,(0,.0),.50,None,1.54),(4,180,(0,0),.50,None,1.54),(0,0,(0,0),1.86,None,.88),(2,-90,(0,0),1.86,None,.88)):
    s=native(i); al=A(s)[:,:,3]>0
    if i==2: q=np.flatnonzero(al[16:26].any(0)); xc=(q[0]+q[-1]+1)/2        # profile: middle between face and hair at eye height, in both
    else: xc=np.mean([np.flatnonzero(al[y]).mean() for y in range(2,8)])
    if i==2: y=H*(1-21/s.height); m_=abs(v[:,2]-y)<H*5/s.height; mid=(0,(v[m_,1].min()+v[m_,1].max())/2)
    R+=list(panel(i,ang,(mid,h),size,720,xc))
out=Image.new('RGB',(720*4,720*3),(31,35,42))
for k,im in enumerate(R): out.paste(im,(k%4*720,k//4*720))
out.save(OUT/(name+'.png')); print(OUT/(name+'.png'))
