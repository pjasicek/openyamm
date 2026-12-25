#!/usr/bin/env python3
"""x2 original sprites without drift (pilot: the MM6 goblin, 59 frames, 3 colours).

The native frame owns the outline, position, shading and colour. An archived x2 redraw (image generation, drifted) only
supplies detail finer than a native pixel, as a brightness ratio:
  1. each redraw is warped onto its native frame (dense matching of shape, hue and local contrast);
  2. one master frame per animation and view supplies the detail; it reaches the other frames along the motion measured
     between neighbouring native frames, and only what no master frame shows comes from the frame's own redraw;
  3. native colours x ratio, for every palette, reduced to one index image that fits all of them together.
Python with numpy, scipy and opencv: python goblin_x2.py OUTPUT_FOLDER
"""
import json, multiprocessing as mp, pickle, struct, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
R=Path(__file__).resolve().parents[3]; A=R/'assets_dev/engine/original_sprites/atlases/mm6_gob'; L=R/'assets_legacy/sprites_new_mm6_20261015/mm6_gob'
SRC=R/'assets_source/creatures/mm6/backups/20261004/native_runtime_retired'
cv2.setNumThreads(1); FORK=mp.get_context('fork')
W,H=355,289
man=json.load(open(A/'manifest.json')); old=json.load(open(L/'manifest.json'))
def pal(v): return np.frombuffer((A/f'atlas/pal{v}.rgba8').read_bytes(),np.uint8).reshape(256,4)[:,:3]
_bmp=None
def bmp(name):
    global _bmp
    if _bmp is None: _bmp={p.stem.lower():p for p in SRC.rglob('*') if p.suffix.lower()=='.bmp'}
    b=_bmp[name].read_bytes(); off=struct.unpack_from('<I',b,10)[0]; w,h=struct.unpack_from('<ii',b,18); s=(w+3)//4*4
    return np.frombuffer(b,np.uint8,s*abs(h),off).reshape(abs(h),s)[::-1 if h>0 else 1,:w]
def native(name):
    f=man['frames'][name]; w,h=f['atlas_xywh'][2:]; ox,oy=f['crop_origin_px']
    b=bmp(name); ys,xs=np.nonzero(b); c=b[ys.min():ys.max()+1,xs.min():xs.max()+1]
    assert c.shape==(h,w),(name,c.shape,w,h)
    out=np.zeros((H,W),np.uint8); out[int(oy):int(oy)+h,int(ox):int(ox)+w]=c; return out
_pages={}
def restored(name):
    f=old['frames'][name]; p=f['page']
    if p not in _pages: _pages[p]=Image.open(L/old['pages'][p]['base']).convert('RGBA')
    x,y,w,h=f['atlas_xywh']; im=_pages[p].crop((x,y,x+w,y+h)); ox,oy=f['crop_origin_px']; dw,dh=f.get('draw_size_px',[w,h])
    # place with subpixel origin, premultiplied
    a=np.asarray(im,np.float32)/255; a=np.dstack([a[...,:3]*a[...,3:],a[...,3]])
    sx,sy=w/dw,h/dh; ch=[Image.fromarray(a[...,i]).transform((2*W,2*H),Image.AFFINE,(sx,0,-ox*sx,0,sy,-oy*sy),Image.BILINEAR) for i in range(4)]
    return np.dstack([np.asarray(c) for c in ch])
def rgba(ix,v): p=pal(v).astype(np.float32)/255; a=(ix>0).astype(np.float32); return np.dstack([p[ix]*a[...,None],a])
def down(x): return (x[::2,::2]+x[1::2,::2]+x[::2,1::2]+x[1::2,1::2])/4
def show(x,bg=(.35,.37,.4)): return (np.clip(x[...,:3]+(1-x[...,3:])*np.array(bg),0,1)*255).astype(np.uint8)
NAMES=sorted(man['frames'])
G=lambda x,s: cv2.GaussianBlur(x,(0,0),s,borderType=cv2.BORDER_CONSTANT) if s>0 else x
up=lambda x: cv2.resize(x,(x.shape[1]*2,x.shape[0]*2),interpolation=cv2.INTER_CUBIC)
def nblur(c,a,s):
    "blur of colours inside the figure only (c premultiplied)"
    d=G(a,s); return G(c,s)/np.maximum(d,1e-3)[...,None] if c.ndim==3 else G(c,s)/np.maximum(d,1e-3)
def features(x):
    c,a=x[...,:3],x[...,3]; col=c/np.maximum(a,1e-3)[...,None]*(a>.05)[...,None]
    s=col.sum(2)+.12; op=np.dstack([(col[...,1]-col[...,0])/s,(col[...,1]-col[...,2])/s])*a[...,None]
    l=np.sqrt(np.maximum(col.mean(2),0))*a
    out=[1.5*G(a,.7),4*G(op[...,0].astype(np.float32),.7),3*G(op[...,1].astype(np.float32),.7)]
    for k in (3,7):
        m=nblur(l,a,k); v=np.sqrt(np.maximum(nblur(l*l/np.maximum(a,1e-3),a,k)-m*m,0))+.03
        out.append(.45*G(((l-m*a)/v*(a>.5)).astype(np.float32),.6))
    return np.dstack(out).astype(np.float32)
def warp(x,u):
    h,w=u.shape[:2]; gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    return cv2.remap(x,gx+u[...,0],gy+u[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def shift_init(fn,fr):
    "best whole-figure shift at quarter size"
    a=cv2.resize(fn,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); b=cv2.resize(fr,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
    best=(1e9,0,0)
    for dy in range(-5,6):
        for dx in range(-8,9):
            e=((a-np.roll(b,(-dy,-dx),(0,1)))**2).sum()
            if e<best[0]: best=(e,dx*4,dy*4)
    return best[1],best[2]
def register(FN,FR,init=None):
    "flow at native size between two feature images: N(p) ~ R(p+u(p))"
    H0,W0=FN.shape[:2]
    # work inside the box that holds both figures
    e=(np.abs(FN).sum(2)+np.abs(FR).sum(2))>.05; ys,xs=np.nonzero(e.any(1))[0],np.nonzero(e.any(0))[0]
    y0,y1,x0,x1=max(ys[0]-12,0),min(ys[-1]+13,H0),max(xs[0]-12,0),min(xs[-1]+13,W0); fn,fr=FN[y0:y1,x0:x1],FR[y0:y1,x0:x1]
    h,w=fn.shape[:2]; dx,dy=shift_init(fn,fr) if init is None else (0,0); u=np.zeros((h,w,2),np.float32); u[...]=(dx,dy)
    if init is not None: u=init[y0:y1,x0:x1].copy()
    for f,sm,it in ((.25,2.2,60),(.5,2.0,60),(1,1.8,24),(1,1.2,16))[0 if init is None else 1:]:
        a=cv2.resize(fn,None,fx=f,fy=f,interpolation=cv2.INTER_AREA) if f<1 else fn; b=cv2.resize(fr,None,fx=f,fy=f,interpolation=cv2.INTER_AREA) if f<1 else fr
        v=cv2.resize(u,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)*f
        for _ in range(it):
            q=warp(b,v); r=a-q; gx=(cv2.Sobel(q,-1,1,0,ksize=3)+cv2.Sobel(a,-1,1,0,ksize=3))/16; gy=(cv2.Sobel(q,-1,0,1,ksize=3)+cv2.Sobel(a,-1,0,1,ksize=3))/16
            # local least squares (Lucas-Kanade window), then smoothing
            k=1.6; A,B,C=(G((gx*gx).sum(2),k)+.004,G((gx*gy).sum(2),k),G((gy*gy).sum(2),k)+.004); P,Q=G((gx*r).sum(2),k),G((gy*r).sum(2),k)
            D=A*C-B*B; s=np.dstack([(C*P-B*Q)/D,(A*Q-B*P)/D]); n=np.linalg.norm(s,axis=2,keepdims=True); s*=np.minimum(1,1/np.maximum(n,1e-6))
            v=G(v+s.astype(np.float32),sm)
            # the blur's zero border must not pull the flow in
            v/=np.maximum(G(np.ones(v.shape[:2],np.float32),sm),1e-3)[...,None]
        u=cv2.resize(v,(w,h),interpolation=cv2.INTER_LINEAR)/f
    U=np.empty((H0,W0,2),np.float32); U[...]=(dx,dy); U[y0:y1,x0:x1]=u
    return U,FN,warp(FR,U)
def alpha2(a):
    "the native outline without its stairs: half level of a slightly blurred x2 mask, one-pixel soft edge"
    b=G(np.kron(a,np.ones((2,2),np.float32)),1.5); return np.clip((b-.5)*4.2+.5,0,1)
OWN={}
def own(n):
    Rf=restored(n).astype(np.float32); u,fn,fq=register(features(rgba(native(n),745).astype(np.float32)),features(down(Rf)))
    return Rf,u,fn,np.sqrt(G(((fn-fq)**2).sum(2),2.0))
def ratio_of(Rf,u,S=2.0):
    U=up(u)*2; W=warp(Rf,U); aw=W[...,3]; lw=np.sqrt(np.maximum((W[...,:3]/np.maximum(aw,.05)[...,None]).mean(2),0))*aw
    d=(lw/np.maximum(aw,.05)+.05)/(nblur(lw,aw,S)+.05); ok=np.clip(G((aw>.6).astype(np.float32),1.5)*2-1,0,1)
    return np.log(np.clip(d,.45,1.9)),ok
def prepare(n): return n,own(n)
def compose(ix,ld,variants):
    out={}; a=alpha2((ix>0).astype(np.float32)); m=(ix>0).astype(np.float32); m2=np.kron(m,np.ones((2,2),np.float32))
    for v in variants:
        n=np.sqrt(np.maximum(rgba(ix,v),0)).astype(np.float32); n2=np.kron(n[...,:3],np.ones((2,2,1),np.float32))
        base=nblur(n2,m2,1.15); fine=n2/np.maximum(m2,1e-3)[...,None]-nblur(n2,m2,2.0)
        # no texture on nearly white metal: it would only sparkle
        calm=np.clip((.98-base.max(2))/.25,.12,1); c=np.clip(base*np.exp(ld*calm)[...,None]+.35*nblur(fine*m2[...,None],m2,.6),0,1)**2; out[v]=np.dstack([c*a[...,None],a]).astype(np.float32)
    return out
def chains():
    c=[]
    for k in range(5):
        s=['gobwa'+q+str(k) for q in 'abcdef']; c.append([[s[2],s[1],s[0]],[s[2],s[3],s[4],s[5]]])
    at=['gobat'+q+'0' for q in 'abcdef']; c.append([[at[2],at[1],at[0]],[at[2],at[3],at[4],at[5]]])
    fi=['gobfi'+q+'0' for q in 'abcdef']; c.append([[fi[0]]+[f] for f in fi[1:]])
    dy=['gobdy'+q+'0' for q in 'abcdef']; c.append([[dy[2],dy[1],dy[0]],[dy[2],dy[3],dy[4],dy[5]]])
    wi=['gobwi'+q+'0' for q in 'abcdef']; c.append([[wi[2],wi[1],wi[0]],[wi[2],wi[3],wi[4],wi[5]]])
    return c+[[['gobsta'+str(k)]] for k in range(5)]
def trust(fn,fq,v,tight):
    e=np.sqrt(G(((fn-fq)**2).sum(2),1.6)); t=np.clip(1.7-e/tight,0,1)
    J=np.abs(np.gradient(v[...,0],axis=1))+np.abs(np.gradient(v[...,1],axis=0))+np.abs(np.gradient(v[...,0],axis=0))+np.abs(np.gradient(v[...,1],axis=1))
    return (t*np.clip(1.8-G(J.astype(np.float32),1.5)/.5,0,1)).astype(np.float32)
def detail(m,v):
    Rf,um,_,em=OWN[m]; tot=um if v is None else (v+warp(um,v)).astype(np.float32); d,ok=ratio_of(Rf,tot); t=np.clip(1.6-em/.55,0,1).astype(np.float32)
    return d,ok*np.clip(up(t if v is None else warp(t,v)),0,1)
def blend(cands):
    "first source where it is valid, then the next; seams at natural places are softened"
    ld=np.zeros_like(cands[0][0]); left=np.ones_like(ld); sh=[]
    for d,t in cands: w=left*G(t,1.0); ld+=w*d; left=left-w; sh.append(w)
    return ld,sh
def chain(c):
    res={}; key=c[0][0]; fk=OWN[key][2]; d0,t0=detail(key,None); full={key:(d0,t0)}
    for path in c:
        v=None; tr=None
        for p,n in zip(path,path[1:]):
            step,_,fq=register(OWN[n][2],OWN[p][2]); ts=trust(OWN[n][2],fq,step,.42)
            v=step if v is None else (step+warp(v,step)).astype(np.float32); tr=ts if tr is None else ts*warp(tr,step)
            # each step hands on what it already carries, so detail once placed stays the same
            pd,pt=full[p]; U=up(step)*2; carried=warp(pd,U); ct=warp(pt,U)*np.clip(up(ts),0,1)
            # directly from the master where that match also holds: one resampling instead of several
            dm,tm=detail(key,v); own=detail(n,None)
            ld,sh=blend([(dm,tm*np.clip(up(tr),0,1)),(carried,ct),own]); full[n]=(ld,np.clip(sum(sh),0,1)); res[n]=[float(s[np.kron(native(n)>0,np.ones((2,2)))>0].mean()) for s in sh]
    out={}
    for n,(ld,t) in full.items(): out[n]=(compose(native(n),ld*np.clip(t,0,1),(745,746,747)),ld,detail(n,None)[0],res.get(n,[1.]))
    return out
def quantise(rgb,vs):
    "one index per pixel, the best for all palettes at once (0 stays transparent)"
    table=np.hstack([np.sqrt(pal(v)[1:]/255.) for v in vs]); a=rgb[vs[0]][...,3]; on=a>=.5
    want=np.hstack([np.sqrt(np.clip(rgb[v][on][:,:3]/a[on][:,None],0,1)) for v in vs]); d,i=cKDTree(table).query(want)
    out=np.zeros(a.shape,np.uint8); out[on]=i+1; return out,float(np.sqrt((d**2).mean()/len(vs)/3)*255)
def restore():
    with ProcessPoolExecutor(8,mp_context=FORK) as ex: OWN.update(ex.map(prepare,NAMES))
    res={}
    with ProcessPoolExecutor(8,mp_context=FORK) as ex:
        for r in ex.map(chain,chains()): res.update(r)
    return res
def package(res,target):
    "cook an x2 indexed atlas with the original sprites' own packer"
    sys.path.insert(0,str(R/'tools')); from cook_original_sprites import pack
    vs=[int(v) for v in man['variants']]; crops,errors=[],[]
    for n in NAMES:
        ix,e=quantise(res[n][0],vs); errors.append(e); ys,xs=np.nonzero(ix); y,x=int(ys.min()),int(xs.min()); crops.append((ix[y:ys.max()+1,x:xs.max()+1],int(x),int(y)))
    place,pages=pack([c[0].shape for c in crops]); sheets=[np.zeros((h,w),np.uint8) for w,h in pages]; frames={}
    for n,(ix,ox,oy),(p,x,y) in zip(NAMES,crops,place):
        h,w=ix.shape; sheets[p][y:y+h,x:x+w]=ix; frames[n]={'page':p,'atlas_xywh':[x,y,w,h],'crop_origin_px':[ox,oy]}
    target=Path(target); (target/'atlas').mkdir(parents=True,exist_ok=True); doc=dict(man,pixels_per_logical_pixel=2,frames=frames)
    with tempfile.TemporaryDirectory() as t:
        t=Path(t); (t/'atlas').mkdir()
        for i,s in enumerate(sheets): s.tofile(t/f'atlas/page-{i}.r8')
        for v in man['variants'].values():
            for root in (t,target): (root/v['lookup']).write_bytes((A/v['lookup']).read_bytes())
        src={k:v for k,v in doc.items() if k!='texture_profile'}; src.update(schema_version=1,pages=[{'size':s,'base':f'atlas/page-{i}.r8'} for i,s in enumerate(pages)])
        doc['pages']=[{'size':s,'texture':f'runtime/page-{i}.oyatlas'} for i,s in enumerate(pages)]
        (t/'manifest.json').write_text(json.dumps(src)); (target/'manifest.json').write_text(json.dumps(doc,separators=(',',':'))+'\n')
        subprocess.run([R/'build/game/openyamm_sprite_atlas_cook',t,target],check=True,stdout=subprocess.DEVNULL)
    return errors,sum(f.stat().st_size for f in target.rglob('*') if f.is_file()),crops
def main():
    out=Path(sys.argv[1]); t0=time.time(); res=restore(); errors,size,crops=package(res,out/'mount/engine/original_sprites/atlases/mm6_gob')
    (out/'frames').mkdir(exist_ok=True); worst=0; iou=1
    for n,(ix,ox,oy) in zip(NAMES,crops):
        full=np.zeros((2*H,2*W),np.uint8); full[oy:oy+ix.shape[0],ox:ox+ix.shape[1]]=ix
        for v in map(int,man['variants']): Image.fromarray(np.dstack([pal(v)[full],(full>0)*np.uint8(255)])).save(out/f'frames/{n}_{v}.png')
        m=native(n)>0; a=(down((full>0)[...,None]*1.)[...,0]); ys,xs=np.mgrid[:H,:W]; c=lambda z:np.array([(xs*z).sum(),(ys*z).sum()])/z.sum()
        worst=max(worst,float(np.abs(c(a)-c(m*1.)).max())); b=a>.5; iou=min(iou,(b&m).sum()/(b|m).sum())
    print(f'{len(NAMES)} frames in {time.time()-t0:.0f} s; worst centre shift {worst:.3f} native px, lowest outline overlap {iou:.3f}; '
          f'palette error {np.mean(errors):.1f}/255; {size/1e6:.2f} MB (native {sum(f.stat().st_size for f in A.rglob("*") if f.is_file())/1e6:.2f} MB)')
if __name__=='__main__': main()
