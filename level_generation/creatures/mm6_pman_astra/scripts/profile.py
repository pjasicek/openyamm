"""Fit checks for the two profile silhouettes and the frontal expression."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
from cameras import *
P=Path(__file__).resolve().parents[1]
def roots(data):
    # At every non-frontal root, section the hair across the edge at its midpoint.
    # Measure outward rise from the adjacent skin plane over the first 10 mm of surface.
    v,t,tags=data['v'],data['tri'],data['tags']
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
        if origin[1]<-101 and abs(origin[0])<39:continue
        j,skin=pair if tags[pair[0]]=='Hair' else pair[::-1]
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
    for i,first,bot in ((8,395,1031),(10,397,1026)):
        path=next((P/'references_hd').glob('%02d_*'%i))
        def mask(path):
            im=np.array(Image.open(path))[:,:,3]>127
            return im.shape[1]-1-im[:,::-1].argmax(1) if i==8 else im.argmax(1)
        master=mask(path)
        # The exposed forehead starts below the last wisps of the fringe.
        y=np.arange(first,bot+1)
        model=mask(P/'work'/path.name)[y]
        err=np.abs(model-master[y])
        j=err.argmax()
        out[str(i)]=dict(rows=len(y),first=int(y[0]),last=bot,max_px=float(err[j]),max_pct=float(err[j]*100/height[i]),worst_row=int(y[j]))
    p=projections(6,stats)
    def slope(a,b):
        x,y=np.subtract(b,a)
        return float(np.degrees(np.arctan2(-y,abs(x))))
    for suffix in ('','_R'):
        ref=points[6]
        corner='corner'+suffix
        inner,outer='brow_inner'+suffix,'brow_end'+suffix
        tilt=slope(p[inner],p[outer])
        master=slope(ref[inner],ref[outer])
        mouth=lambda pts:pts[corner][1]-pts['seam'][1]
        out['expression'+suffix]=dict(mouth_px=mouth(p),master_px=mouth(ref),delta_pct=abs(mouth(p)-mouth(ref))*100/height[6],
                           brow_deg=tilt,master_deg=master,error_deg=abs(master-tilt))
    # Face width alone. The projected neck lies behind the mandible in the lower half of 06.
    # Measure visible cheek boundaries above the jaw and follow the actual jaw edge below it.
    _,scale,cx,cy,_=bust[6]
    v=data['v'][data['tri'][data['tags']=='Face']]
    seg=np.stack((v,np.roll(v,1,1)),2).reshape(-1,2,3)
    jaw=np.array([p['mandible%d'%j] for j in range(15)])
    out['face_width']={}
    for y,left,right in [(837,372,885),(873,380,874),(932,433,825),(950,455,805)]:
        if y<=873:
            x=cx+seg[:,:,0]*scale
            h=cy+(1750-seg[:,:,2])*scale
            i=np.logical_xor(h[:,0]<y,h[:,1]<y)
            xx=x[i,0]+(x[i,1]-x[i,0])*(y-h[i,0])/(h[i,1]-h[i,0])
            width=xx.max()-xx.min()
        else:
            width=2*(np.interp(y,jaw[::-1,1],jaw[::-1,0])-cx)
        ref=right-left
        out['face_width'][y]=dict(reference_px=ref,model_px=float(width),error_pct=float(abs(width-ref)*100/height[6]))
    return out

def report(stats):
    out=measure(stats)
    for i in ('8','10'):assert out[i]['max_pct']<=1.5,out
    assert out['roots']['edges']>=56 and out['roots']['max_angle_deg']<=45 and out['roots']['max_height_mm']<=8
    for side in ('expression','expression_R'):
        assert out[side]['delta_pct']<=1,out
    # The second lead review supersedes the slope target with a 2–3 mm inner lift.
    for side in ('brow_inner','brow_inner_R'):
        rise=stats['landmarks_mm'][side][2]-(1750-115.25)
        out[side+'_rise_mm']=rise
        assert 2<=rise<=3,out
    assert all(v['error_pct']<=2 for v in out['face_width'].values()),out
    sheet=Image.new('RGB',(2508,6270),(45,49,55))
    for j,i in enumerate((6,7,8,10,9)):
        path=next((P/'references_hd').glob('%02d_*'%i))
        master=Image.open(path)
        sheet.paste(Image.open(P/'review'/('clay_'+path.name)),(0,1254*j))
        sheet.paste(ImageOps.grayscale(master),(1254,1254*j),master.getchannel('A'))
    sheet.save(P/'review/head_pairs.png')
    return out
