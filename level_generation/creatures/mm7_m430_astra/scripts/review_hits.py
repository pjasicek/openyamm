"""Recheck the float32 coverage outliers at higher precision and subpixel spacing."""
import pose as p
from coverage import *
from guides import raster
from boards import cap,tile
from PIL import Image,ImageDraw
assert p.final
def depth(x,f,S,both):
    ids=np.full((S,S),-1,'i4')
    bc=np.empty((S,S,2),'f4')
    z=np.zeros((S,S),'f4')
    raster(S,len(f),*[a.ctypes.data for a in (f,x,ids,bc,z)],both)
    return 1/np.maximum(z,1e-8)
rows=[]
for l,c,i in [(0,'Fidget',4),(1,'Death',41),(1,'Death',42),(1,'Death',43),(1,'Death',44),(1,'Dead',0),(3,'Standing',48),(3,'Fidget',53)]:
    p.read(l)
    x=p.motion(c)[1](i)[:p.gear]
    f=p.faces[p.faces[:,0]<p.gear].astype('i')
    center=(x.min(0)+x.max(0))*.5
    scale=(n-2)/2.62
    empty=np.zeros((len(f),9),'f4')
    rgb=np.zeros((n,n,3),'f4');ids=np.zeros((n,n),'i4')
    L=np.ones(9,'f4')
    for r,u,d in angles:
        y=(x-center)@np.array([r,-u,-d]).T
        y[:,:2]=n/2+y[:,:2]*scale
        t=np.ascontiguousarray(y[f[:,[0,2,1]]],'f4')
        z=np.full((n,n),1e9,'f4');allz=z.copy()
        for cull,buf in [(1,z),(0,allz)]:
            C.raster(len(f),pf(t),pf(empty),pf(empty),n,n,pf(buf),pf(rgb),pi(ids),pf(L),cull)
        for a,b in np.argwhere(z-allz>.025):
            el=np.degrees(np.arcsin(d[2]))
            # +r points right. The camera azimuth is its angle to world X.
            az=np.degrees(np.arctan2(r[1],r[0]))%360
            y[:,2]+=4
            point=np.array([b+.5,a+.5])
            patch=y.copy();patch[:,:2]=(y[:,:2]-point)*31+15.5
            patch=np.ascontiguousarray(patch)
            diff=depth(patch,f,31,False)-depth(patch,f,31,True)
            print(l,c,i,round(az),round(el),'at',a,b,'delta mm',round(float(z[a,b]-allz[a,b])*1000,3),'double centre',round(diff[15,15]*1000,4),'over 25 mm',int((diff>.025).sum()),'of 961')
            at=center+((b+.5-n/2)*r-(a+.5-n/2)*u)/scale
            image=p.pic(p.motion(c)[1](i),az,el,at,.31,394)
            pen=ImageDraw.Draw(image);pen.ellipse((185,185,209,209),outline='#ffa554',width=2)
            rows.append(cap(image,f'L{l}    {c} {i}     {az:.0f}° / {el:.0f}°'))
assert len(rows)==8
tile([rows[:4],rows[4:]],'visibility')
