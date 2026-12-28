"""Front-culling studio checks. Read geometry, skin and texture variants back from the GLBs."""
from stage import *
from rast import _l
from export import names,L
from tiers import linear,srgb
from glblib import Glb
import io
from scipy.ndimage import map_coordinates
D=P/'review/stop_b'
def tex(a,uv):
    z=uv[:,::-1]*a.shape[:2]-.5
    return np.stack([map_coordinates(c,z.T,order=1,mode='nearest') for c in a.transpose(2,0,1)],1).astype('f4')
class Studio:
    def __init__(s,trial=False):
        paths={name:L/f'{name}.glb' if trial else Production/f'{value}.glb' for name,value in names.items()}
        s.clips=Stage(paths['body'],{})
        s.models={name:Glb(path) for name,path in paths.items()}
    @lru_cache(maxsize=32)
    def image(s,model,idx):
        g=s.models[model]
        im=g.d['images'][g.d['textures'][idx]['source']]
        view=g.d['bufferViews'][im['bufferView']]
        j=view['byteOffset']
        return np.asarray(Image.open(io.BytesIO(g.B[j:j+view['byteLength']])).convert('RGB'))
    def colors(s,model,mat,uv,tier):
        m=s.models[model].d['materials'][mat]
        def read(id):return tex(s.image(model,id['index']),uv)
        rgb=read(m['pbrMetallicRoughness']['baseColorTexture'])
        normal=read(m['normalTexture'])/127.5-1
        orm=read(m['pbrMetallicRoughness']['metallicRoughnessTexture'])/255
        extra=m['extras']
        if 'openyamm_region_mask' in extra:
            K=read(extra['openyamm_region_mask'])/255
            for ch,ramp in enumerate(s.models[model].d['materials'][mat+tier]['extras']['openyamm_region_ramps']):
                k=K[:,ch]
                ok=k>0
                if not ok.any():continue
                x=linear(rgb[ok])
                y=x@[.2126,.7152,.0722]
                paint=np.array([np.interp(y,np.linspace(*ramp['range'],16),c) for c in np.array(ramp['colors']).T]).T
                rgb[ok]=srgb(x+k[ok,None]*(paint-x))
        return rgb,normal,orm
    def load(s,clip):
        s.clips.load(clip)
        return s
    def geometry(s,i,level,keep,shadow,M):
        model=s.clips
        rows=[]
        for key in keep:
            g=s.models[key]
            m=g.d['meshes'][level+4*int(shadow)]
            for prim in m['primitives']:
                get=lambda n:g.acc(prim['attributes'][n])
                v=get('POSITION')
                n=get('NORMAL')
                if key=='body':
                    t=np.einsum('ijkl,ij->ikl',(model.M[i] if M is None else M)[get('JOINTS_0')],get('WEIGHTS_0'))
                    v=np.einsum('ijk,ik->ij',t[:,:3,:3],v)+t[:,:3,3]
                    n=np.einsum('ijk,ik->ij',t[:,:3,:3],n)
                else:
                    t=model.B['LeafShield' if key=='shield' else 'ForearmBlade'][i]
                    v=v@t[:3,:3].T+t[:3,3]
                    n=n@t[:3,:3].T
                f=g.acc(prim['indices']).reshape(-1,3)
                rows.append((v@C.T,un(n@C.T),get('TEXCOORD_0'),f,key,prim['material']))
        return rows
    def render(s,i,az=0,el=0,at=(0,0,.84),size=1.8,res=510,wh=.72,ss=1,persp=0,level=0,tier=1,shadow=False,keep=('body','blade','shield'),M=None,mono=False):
        rows=s.geometry(i,level,keep,shadow,M)
        v,n,uv=[np.vstack([row[k] for row in rows]) for k in range(3)]
        offset=np.cumsum([0]+[len(row[0]) for row in rows])
        f=np.vstack([row[3].astype(int)+j for j,row in zip(offset,rows)])
        mat=np.concatenate([np.full(len(row[3]),k) for k,row in enumerate(rows)])
        if isinstance(az, str): az, el = VIEW[az]
        a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, r)
        v = np.asarray(v, 'f8'); f = np.asarray(f, 'i4'); n = vnorm(v, f) if n is None else n; R = res * ss; Wd = int(res * (wh or 1))*ss; q = v - np.asarray(at, float); z = -(q @ d)
        proj = R / size * (persp / np.maximum(persp + z, 1e-3) if persp else 1); p = np.stack([Wd / 2 + (q @ r) * proj, R / 2 - (q @ u) * proj, z], 1).astype('f4')
        if persp: p[persp + z < .05, 2] = -1e30
        fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        front=np.sum(fn*(np.array(at)+persp*d-v[f[:,0]]),1)>0 if persp else fn@d>0
        f,mat=f[front],mat[front]
        p = np.ascontiguousarray(p); f = np.ascontiguousarray(f); zb = np.empty(R * Wd, 'f4'); idx = np.empty(R * Wd, 'i4'); bc = np.zeros((R * Wd, 3), 'f4'); _l.rast(ptr(p), ptr(f), len(f), Wd, R, ptr(zb), ptr(idx), ptr(bc))
    
        h=idx>=0
        dest=np.flatnonzero(h)
        fid=idx[h]
        result=np.empty((R*Wd,3),'f4')
        result[:]=[51,56,64]
        light=un(d*.85+u*.88-r*.48)
        for k,(_,_,_,_,key,m) in enumerate(rows):
            j=mat[fid]==k
            ix=dest[j]
            tri=f[fid[j]]
            if not len(ix):continue
            if shadow:result[ix]=[211,196,172];continue
            interp=lambda a:np.einsum('ijk,ij->ik',a[tri],bc[ix])
            nn=un(interp(n))
            if mono:
                c=np.full_like(nn,188)
                rough=.84
            else:
                c,nt,orm=s.colors(key,m,interp(uv),tier)
                rough=orm[:,1]
                a,b=(v[tri[:,j]]-v[tri[:,0]] for j in (1,2))
                (l,o),(j_,k_)=[(uv[tri[:,j]]-uv[tri[:,0]]).T for j in (1,2)]
                sign=np.sign(l*k_-o*j_)[:,None]
                t=un((k_[:,None]*a-o[:,None]*b)*sign)
                t=un(t-nn*(t*nn).sum(1,keepdims=True))
                bit=un(np.cross(nn,t))*np.sign((np.cross(nn,t)*(l[:,None]*b-j_[:,None]*a)*sign).sum(1,keepdims=True))
                nn=un(nn*nt[:,2:]+t*nt[:,:1]+bit*nt[:,1:2])
            val=np.maximum(0,(nn@light+.29)/1.29)
            keylight=.26+1.06*val+.25*np.maximum(0,nn@un(r*.89+d*.31+u*.12))
            shine=(1-rough)**2*np.clip(nn@un(d+light),0,1)**24
            result[ix]=c*keylight[:,None]**.66+shine[:,None]*159
        return Image.fromarray(np.clip(result.reshape(R,Wd,3),0,255).astype('u1')).resize((Wd//ss,res),Image.Resampling.LANCZOS)
def detail(s,tier):
    s.load('Standing')
    board([s.render(12,a,at=(0,-.045,1.51),size=.322,res=700,wh=.97,ss=2,tier=tier,keep=['body']) for a in [0,-43,-90,180]],2,D/f'head_{tier+604}.png')
def models(s,tier):
    from review import fill,pair
    s.load('Standing')
    cells=[]
    for i,angle in enumerate([0,-45,-90,-135,180]):
        pic=s.render(12,angle,res=520,wh=.75,ss=2,tier=tier,size=1.75)
        im=Image.open(P.parent/f'mm6_natf/native_variants/natfsta{i}_{795+tier}.png').convert('RGBA')
        im=im.crop(im.getbbox())
        h=487
        cells.append(pair(fill(im.resize((round(im.width*h/im.height),h),Image.Resampling.NEAREST),520,365),pic))
    cells.append(pair(s.render(12,45,res=520,wh=.702,ss=2,tier=tier),s.render(12,100,res=520,wh=.75,ss=2,tier=tier)))
    board(cells,2,D/f'turn_{tier+604}.png')
if __name__=='__main__':
    s=Studio(True)
    detail(s,1)
    models(s,1)
