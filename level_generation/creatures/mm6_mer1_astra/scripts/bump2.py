"""Does relief stand out or in (rule 13)? Two domes and a dent, written through the same encode() as the bake, on a grey copy of the model -> work/bump/ (maps) and, with pack2.py, work/bump/near/."""
from tx import *
import shutil
B=P/'work/bump'; B.mkdir(exist_ok=True); q=geo('Body'); N=2048; k,t,w=grid(q,N); pos=at(q,q['v'],t,w); n0=unit(at(q,q['n'],t,w)); Nw=n0.copy(); lab=q['lab'][t]
for (x,y,zz),h in (((-.09,-.25,1.12),.012),((.09,-.25,1.12),-.012),((0,-.2,.62),.012)):
    d=pos-[x,0,zz]; d[:,1]=0; r=np.linalg.norm(d,axis=1); R=.045; m=(r<R)&np.isin(lab,['Doublet','Robe'])&(n0[:,1]<-.2); g=-h*np.pi/2/R*np.sin(np.pi*r/R)[:,None]*d/np.maximum(r,1e-6)[:,None]; g=g-n0*(g*n0).sum(1)[:,None]; Nw[m]=unit(n0[m]-g[m]); print('dome' if h>0 else 'dent',m.sum())
im=np.zeros((N*N,3)); im[:]=[0,0,1]; im[k]=encode(q,t,n0,Nw); png(im.reshape(N,N,3)*.5+.5,B/'Body_normal.png')
for a in('Body','Head','Club'):
    s=dict(Body=2048,Head=1024,Club=512)[a]; Image.new('RGB',(s,s),(150,150,150)).save(B/f'{a}_basecolor.png'); Image.new('RGB',(256,256),(10,200,0)).save(B/f'{a}_orm.png')
    if a!='Body': Image.new('RGB',(64,64),(128,128,255)).save(B/f'{a}_normal.png')
Image.new('RGB',(64,64),(0,0,0)).save(B/'Body_mask.png'); (B/'ramps.json').write_text(json.dumps([dict(range=[0,1],colors=[[i/15]*3 for i in range(16)])]*3))
