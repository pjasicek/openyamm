"""Neutral studio light on the saved triangles. Orthographic reference and perspective trials."""
import ctypes as C
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
import sys
import json
P=Path(__file__).resolve().parents[1]
W=P/'work'
R=P/'review'
def reference(i):
    path=next((P/'references_hd').glob(f'{i:02}*.png'))
    im=Image.open(path).convert('RGBA')
    return im,np.array(im)[:,:,3]>127,path.stem
draw=C.CDLL(str(W/'clay.so')).drawClay
draw.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
draw.restype=None
surface=dict(np.load(W/'surface.npz'))
stats=json.loads((W/'mesh.json').read_text())
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)

def photo(mesh,angle=0,w=500,h=750,center=(0,0,850),span=1840,distance=0,elevation=0,up=(0,0,1),mask=None,offset=None,roll=0,color=False):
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
    tags=mesh.get("tags",np.full(len(t),""))
    tones=dict(Eye=.62,Pupil=.003,Iris=.047,Brow=.095,Lash=.1,Beard=.17,Coif=.326,Glove=.18,Binding=.22,
               Mail=.23,Strap=.20,Gusset=.09,Lining=.14,Belt=.15,Dye=.35,Blue=.35,Panel=.53,Tabard=.53)
    g=np.array([tones.get(k,.42) for k in tags])
    if color:g=np.full(len(t),.4)
    light=np.maximum(0,N@unit(.65*front-.55*U+.72*Z))
    rim=np.maximum(0,N@unit(-.57*front+.79*U+.38*Z))
    fill=np.maximum(0,N@unit(front+.59*U))
    c=(51+119*light+75*rim**2+48*fill)*(g[:,None]/.42)**.42
    c+=62*np.maximum(0,N@unit(.87*front-.25*U+.4*Z))**22*mesh.get('steel',np.zeros(len(t)))[:,None]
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
    if color:
        codes=np.unique(mesh['color'],axis=0,return_inverse=True)
        p[:,:,3]=(codes[1].flatten() if mask is None else codes[1].flatten()[mask])[:,None]
        z.fill(1e5)
        ids=np.zeros_like(z)
        draw(w*2,h*2,ids.ctypes.data,z.ctypes.data,len(p),p.ctypes.data)
        rgb=codes[0][ids.astype(int)]
        # Diagnostic colour only. Three stripes follow the chest in its A-pose coordinates.
        if 'Dye' in tags:
            p[:,:,3]=0
            dye=tags=='Dye'
            ids=np.flatnonzero(dye if mask is None else dye&mask)
            if len(ids):
                q=surface['v'][t[ids]]
                p[np.flatnonzero(dye if mask is None else dye[mask]),:,3]=q[:,:,2]+.57*q[:,:,0]
                z.fill(1e5)
                field=np.zeros_like(z)
                draw(w*2,h*2,field.ctypes.data,z.ctypes.data,len(p),p.ctypes.data)
                rgb[(field>1054)&(field<1190)&((field-1054)%48<32)]=[225,222,215]
        pix=np.dstack((rgb*(img/184)[:,:,None],alpha*255))
    else:pix=np.dstack((img,img*.995,img*.98,alpha*255))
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


bust={6:(0,3.15,626,10),7:(-42,2.987,642,39),8:(86.82,3.117,622,41),
      9:(180,3.37,627,46),10:(-86.82,3.117,632,41)}
def capture(i):
    ref,a,name=reference(i)
    w,h=ref.size
    if i>=6:
        angle,s,x,y=bust[i]
        clay,project=photo(surface,angle,w,h,(0,-15,1718),h/s,offset=(x,y),elevation={8:8.5,10:8.5,7:.9,9:10}.get(i,0),mask=(surface['tri'].max(1)<stats['head_end'])&(surface['tags']!='Test'))
    else:
        y,x=np.nonzero(a)
        yaw,elev,roll=[(-29.7,4.82,1.5),(-1.79,3.54,.095),(184,6,.16),(88,8,-.34),(-88.5,-3.2,1.65)][i]
        ca,ce,cr=np.cos(np.deg2rad([yaw,elev,roll]))
        sa,se,sr=np.sin(np.deg2rad([yaw,elev,roll]))
        u,v=(surface['v']@np.array([[ca,-sa*se],[sa,ca*se],[0.,ce]])).T
        u,v=u*cr-v*sr,v*cr+u*sr
        s=(np.ptp(y)+1)/np.ptp(v)
        origin=(x.min()+x.max()-s*(u.min()+u.max()))*.5
        dx,dy={0:(-23,6),4:(11,2),3:(-5,-1),1:(-.64,2.94),2:(-1,6)}.get(i,(0,0))
        clay,project=photo(surface,yaw,w,h,(0,0,0),h/s,offset=(origin+dx,y.min()+s*v.max()+dy),elevation=elev,roll=roll)
    b=np.array(clay)[:,:,3]>127
    return ref,clay,project,name,a,b
