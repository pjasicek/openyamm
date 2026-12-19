"""Neutral studio light on the saved triangles. Orthographic reference and perspective trials."""
import ctypes as C
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from inputs import *
import json
draw=C.CDLL(str(W/'clay.so')).drawClay
draw.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
draw.restype=None
surface=dict(np.load(W/'surface.npz'))
stats=json.loads((W/'mesh.json').read_text())
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)

def photo(mesh,angle=0,w=500,h=750,center=(0,0,850),span=1840,distance=0,elevation=0,up=(0,0,1),mask=None,offset=None,roll=0):
    a,e=np.deg2rad([angle,elevation])
    front=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
    U=unit(np.cross(up,front))
    Z=np.cross(front,U)
    c,s=np.cos(np.deg2rad(roll)),np.sin(np.deg2rad(roll))
    U,Z=U*c-Z*s,Z*c+U*s
    def project(p):
        x,y,d=((np.asarray(p)-center)@np.array([U,Z,-front]).T).T
        s=h/span
        if distance:s=s*distance/(distance+d)
        cx,cy=offset if offset else (w/2,h/2)
        return np.stack((cx+x*s,cy-y*s,3000+d),axis=-1)
    Q=project(mesh['v'])
    t=mesh['tri']
    N=mesh['n']
    if N.ndim==2:N=N[t]
    N=unit(N)
    g=mesh.get('tone',np.full(len(t),.4))
    light=np.maximum(0,N@unit(.65*front-.55*U+.72*Z))
    rim=np.maximum(0,N@unit(-.57*front+.79*U+.38*Z))
    fill=np.maximum(0,N@unit(front+.59*U))
    c=(51+119*light+75*rim**2+48*fill)*(g[:,None]/.42)**.42
    p=np.ascontiguousarray(np.dstack((Q[t]*[2,2,1],c)),np.float32)
    if mask is not None:p=np.ascontiguousarray(p[mask])
    img=np.zeros((h*2,w*2),np.float32)
    z=np.full_like(img,1e5)
    draw(w*2,h*2,img.ctypes.data,z.ctypes.data,len(p),p.ctypes.data)
    for size in (3,10,26):
        for d in (-size,size):
            for axis in (0,1):
                gap=z-np.roll(z,d,axis)
                img-=np.clip(gap*7/max(1,size*span/h),0,3.8)*(gap<175)
    alpha=z<1e5
    pix=np.dstack((img,img*.995,img*.98,alpha*255))
    return Image.fromarray(np.uint8(np.clip(pix,0,255))).resize((w,h),Image.Resampling.LANCZOS),project

def background(im):
    canvas=Image.new('RGB',im.size,(73,78,86))
    canvas.paste(im,mask=im.getchannel('A'))
    return canvas

def sheet(ims,cols):
    w,h=ims[0].size
    out=Image.new('RGB',(w*cols,h*((len(ims)+cols-1)//cols)),(50,53,60))
    for j,im in enumerate(ims):out.paste(im,(j%cols*w,j//cols*h))
    return out

# Angle, pixels per mm, projection of (0,38,1700) and lower cut of the bust.
bust={6:(0,3,630,56,1217),7:(-37.5,2.96,600.5,55,1220),8:(89,2.86,644,46,1208),
      9:(180,3,627,54,1217),10:(-89,2.92,589,48,1214)}

def capture(i):
    ref,a,name=reference(i)
    w,h=ref.size
    if i>=6:
        angle,s,x,y,cut=bust[i]
        clay,project=photo(surface,angle,w,h,(0,38,1700),h/s,offset=(x,y))
        clay.paste((0,0,0,0),(0,cut+1,w,h))
    else:
        y,x=np.nonzero(a)
        yaw,elev,roll=[(-40,-4,.4),(0,4,0),(178.8,-8,0),(90,1.5,-.88),(-87.03,1.83,-.43)][i]
        ca,ce,cr=np.cos(np.deg2rad([yaw,elev,roll]))
        sa,se,sr=np.sin(np.deg2rad([yaw,elev,roll]))
        u,v=(surface['v']@np.array([[ca,-sa*se],[sa,ca*se],[0.,ce]])).T
        u,v=u*cr-v*sr,v*cr+u*sr
        s=(np.ptp(y)+1)/np.ptp(v)
        origin=(x.min()+x.max()-s*(u.min()+u.max()))*.5
        dx,dy=(-1.95,6.51) if i==4 else (0,0)
        clay,project=photo(surface,yaw,w,h,(0,0,0),h/s,offset=(origin+dx,y.min()+s*v.max()+dy),elevation=elev,roll=roll)
    b=np.array(clay)[:,:,3]>127
    return ref,clay,project,name,a,b

if __name__=='__main__':
    pics=[]
    for i in list(map(int,sys.argv[1:])):
        ref,clay,pr,name,a,b=capture(i)
        print(name,(a&b).sum()/(a|b).sum())
        pics.append(background(clay).resize((540,540 if i>=6 else 810)))
    sheet(pics,len(pics)).save(W/'check.png')
