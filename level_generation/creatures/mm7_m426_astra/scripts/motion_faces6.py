"""Additional face-mask measurements in the moving full figures, including occluded profiles."""
from compare6 import *
from daylight import clay
from faces5 import face

def mask(k,a,h):
    batch=pose(k,0,False)
    (w,y),center,span=frame(k,a,h)
    q=(np.concatenate([b[0] for b in batch])-center)@camera(a).T
    q[:,:,:2]=[w*2,y*2]+q[:,:,:2]*[1,-1]*4*y/span
    q[:,:,2]=5-q[:,:,2]*.001
    tags=np.r_[np.zeros(len(batch[0][0])),face,np.zeros(len(batch[2][0]))]
    data=np.ascontiguousarray(np.dstack((q,np.broadcast_to(tags[:,None],q.shape[:2]))),'f')
    which=np.zeros((4*y,4*w),'f')
    depth=np.full_like(which,20.)
    clay(int(4*w),int(4*y),which.ctypes.data,depth.ctypes.data,len(data),data.ctypes.data)
    return which.reshape(y,4,w,4).mean((1,3))>=.5
if __name__=='__main__':
    rows=[]
    for k,(clip,j) in enumerate(poses6):
        for a in angles:
            for h in (180,120):
                use=mask(k,a,h)
                if not use.any():continue
                base=render(k,a,h,0)[0]
                pic=render(k,a,h,2)[0]
                err=abs((base.astype(float)-pic)@LUMA)
                cc,count=nd.label(use&(err>20),np.ones((3,3)))
                worst=int(np.bincount(cc.ravel())[1:].max()) if count else 0
                mean=float(err[use].mean())
                rows.append(dict(clip=clip,j=j,a=a,h=h,pixels=int(use.sum()),mae=round(mean,4),area=worst))
    (r4/'moving_faces.json').write_text(json.dumps(rows,indent=2))
    print(len(rows),max(rows,key=lambda a:a['mae']),max(rows,key=lambda a:a['area']))
    print([r for r in rows if r['area']>6 or r['mae']>4])
    assert all(r['area']<=6 and r['mae']<=4 for r in rows)
