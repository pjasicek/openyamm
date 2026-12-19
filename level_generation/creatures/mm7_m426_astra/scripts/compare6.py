"""Full-figure checks on reopened GLBs. Fit the frame once to LOD0 including the wand."""
from sheets4 import *
from scipy import ndimage as nd

old_pair=tuple(Glb(work/'stage5'/path.name) for path in (actor,prop))
poses6=[('Standing',0),('Walking',10),('Walking',30),('Jog',8),('Attack',20),('Attack',40),
        ('Cast',48),('Hit',22),('Death',48),('Dead',0)]
angles=[0,-35,35,-80,80,180]
sizes={2:[180,120,72],3:[72,50,30]}
cache=work/'views6'
cache.mkdir(exist_ok=True)
@functools.lru_cache(maxsize=10)
def pose(k,l,old):
    return list(posed(*poses6[k],0,l,old_pair if old else (g,h)))
def frame(k,a,h):
    coords=np.concatenate([b[0] for b in pose(k,0,False)]).reshape(-1,3)@camera(a).T
    lo,hi=coords.min(0),coords.max(0)
    center=(lo+hi)*.5@camera(a)
    w,y=np.ceil((hi-lo)[:2]*h/1727).astype(int)+6
    return (w,y),center,1727*y/h
def render(k,a,h,l,old=False):
    path=cache/f'{k}_{a}_{h}_{l}.npz'
    if (l==0 or old) and path.exists():
        d=np.load(path)
        return d['rgb'],d['coverage']
    batch=pose(k,l,old)
    size,center,span=frame(k,a,h)
    s=4
    rgb,code=render3(batch,a,size,span,center,stats=True,ss=s)
    def box(x):
        return x.reshape(size[1],s,size[0],s).mean((1,3))
    rgb=np.asarray(image(np.stack([box(q) for q in rgb.transpose(2,0,1)],axis=-1)))
    coverage=box(code>=0).astype('f')
    if not l or old:np.savez(path,rgb=rgb,coverage=coverage)
    return rgb,coverage
def diff(base,test):
    pic,b=base
    rgb,t=test
    e=abs((rgb.astype(float)-pic)@LUMA)
    union=(b>=.5)|(t>=.5)
    iou=np.sum((b>=.5)&(t>=.5))/union.sum()
    hot=(e>24)&union
    components,n=nd.label(hot,np.ones((3,3)))
    worst=0
    pos=[]
    if n:
        sizes=np.bincount(components.ravel())[1:]
        worst=int(sizes.max())
        pos=np.argwhere(components==sizes.argmax()+1).mean(0)[::-1].round(1).tolist()
    return dict(mae=round(float(e[union].mean()),4),iou=round(float(iou),6),
                area=worst,xy=pos)
def run(old,full,levels):
    report=[]
    for k,(name,j) in enumerate(poses6):
        for a in angles:
            for l in levels:
                for h in (sizes[l] if full else sizes[l][:1]):
                    d=diff(render(k,a,h,0),render(k,a,h,l,old))
                    ok=d['area']<=6 and d['mae']<=2*l
                    if h==sizes[l][0]:ok=ok and d['iou']>=[.97,.95][l-2]
                    report.append(dict(k=k,clip=name,frame=j,yaw=a,level=l,height=h,passed=ok,**d))
        print(k,name,[(l,round(min(q['iou'] for q in report if q['k']==k and q['level']==l and q['height']==sizes[l][0]),4),
                       max(q['area'] for q in report if q['k']==k and q['level']==l)) for l in levels],flush=True)
    label='before' if old else 'figure'
    (r4/f'{label}.json').write_text(json.dumps(report,indent=2))
    for l in levels:
        rows=[q for q in report if q['level']==l]
        print(l,'worst',max(q['mae'] for q in rows),max(q['area'] for q in rows),'failed',sum(not q['passed'] for q in rows))
    if not old and full:assert all(q['passed'] for q in report)
if __name__=='__main__':
    run('old' in sys.argv,'full' in sys.argv,[int(q) for q in sys.argv if q.isdigit()] or [2,3])
