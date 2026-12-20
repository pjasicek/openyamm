from clay import *
from cameras import *
import json
stats=json.loads((work/'mesh.json').read_text())
v=surface['v'].astype(float)
tags=surface['tags']
land=stats['landmarks_mm']
# yaw, elevation, roll, pixels/mm, horizontal axis, projected crown origin.
heads={6:(-2,-.55,.26,2.607,641.7,104.3),7:(-38.14,-5.1,.92,2.662,703.2,102.6),
       8:(85,-.43,2,2.5264,594.85,81.89),9:(180,0,0,1.87,627,40)}
a,p,r,s,x,y=heads[8]
heads[10]=(-a,p,-r,s,1253-x,y)
body=[(-34.6,-2.73,-.14,524),(3.48,-1.92,-.069,514),(187.2,3.7,.18,519),
      (98,-5.59,-.36,511),(-97.65,-3.74,-.896,536)]

def view(i):
    master=Image.open(next((P/'references_hd').glob('%02d_*'%i))).convert('RGBA')
    mask=np.array(master.getchannel('A'))>127
    w,h=master.size
    if i<5:
        a,p,r,cx=body[i]
        xy=v@axes(a,p,r)
        yy=np.where(mask)[0]
        s=(np.ptp(yy)+1)/np.ptp(xy[:,1])
        cy=yy.min()-s*xy[:,1].min()
        base=np.zeros(3)
    else:
        a,p,r,s,cx,cy=heads[i]
        base=np.array([0,0,1702.316])
    uv=axes(a,p,r)
    center=base+uv@np.array([w/2-cx,h/2-cy])/s
    def project(q):
        return (np.asarray(q)-base)@uv*s+[cx,cy]
    stop=[0,0,0,0,0,0,925,905,866,800,866][i] or h
    return master,mask,project,(a,w,h,center,h/s,p),r,stop

def numbers(i,alpha,mask,stop,project):
    def iou(end):
        return round(float((mask&alpha)[:end].sum()/(mask|alpha)[:end].sum()),6)
    score=dict(iou=iou(stop),full=iou(len(mask)),cut=stop)
    if i in points:
        checks={}
        for name,pt in sample(i,land).items():
            px=project(land[name])
            checks[name]=dict(reference=pt,projection=px.round(2).tolist(),error_pct=round(float(np.linalg.norm(px-pt)*100/height[i]),4))
        score.update(worst_pct=max(p['error_pct'] for p in checks.values()),landmarks=len(checks))
        stats.setdefault('picks',{})[i]=checks
    stats.setdefault('views',{})[i]=score
    print(i,score)

def cuts():
    skin=v[tri[np.isin(tags,['Face','Lip'])]]
    rows={}
    for dz in [0,20,30,40,45,50,55,60]:
        z=land['nose'][2]-dz
        match=skin[(skin[:,:,2].min(1)<=z)&(skin[:,:,2].max(1)>z)]
        pts=[]
        for a,b in zip(match.transpose(1,0,2),np.roll(match,1,1).transpose(1,0,2)):
            m=(a[:,2]<=z)!=(b[:,2]<=z)
            pts.extend(zip(np.where(m)[0],a[m]+(b[m]-a[m])*((z-a[m,2])/(b[m,2]-a[m,2]))[:,None]))
        lines=np.array([pt for k,pt in sorted(pts,key=lambda pair:pair[0])]).reshape(-1,2,3)
        start=lines[:,:,1].min()
        values=[]
        for d in (40,55,70):
            y=start+d
            a,b=lines.transpose(1,0,2)
            m=(a[:,1]<=y)!=(b[:,1]<=y)
            x=a[m,0]+(b[m,0]-a[m,0])*(y-a[m,1])/(b[m,1]-a[m,1])
            values.append(round(float(np.max(abs(x))),2) if len(x) else None)
        rows[dz]=values
    return rows
