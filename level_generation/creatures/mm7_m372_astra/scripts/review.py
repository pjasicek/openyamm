"""Calibrated clay review of the Blender loop triangles, including split normals."""
from pathlib import Path
import numpy as np, json,ctypes as C
from PIL import Image,ImageDraw,ImageFont,ImageOps
P=Path(__file__).resolve().parents[1]
work=P/'work'
out=P/'review'
s=np.load(work/'surface.npz')
V,T,N,tags,tone=(s[k] for k in ('v','tri','normals','tag','tone'))
marks=json.loads((work/'mesh.json').read_text())['marks']
sections=json.loads((work/'sections.json').read_text())

clay=C.CDLL(str(P/'work/clay.so')).drawClay
clay.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
clay.restype=None


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)

def camera(angle,pitch=0):
    a,b=np.radians([angle,pitch])
    forward=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
    U=np.array([np.cos(a),np.sin(a),0])
    return np.array([U,np.cross(forward,U),forward])

def normals(v,t):
    a,b,c=v[t].transpose(1,0,2)
    raw=unit(np.cross(b-a,c-a))
    n=np.zeros_like(v,dtype=float)
    for k in range(3):np.add.at(n,t[:,k],raw)
    return unit(n)[t]

def visible_triangles(v,angle,w=1500,h=1800,scale=1,T=T):
    q=(v-[0,0,850])@camera(angle).T
    q[:,:2]=q[:,:2]*[1,-1]*scale+[w/2,h/2]
    q[:,2]=5-q[:,2]/1000
    values=np.broadcast_to(np.arange(1,len(T)+1)[:,None],T.shape)
    p=np.ascontiguousarray(np.dstack((q[T],values)),np.float32)
    img=np.zeros((h,w),np.float32)
    z=np.full_like(img,20.)
    clay(w,h,img.ctypes.data,z.ctypes.data,len(T),p.ctypes.data)
    return np.rint(img).astype(int)

def draw(v,t,n,g,axes,center,w,h,scale,distance=0,offset=(0,0),ss=2,key_only=False):
    Q=(v-center)@axes.T
    z=Q[:,2].copy()
    f=scale*distance/(distance-z) if distance else np.full(len(v),scale)
    Q[:,:2]=Q[:,:2]*[1,-1]*f[:,None]+[w/2+offset[0],h/2+offset[1]]
    Q[:,2]=5-z/1000
    U,Z,front=axes
    light=np.maximum(0,n@unit(.65*front-.52*U+.62*Z))
    if key_only:
        val=37+207*light
    else:
        rim=np.maximum(0,n@unit(-.66*front+.74*U+.38*Z))
        fill=np.maximum(0,n@front)
        val=(57+116*light+62*rim**2+43*fill)*(g[:,None]/.42)**.40
    p=np.ascontiguousarray(np.dstack((Q[t]*[ss,ss,1],val)),np.float32)
    img=np.zeros((h*ss,w*ss),np.float32)
    z=np.full_like(img,20.)
    clay(w*ss,h*ss,img.ctypes.data,z.ctypes.data,len(t),p.ctypes.data)
    for size in (3,12):
        for d in (-size,size):
            for axis in (0,1):
                gap=z-np.roll(z,d,axis)
                img-=np.clip(gap*690,0,7)*(gap<.15)
    bg=np.array([54,59,65])+np.linspace(3,-9,ss*h)[:,None,None]
    pix=np.where(z[:,:,None]<19,img[:,:,None]*[1,.99,.97],bg)
    im=Image.fromarray(np.uint8(np.clip(pix,0,255))).resize((w,h),Image.Resampling.LANCZOS)
    mask=np.array(Image.fromarray(np.uint8(z<19)*255).resize((w,h),Image.Resampling.BOX))>=128
    return im,mask,Q[:,:2]

def sheet(name,pictures,cols,labels=None):
    w,h=pictures[0].size
    dh=24 if labels else 0
    board=Image.new('RGB',(w*cols,(h+dh)*((len(pictures)+cols-1)//cols)),(31,35,42))
    for i,im in enumerate(pictures):
        x,y=(i%cols)*w,(i//cols)*(h+dh)
        board.paste(im,(x,y+dh))
        if labels:ImageDraw.Draw(board).text((x+10,y+4),str(labels[i]),fill='#e8dfcd',font=ImageFont.truetype('DejaVuSans.ttf',14))
    board.save(out/(name+'.png'))

def reference(i):
    im=Image.open(next((P/'references_hd').glob('%02d_*.png'%i))).convert('RGBA')
    mask=np.array(im)[:,:,3]>=128
    bg=Image.new('RGB',im.size,(120,120,120))
    bg.paste(im,mask=im.getchannel('A'))
    return bg,mask


# Physical camera per master, with one isotropic scale and a crown anchor.
cameras={6:(0,3.13,636,47),7:(-23.48,2.92472,649.5,40.5),8:(90,2.98,618,35),
         9:(180,2.6,628,20),10:(-90,2.98,636,35)}

def setup(i):
    ref,m=reference(i)
    w,h=ref.size
    if i<5:
        a,e,roll,cx,cy,scale=[(-32.09,2.94,0,516.15,767.91,.85713),(0,4,0,512,762,.866),
            (180,4,0,512,754,.863),(88,3,0,515,763,.867),(-104.8483,2.00825,1.87876,507.676,773.653,.855744)][i]
        axes=camera(a,e)
        s,c=np.sin(np.radians(roll)),np.cos(np.radians(roll))
        axes[:2]=np.array([[c,-s],[s,c]])@axes[:2]
        center=np.array([0,0,849])
        off=(cx-w/2,cy-h/2)
        ok=np.ones_like(m)
    else:
        angle,scale,u,v=cameras[i]
        axes=camera(angle)
        center=np.array([0,0,1698.41])
        off=(u-w/2,v-h/2)
        ok=np.indices(m.shape)[0] < v+scale*215
    return ref,m,ok,axes,center,scale,off

def compare(i,ss=1):
    ref,m,ok,axes,center,scale,off=setup(i)
    w,h=ref.size
    pic,r,q=draw(V,T,N,tone,axes,center,w,h,scale,offset=off,ss=ss)
    score=(m&r&ok).sum()/(ok&(m|r)).sum()
    print(i,round(score,5))
    return ref,pic,q,float(score)

def model(quick):
    data={}
    body=[];heads=[]
    for i in [0,1,2,3,4,6,7,8,9,10]:
        ref,pic,q,score=compare(i,1 if quick else 2)
        data[i]=dict(iou=score,points={k:q[j].round(1).tolist() for k,j in marks.items()})
        if not quick:
            clay=Image.open(work/f'studio_{i}.png').convert('RGBA')
            pic=Image.new('RGB',clay.size,(65,70,76))
            pic.paste(clay,mask=clay.getchannel('A'))
            pic.save(out/f'clay_{i:02}.png')
            Image.blend(pic,ref,.50).save(out/f'overlay_{i:02}.png')
        if i<5:
            body.append(pic.resize((364,546),Image.Resampling.LANCZOS))
        else:
            gray=ImageOps.grayscale(ref).convert('RGB')
            heads.extend(x.resize((456,456),Image.Resampling.LANCZOS) for x in (gray,pic))
    sheet('body',body,5)
    sheet('head_pairs',heads,2)
    (work/'projection.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':
    import sys
    if 'cameras' in sys.argv:
        views={}
        for i in [0,1,2,3,4,6,7,8,9,10]:
            ref,m,ok,axes,center,scale,off=setup(i)
            aim=center+(-axes[0]*off[0]+axes[1]*off[1])/scale
            views[i]=[axes.tolist(),aim.tolist(),scale,*ref.size]
        (work/'cameras.json').write_text(json.dumps(views))
    else:model('quick' in sys.argv)
