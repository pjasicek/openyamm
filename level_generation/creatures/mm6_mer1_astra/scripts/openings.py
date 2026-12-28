"""openings.py <out.png>: looks into sleeves, neckline, hem and belt on several frames as the game draws them (front faces only), on magenta: magenta inside an opening is a hole. Every camera has its line of sight into the opening."""
import os,sys; os.environ['CULL']='1'; out=sys.argv[1]; sys.argv=['x']
from posedpics import *
from PIL import Image,ImageDraw
R=[]
def cell(role,i,d,c,w,t):
    m=NEW.M(role)[i]; a=small(view(NEW.ms(m,club=False),d,center=c(NEW,m),wide=w,h=760,ao=4,bg=(1,0,1))); im=Image.fromarray(a); ImageDraw.Draw(im).text((6,4),f'{t} {role} {i}',fill='white',font=font(15)); R.append((np.asarray(im)))
def cuff(b): return lambda A,m: (m[A.ids.index('B_'+b+'Hand'),:3,3]-m[A.ids.index('B_'+b+'Forearm'),:3,3])
def into(role,i,b,k):          # from the hand up the forearm, a little from the side
    m=NEW.M(role)[i]; ax=m[NEW.ids.index('B_'+b+'Hand'),:3,3]-m[NEW.ids.index('B_'+b+'Forearm'),:3,3]; ax/=np.linalg.norm(ax); s=np.cross(ax,[0,0,1.]) if abs(ax[2])<.9 else np.cross(ax,[0,1.,0]); s/=np.linalg.norm(s); t=np.cross(ax,s); return ax*.75+(s*np.cos(k)+t*np.sin(k))*.66
for role,i in (('Standing',0),('Attack',11),('Attack',17),('Jog',5)):
    for b in('R_','L_'):
        for k in (0,3.1): cell(role,i,into(role,i,b,k),at(b+'Hand',(0,0,0)),.24,'cuff '+b[0])
for role,i in (('Standing',0),('Attack',11),('Attack',18),('Death',20),('Dead',0)):
    m=NEW.M(role)[i]; u=m[NEW.ids.index('B_Spine2'),:3,2]; f=-m[NEW.ids.index('B_Spine2'),:3,1]
    for d in (u*.8+f*.6,u*.8-f*.6): cell(role,i,d,at('Neck'),.42,'neck')
    cell(role,i,(u*.75-f*.66),at('Pelvis',(0,0,.03)),.62,'belt'); cell(role,i,-u*.85+f*.5,at('Pelvis',(0,0,-.35)) if role[:2]!='De' else at('Pelvis'),.95,'hem')
n=6; h=max(a.shape[0] for a in R); w=max(a.shape[1] for a in R); o=np.zeros((h*((len(R)+n-1)//n),w*n,3),'u1')
for i,a in enumerate(R): o[i//n*h:i//n*h+a.shape[0],i%n*w:i%n*w+a.shape[1]]=a
Image.fromarray(o).save(out); print(out,o.shape)
