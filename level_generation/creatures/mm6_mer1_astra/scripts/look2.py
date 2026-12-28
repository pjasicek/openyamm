"""look2.py <out.png> [maps folder]: the painted near model in its stand (or any clip) from maps2, colour + normal + roughness, soft key from the upper left: sheets for judging the paint before the game. Import shot(...) for single views."""
import os,sys; _a=sys.argv[1:]; sys.argv=['x']
from play import *
from PIL import Image
from scipy import ndimage as nd
MD=P/(_a[1] if len(_a)>1 else 'work/maps2'); Q={}; ALL=[]; n=0
im=lambda f: np.asarray(Image.open(f).convert('RGB'),'f4')/255
for key in('Body','Head','Club'):
    q=np.load(P/f'work/uv2/{key}.npz'); off=0 if key!='Club' else len(v); f=(F if key!='Club' else D)[q['ids']]+off; Q[key]=dict(c=im(MD/f'{key}_basecolor.png'),n=im(MD/f'{key}_normal.png')*2-1,o=im(MD/f'{key}_orm.png'),f0=n); ALL.append((f,q['uv'].reshape(-1,3,2),np.full(len(f),len(ALL)))); n+=len(f)
FF=np.concatenate([a[0] for a in ALL]); UV=np.concatenate([a[1] for a in ALL]); KI=np.concatenate([a[2] for a in ALL]); KN=['Body','Head','Club']; unit=lambda x:x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
if (MD/'Body_mask.png').exists() and (MD/'ramps.json').exists(): Q['Body']['m']=np.asarray(Image.open(MD/'Body_mask.png').convert('RGB'),'f4')[...,0]/255; RAMP=json.loads((MD/'ramps.json').read_text())
def tex(a,uv):
    h,w=a.shape[:2]; co=[uv[:,1]*h-.5,uv[:,0]*w-.5]; return np.stack([nd.map_coordinates(a[...,c],co,order=1,mode='nearest') for c in range(a.shape[2])],1) if a.ndim==3 else nd.map_coordinates(a,co,order=1,mode='nearest')
def shot(w,az=0,el=0,at=(0,0,.9),size=2.,res=900,tier=0,ss=2,bg=(.33,.37,.45),light=(-.45,.75,.65),cull=None):
    W_=np.asarray(w)*.001; f=FF; keep=np.arange(len(f))
    if cull is not None: a_,e_=np.radians(az),np.radians(el); keep=np.flatnonzero(np.cross(W_[f[:,1]]-W_[f[:,0]],W_[f[:,2]]-W_[f[:,0]])@np.array([np.sin(a_)*np.cos(e_),-np.cos(a_)*np.cos(e_),np.sin(e_)])>0)  # as the game: back faces are not there
    _,idx,bc,z=rast.view(W_,f[keep],(1,1,1),az,el,at,size,res,ss=ss,buffers=True); idx=idx.ravel(); h=idx>=0; k=keep[idx[h]]; b=bc.reshape(-1,3)[h]; R=idx.size; side=int(round(R**.5))
    fn=np.cross(W_[f[:,1]]-W_[f[:,0]],W_[f[:,2]]-W_[f[:,0]]); key_=np.round(W_,5); _,inv=np.unique(key_,axis=0,return_inverse=True); inv=inv.ravel(); vn=np.zeros((inv.max()+1,3)); [np.add.at(vn,inv[f[:,i]],fn) for i in range(3)]; vn=unit(vn)[inv]; N=unit((vn[f[k]]*b[...,None]).sum(1)); uv=(UV[k]*b[...,None]).sum(1); C_=np.zeros((len(k),3)); O_=np.zeros((len(k),3)); Nn=N.copy()
    e1,e2=W_[f[:,1]]-W_[f[:,0]],W_[f[:,2]]-W_[f[:,0]]; d1,d2=UV[:,1]-UV[:,0],UV[:,2]-UV[:,0]; dt=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; dt=np.where(abs(dt)<1e-12,1e-12,dt); T_=unit((e1*d2[:,1:]-e2*d1[:,1:])/dt[:,None]); B_=unit((e2*d1[:,:1]-e1*d2[:,:1])/dt[:,None])
    for i,kn in enumerate(KN):
        m=KI[k]==i
        if not m.any(): continue
        q=Q[kn]; c=tex(q['c'],uv[m]); 
        if tier and 'm' in q:
            r=RAMP[tier]; l=(np.clip(c,0,1)**2.2)@np.array([.2126,.7152,.0722]); x=np.linspace(*r['range'],16); rc=np.stack([np.interp(l,x,np.array(r['colors'])[:,j]) for j in range(3)],1)**(1/2.2); g=tex(q['m'],uv[m])[:,None]; c=c*(1-g)+rc*g
        nt=tex(q['n'],uv[m]); C_[m]=np.clip(c,0,1)**2.2; O_[m]=tex(q['o'],uv[m]); t=T_[k[m]]; t=unit(t-N[m]*(t*N[m]).sum(1)[:,None]); bb=B_[k[m]]; bb=unit(bb-N[m]*(bb*N[m]).sum(1)[:,None]); Nn[m]=unit(t*nt[:,:1]-bb*nt[:,1:2]+N[m]*nt[:,2:])
    a,e=np.radians(az),np.radians(el); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); r=np.array([np.cos(a),np.sin(a),0]); u=np.cross(d,r); L_=unit(r*light[0]+u*light[1]+d*light[2]); H_=unit(L_+d)
    s=.36+.12*Nn[:,2]+1.0*np.clip(Nn@L_,0,1); g=np.clip(O_[:,1],.05,1); p=2/np.maximum(g**4,1e-3)-2; sp=O_[:,0]*.35*(p+2)/8*np.clip(Nn@H_,0,1)**p*np.clip(Nn@L_,0,1); o=np.empty((R,3)); o[:]=np.array(bg)**2.2; o[h]=C_*s[:,None]+sp[:,None];
    o=o.reshape(side,side,3).reshape(res,ss,res,ss,3).mean((1,3)); return np.clip(o,0,1)**(1/2.2)
def save(rows,out): Image.fromarray((np.concatenate([np.concatenate(r,1) for r in rows],0)*255+.5).astype('u1')).save(out)
if __name__=='__main__':
    st=scene(matrices('Standing')[0]); out=_a[0]; hd=(0,-.02,1.56)
    save([[shot(st,az,0,(0,-.05,.9),1.95,800) for az in(0,90,180,-90)]],out); save([[shot(st,az,e,hd,.36,800) for az,e in((0,0),(35,5),(90,0))],[shot(st,az,e,hd,.36,800) for az,e in((180,0),(-45,-20),(0,35))]],out.replace('.png','_head.png'))
