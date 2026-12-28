"""native Standing front and side bitmaps x5 with a height grid (220 px figure), joints of my Standing drawn on the side"""
import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus/scripts')
from strip import *
r=Rig(); o=np.load(P/'work/clips.npz'); p=o['Standing|p'][0]; X=r.skin(o['Standing|R'][:1],o['Standing|p'][:1])[0]; K=5; out=[]
for v,fl in ((0,0),(2,0)):
    im=Image.open(P/f'review/lead_native/raw/m612sa{v}_a.png').convert('RGBA'); im=im.transpose(0) if fl else im; al=np.asarray(im)[:,:,3]>0; ys=np.flatnonzero(al.any(1)); xs=np.flatnonzero(al.any(0)); b=Image.new('RGBA',im.size,(45,48,54,255)); b.alpha_composite(im); f=ys.max()+1; c=int((xs.min()+xs.max())/2); W=112
    for mine in (0,1):
        if mine: a=cells(r,o['Standing|R'],o['Standing|p'][:,0],[0],0 if v==0 else -90,0,at=(0,0,1.7041/2),size=2*W*.007746,res=2*W*K,wh=1.,floor=False)[0]; g=Image.fromarray((np.clip(a[:,:,:3],0,1)*255).astype('u1'))
        else: g=b.convert('RGB').crop((c-W,f-222,c+W,f+2)).resize((2*W*K,224*K),0)
        d=ImageDraw.Draw(g); H=g.height
        for h in range(0,221,10): y=(H/2+(110-h)*K) if mine else (222-h)*K; d.line([(0,y),(g.width,y)],fill=(230,200,60) if h%50==0 else (110,110,110)); d.text((2,y-11),str(h),fill=(255,255,0))
        out.append(np.asarray(g)/255.)
h=min(x.shape[0] for x in out); w=min(x.shape[1] for x in out); rast.sheet([x[:h,:w] for x in out],4,P/'review/stopB/clay/5_heights_grid.png')
