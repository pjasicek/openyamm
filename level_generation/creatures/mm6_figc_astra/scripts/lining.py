"""Count visible lining fragments in the same camera with a triangle-ID depth buffer."""
from steel import *
from clay import clay,unit
import json
review=P/'review/s8'
angles=[0,-45,45]
def camera(v,center,azimuth,w,h,span,distance=3000,eye=1397):
    a=np.deg2rad(azimuth)
    direction=np.array([np.sin(a)*distance,-np.cos(a)*distance,eye-center[2]])
    f=unit(direction)
    u=unit(np.cross([0,0,1],f))
    p=(v-center-direction)@np.stack([u,-np.cross(f,u),-f],1)
    p[:,:2]=[w/2,h/2]+p[:,:2]*h*np.linalg.norm(direction)/span/p[:,2:]
    return p
def raster(points,t,w,h,values):
    q=np.ascontiguousarray(np.dstack([points[t],np.broadcast_to(values,(len(t),3))]),np.float32)
    image=np.zeros((h,w),'f')
    depth=np.full_like(image,8000.)
    clay(w,h,image.ctypes.data,depth.ctypes.data,len(t),q.ctypes.data)
    return image
def measure():
    records={}
    for k,times in [('Standing',[0]),('Attack',range(51,67))]:
        tables=[np.load(d/f'{k}_skin.npy',mmap_mode='r') for d in (work/'s5b',out)]
        for t in times:
            for s in range(2):
                for a in [0,45*(1-2*s)]:
                    result=[]
                    which=np.isin(T,plates[s]).all(1)&(tags=='Lining')
                    for table in tables:
                        v=table[t,:len(V)]
                        center=v[sides_data[s][1][0]].mean(0)
                        center[2]=1397
                        q=camera(v,center,a,960,960,600)
                        image=raster(q,T,960,960,which[:,None])
                        result.append(int((image>.5).sum()))
                    records.setdefault('LR'[s]+str(a),{}).setdefault(k,[]).append(result)
    for view,clips in records.items():
        for k,r in clips.items():
            a,b=np.array(r).T
            assert np.all(3*b<=a), (view,k,r)
            print(view,k,'old',a.sum(),'new',b.sum(),'ratio',round(b.sum()/max(1,a.sum()),3),'max',np.max(b/np.maximum(a,1)).round(2),'frame',np.argmax(b/np.maximum(a,1)))
    (review/'lining.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':measure()
