"""Fit checks for the two profile silhouettes and the frontal expression."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
from cameras import *
P=Path(__file__).resolve().parents[1]
def roots(data):
    # At every non-frontal root, section the hair across the edge at its midpoint.
    # Measure outward rise from the adjacent skin plane over the first 10 mm of surface.
    v,t,tags=1000*data['v'],data['tri'],data['tag']
    adj={}
    for j,f in enumerate(t):
        for a,b in zip(f,np.roll(f,1)):
            adj.setdefault(tuple(sorted((a,b))),[]).append(j)
    norm=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    norm/=np.linalg.norm(norm,axis=1)[:,None]
    angles=[]
    heights=[]
    for (a,b),pair in adj.items():
        if len(pair)!=2 or (tags[pair]=='Hair').sum()!=1:continue
        origin=(v[a]+v[b])/2
        j,skin=pair if tags[pair[0]]=='Hair' else pair[::-1]
        if tags[skin] not in ("Face","Ear","Neck"):continue
        angles.append(np.degrees(np.arccos(norm[j]@norm[skin])))
        x=v[b]-v[a]
        point=origin
        distance=0
        high=0.
        for _ in range(24):
            c=next(k for k in t[j] if k not in (a,b))
            d0=x@(v[c]-origin)
            a,b=(a,c) if (x@(v[a]-origin))*d0<0 else (b,c)
            end=v[c]+(v[a]-v[c])*d0/(x@(v[c]-v[a]))
            step=np.linalg.norm(end-point)
            if distance+step>=10:end=point+(end-point)*((10-distance)/step)
            high=max(high,(end-origin)@norm[skin])
            distance+=step
            if distance>=10:break
            point=end
            j=next(k for k in adj[tuple(sorted((a,b)))] if k!=j)
            if tags[j]!='Hair':break
        heights.append(high)
        if angles[-1]>45 or high>8:print('Root',origin,angles[-1],high)
    return dict(edges=len(angles),max_angle_deg=float(max(angles)),max_height_mm=float(max(heights)))

def measure(stats):
    data=np.load(P/'work/surface.npz')
    out={'roots':roots(data)}
    for i,first,bot in ((8,253,809),(10,249,816)):
        path=next((P/'references_hd').glob('%02d_*'%i))
        def mask(path):
            im=np.array(Image.open(path))[:,:,3]>127
            return im.shape[1]-1-im[:,::-1].argmax(1) if i==10 else im.argmax(1)
        master=mask(path)
        # The exposed forehead starts below the last wisps of the fringe.
        y=np.arange(first,bot+1)
        model=mask(P/'work'/path.name)[y]
        err=np.abs(model-master[y])
        j=err.argmax()
        out[str(i)]=dict(rows=len(y),first=int(y[0]),last=bot,max_px=float(err[j]),max_pct=float(err[j]*100/height[i]),worst_row=int(y[j]))
    p=projections(6,stats)
    ref=points[6]
    out['mouth_width_px']=abs(p['corner'][0]-p['corner_R'][0])
    out['width_error_pct']=100*abs(out['mouth_width_px']-(ref['corner'][0]-ref['corner_R'][0]))/height[6]
    out['corner_error_pct']=max(abs(p[c][1]-ref[c][1]) for c in ('corner','corner_R'))*100/height[6]
    a,scale,cx,cy=bust[6]
    v=data['v'][data['tri'][data['tag']=='Face']]*1000
    seg=np.stack((v,np.roll(v,1,1)),2).reshape(-1,2,3)
    x=cx+scale*(seg[:,:,0]*np.cos(np.radians(a))+(seg[:,:,1]+18)*np.sin(np.radians(a)))
    h=cy+(1649.7-seg[:,:,2])*scale
    out['face_width']={}
    for y,left,right in [(680,434,834),(714,448,818),(766,499,774)]:
        i=np.logical_xor(h[:,0]<y,h[:,1]<y)
        xx=x[i,0]+(x[i,1]-x[i,0])*(y-h[i,0])/(h[i,1]-h[i,0])
        width=np.ptp(xx)
        out['face_width'][y]=dict(width=width,master=right-left,error_pct=abs(width-(right-left))*100/height[6])
    # Measure her left skin outline against 06, then reflect the mesh in
    # model space to view her right side at the same three-degree angle.
    tri=data['tri'][np.isin(data['tag'],['Face','Neck'])]
    v=data['v'][tri]*1000
    seg=np.stack((v,np.roll(v,1,1)),2).reshape(-1,2,3)
    h=cy+(1649.7-seg[:,:,2])*scale
    out['jaw_and_neck']={}
    for side,sign in [('left',1),('right',-1)]:
        x=cx+scale*(sign*seg[:,:,0]*np.cos(np.radians(a))+(seg[:,:,1]+18)*np.sin(np.radians(a)))
        extent=[]
        for y in range(600,861):
            i=(h[:,0]<y)!=(h[:,1]<y)
            xx=x[i,0]+(x[i,1]-x[i,0])*(y-h[i,0])/(h[i,1]-h[i,0])
            extent.append(float(xx.max()-650))
        # One additional cheek pick at 600. Continue the straight neck to 860.
        ref=np.interp(np.arange(600,861),[600,640,700,720,740,760,780,800,820,860],
                      [206,193,176,164,154,153,152,151,151,151])
        err=abs(ref-extent)
        out['jaw_and_neck'][side]=dict(max_px=float(max(err)),worst_row=int(600+err.argmax()),
                                      px_from_650=np.round(extent,2).tolist())
        assert err.max()<=10,(side,err.max())
    return out

if __name__=='__main__':
    print(roots(np.load(P/'work/surface.npz')))
