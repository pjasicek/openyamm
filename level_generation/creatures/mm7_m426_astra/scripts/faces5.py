"""Compare six directions on the same LOD0 face mask at the actual switch sizes."""
from sheets4 import *
from scipy import ndimage as nd
labels=np.load(work/'head_uv.npz')['tags']
face=np.isin(labels,['Face','Brow','Eye','Lash','Iris','Pupil','Lip'])
angles=[0,-35,35,-80,80,180]
sizes={2:[180,120]}
batches=[list(posed(level=l)) for l in range(4)]
batches[0][1][3][:]=face
batches[0][0][3][:]=0
batches[0][2][3][:]=0
@functools.lru_cache(None)
def shot5(l,a,h):
    w,y=round(h*.39),round(h*.296)
    s=4
    rgb,code=render3(batches[l],a,(w,y),1727*y/h,[0,0,1488],stats=True,ss=s)
    def box(x):
        return x.reshape(y,s,w,s).mean((1,3))
    mask=box(code==1)>=.5
    pic=image(np.stack([box(q) for q in rgb.transpose(2,0,1)],axis=-1))
    return pic,mask
def compare():
    report=[]
    for l,heights in sizes.items():
        for h in heights:
            for a in angles:
                base,m=shot5(0,a,h)
                pic,_=shot5(l,a,h)
                error=abs((np.asarray(base,dtype=float)-np.asarray(pic))@LUMA)
                areas,n=nd.label(m&(error>20),np.ones((3,3)))
                worst=int(np.bincount(areas.ravel())[1:].max()) if n else 0
                mean=float(error[m].mean()) if m.any() else 0
                ok=mean<=(7 if h==300 else 4) and worst<=(25 if h==300 else 6)
                report.append(dict(level=l,height=h,angle=a,pixels=int(m.sum()),mae=round(mean,3),area=worst,passed=ok))
                if not ok:print(report[-1])
            print(l,h,max(r['mae'] for r in report[-6:]),max(r['area'] for r in report[-6:]),flush=True)
    (r4/'faces.json').write_text(json.dumps(report,indent=2))
    assert all(r['passed'] for r in report)
if __name__=='__main__':compare()
