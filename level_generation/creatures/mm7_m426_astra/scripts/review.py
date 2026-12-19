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

def draw(v,t,n,g,axes,center,w,h,scale,distance=0,offset=(0,0),ss=2):
    Q=(v-center)@axes.T
    z=Q[:,2].copy()
    f=scale*distance/(distance-z) if distance else np.full(len(v),scale)
    Q[:,:2]=Q[:,:2]*[1,-1]*f[:,None]+[w/2+offset[0],h/2+offset[1]]
    Q[:,2]=5-z/1000
    U,Z,front=axes
    light=np.maximum(0,n@unit(.65*front-.52*U+.62*Z))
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

def compare(i):
    ref,m=reference(i)
    w,h=ref.size
    distance=0
    if i<5:
        axes=camera([-30.72,0,180,96.5,-98.98][i],[.62,0,0,4,-2.1][i])
        center=np.array([0,0,885])
        xyz=(V-center)@axes.T
        if i in (0,3):
            distance=8186 if not i else 6150
            xyz[:,:2]/=1-xyz[:,2:]/distance
        y,x=np.where(m)
        scale=(np.ptp(y)+1)/np.ptp(xyz[:,1])
        mid=(xyz.max(0)+xyz.min(0))/2
        off=((x.min()+x.max()+1-w)/2-mid[0]*scale,(y.min()+y.max()+1-h)/2+mid[1]*scale)
        ok=np.ones_like(m)
    else:
        angle,pitch,scale,u,v=[(-2,-1,3.21,627,29),(-34,0,3.18,629,23),
             (90,0,3.10,607,28),(180,0,2.24,627,23),(-90,0,3.18,646,15)][i-6]
        axes=camera(angle,pitch)
        center=np.array([0,-22,1770])
        off=(u-w/2,v-h/2)
        # Compare crown to chin, preserving the unmasked hair behind the ears.
        ok=np.indices(m.shape)[0] < v+scale*246
    pic,r,q=draw(V,T,N,tone,axes,center,w,h,scale,distance,offset=off)
    score=(m&r&ok).sum()/(ok&(m|r)).sum()
    print(i,round(score,5))
    if i>=6:
        from landmarks import features
        points=features(i,ref,pic,m,r,{k:q[j] for k,j in marks.items()},scale*246,out)
    else:points={}
    return ref,pic,q,float(score),points

def model():
    data={}
    body=[];heads=[];ov=[];oh=[]
    for i in [0,1,2,3,4,6,7,8,9,10]:
        ref,pic,q,score,points=compare(i)
        data[i]=dict(iou=score,landmarks=points,points={k:q[j].round(1).tolist() for k,j in marks.items()})
        if i in (1,2,3):
            name={1:'front',2:'back',3:'side'}[i]
            sheet('s1b/'+name,[ImageOps.grayscale(ref).convert('RGB'),pic],2)
        if i<5:
            body.append(pic.resize((480,720),Image.Resampling.LANCZOS))
            ov.append(Image.blend(pic,ref,.50).resize((416,624),Image.Resampling.LANCZOS))
        else:
            gray=ImageOps.grayscale(ref).convert('RGB')
            heads.extend(x.resize((500,500),Image.Resampling.LANCZOS) for x in (gray,pic))
            oh.append(Image.blend(pic,ref,.50).resize((400,400),Image.Resampling.LANCZOS))
    sheet('body',body,5)
    sheet('body_overlay',ov,5)
    sheet('head_pairs',heads,2)
    sheet('head_overlay',oh,5)
    (work/'projection.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__': model()
