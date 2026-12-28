"""Textured pictures of any installed or candidate GLB in one light: Other(path, props={joint: glb}).load(clip).render(frame, az, el, ...). Same light and camera for all, so that models can be judged side by side."""
from stage import *
from rast import _l
from glblib import Glb
import io
from scipy.ndimage import map_coordinates
LW=np.array([.2126,.7152,.0722])
def lin(v): x=np.asarray(v)/255.; return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def enc(v): x=np.clip(v,0,1); return 255*np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
def tex(a,uv):
    uv=uv%1. if (uv.min()<-.01 or uv.max()>1.01) else uv; z=uv[:,::-1]*a.shape[:2]-.5; return np.stack([map_coordinates(c,z.T,order=1,mode='nearest') for c in a.transpose(2,0,1)],1).astype('f4')
class Other:
    def __init__(s,path,props=None):
        s.g=Glb(path); s.s=Stage(path,{}); s.props={k:Glb(p) for k,p in (props or {}).items()}; s.cache={}
    def load(s,clip,): s.s.load(clip); return s
    def image(s,g,i):
        k=(id(g),i)
        if k not in s.cache:
            im=g.d['images'][g.d['textures'][i].get('source',g.d['textures'][i].get('extensions',{}).get('EXT_texture_webp',{}).get('source'))]; b=g.d['bufferViews'][im['bufferView']]; j=b.get('byteOffset',0); s.cache[k]=np.asarray((lambda q: q.convert('RGBA' if q.mode in ('RGBA','LA','PA') else 'RGB'))(Image.open(io.BytesIO(bytes(g.B[j:j+b['byteLength']])))))
        return s.cache[k]
    def colors(s,g,m,uv):
        rd=lambda q:tex(s.image(g,q['index'])[...,:3],uv); pb=m['pbrMetallicRoughness']; n=len(uv); rgb=rd(pb['baseColorTexture']) if 'baseColorTexture' in pb else np.tile(enc(np.array(pb.get('baseColorFactor',[.5]*3)[:3])),(n,1)).astype('f4')
        nt=rd(m['normalTexture'])/127.5-1 if 'normalTexture' in m else np.tile([0,0,1.],(n,1)); orm=rd(pb['metallicRoughnessTexture'])/255 if 'metallicRoughnessTexture' in pb else np.tile([.3,pb.get('roughnessFactor',.8),0],(n,1)); e=m.get('extras',{})
        if 'openyamm_region_mask' in e:
            K=tex(s.image(g,e['openyamm_region_mask']['index']),uv)/255
            for c,r in enumerate(e.get('openyamm_region_ramps',[])):
                k=K[:,c]; ok=k>0
                if ok.any(): x=lin(rgb[ok]); y=x@LW; p=np.array([np.interp(y,np.linspace(*r['range'],len(r['colors'])),q) for q in np.array(r['colors']).T]).T; rgb[ok]=enc(x+k[ok,None]*(p-x))
        return rgb,nt,orm
    def rows(s,i,tier):
        o=[]
        for key,g in [(None,s.g),*s.props.items()]:
            for prim in g.d['meshes'][getattr(s,'level',0)]['primitives']:
                get=lambda n:g.acc(prim['attributes'][n]); v=get('POSITION').astype(float); n=get('NORMAL').astype(float)
                if key is None:
                    w=get('WEIGHTS_0').astype(float); w/=w.sum(1,keepdims=True); t=np.einsum('ijkl,ij->ikl',s.s.M[i][get('JOINTS_0').astype(int)],w); v=np.einsum('ijk,ik->ij',t[:,:3,:3],v)+t[:,:3,3]; n=np.einsum('ijk,ik->ij',t[:,:3,:3],n)
                else: t=s.s.B[key][i]; v=v@t[:3,:3].T+t[:3,3]; n=n@t[:3,:3].T
                m=prim['material']
                for q in prim.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
                    if tier in q['variants']: m=q['material']
                o.append((v@C.T,un(n@C.T),get('TEXCOORD_0').astype(float),g.acc(prim['indices']).reshape(-1,3).astype(int),g,m))
        return o
    def render(s,i=0,az=0,el=0,at=(0,0,.84),size=1.8,res=510,wh=.72,ss_=2,persp=0,tier=1,bg=(51,56,64),flat=False):
        rows=s.rows(i,tier); v,n,uv=[np.vstack([r[k] for r in rows]) for k in range(3)]; off=np.cumsum([0]+[len(r[0]) for r in rows]); f=np.vstack([r[3]+j for j,r in zip(off,rows)]); mat=np.concatenate([np.full(len(r[3]),k) for k,r in enumerate(rows)])
        a,e=np.radians([az,el]); r=np.array([np.cos(a),np.sin(a),0]); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); u=np.cross(d,r); R=res*ss_; W=int(round(res*wh))*ss_
        q=v-np.array(at); z=q@d; k=1/(1-z/persp) if persp else 1.; x,y=q@r*k,q@u*k; S=R/size; p=np.c_[W/2+x*S,R/2-y*S,-z]
        fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); fr=((np.array(at)+persp*d-v[f[:,0]])*fn).sum(1)>0 if persp else fn@d>0
        if persp: fr&=(z[f]<persp*.98).all(1)
        f,mat=f[fr],mat[fr]; p=np.ascontiguousarray(p,'f4'); ff=np.ascontiguousarray(f,'i4'); zb=np.empty(R*W,'f4'); ix=np.empty(R*W,'i4'); bc=np.zeros((R*W,3),'f4'); _l.rast(ptr(p),ptr(ff),len(ff),W,R,ptr(zb),ptr(ix),ptr(bc)); h=np.flatnonzero(ix>=0); fid=ix[h]; out=np.empty((R*W,3),'f4'); out[:]=bg; L=un(d*.85+u*.88-r*.48)
        for j,(_,_,_,_,g,m) in enumerate(rows):
            w=mat[fid]==j; t=f[fid[w]]; pix=h[w]
            if not len(pix): continue
            I=lambda q_:np.einsum('ijk,ij->ik',q_[t],bc[pix]); nn=un(I(n)); c,nt,orm=s.colors(g,g.d['materials'][m],I(uv)); rough,met=orm[:,1],orm[:,2]
            if flat: out[pix]=c; continue
            A,B=(v[t[:,q_]]-v[t[:,0]] for q_ in (1,2)); (l,o),(j_,k_)=[(uv[t[:,q_]]-uv[t[:,0]]).T for q_ in (1,2)]; sg=np.sign(l*k_-o*j_)[:,None]; T=un((k_[:,None]*A-o[:,None]*B)*sg); T=un(T-nn*(T*nn).sum(1,keepdims=True)); Bt=-np.cross(nn,T)*np.sign((np.cross(nn,T)*(l[:,None]*B-j_[:,None]*A)*sg).sum(1,keepdims=True)); nn=un(nn*nt[:,2:]+T*nt[:,:1]+Bt*nt[:,1:2])
            key=.26+1.06*np.maximum(0,(nn@L+.29)/1.29)+.25*np.maximum(0,nn@un(r*.89+d*.31+u*.12)); hv=np.clip(nn@un(d+L),0,1); pw=2/np.maximum(rough,.15)**3; sh=(orm[:,0]*(1-rough)*hv**pw)[:,None]; out[pix]=c*key[:,None]**.66*(1-.25*met[:,None])+sh*(110+c*1.6*met[:,None]*1.5)
        return Image.fromarray(np.clip(out.reshape(R,W,3),0,255).astype('u1')).resize((W//ss_,res),Image.LANCZOS)
SRC=P.parents[2]/'assets_source/worlds'
def natf(where='work/lod'):
    D=P/where; n=dict(body='body.glb',shield='shield.glb',blade='blade.glb') if 'lod' in where else dict(body='mm6_natf.glb',shield='mm6_natf_shield_astra.glb',blade='mm6_natf_blade_astra.glb'); return Other(D/n['body'],{'LeafShield':D/n['shield'],'ForearmBlade':D/n['blade']})
