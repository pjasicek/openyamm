"""Comb six locks each way from the part. Keep the S2b hair perimeter, index set and binding."""
from pathlib import Path
import numpy as np
import subprocess,sys,json
from fairing import angles,pairs,normals
w=Path(__file__).resolve().parents[1]/'work'
d=dict(np.load(w/'s2b/work/surface.npz'))
v=d['v'].astype(float)
t,n,tags=d['tri'],d['normals'],d['tags']
top=np.r_[753:830,1814:1877,2117:2122]
cap=np.isin(t,top).any(1)
assert (tags[cap]=='Hair').all()
def unit(p):
    return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),1e-8)
origin=[0,0,1625.]
axes=[92.,111.5,78.2]
def direction(p):
    return unit((p-origin)/axes)
def surface(r):
    return origin+r*np.array([92.,111.5+5*r[1],78.2])
def radial(r):
    return unit(r/axes)
def arc(a,b,u):
    theta=np.arccos(np.clip(a@b,-1,1))
    return unit(np.sin((1-u)*theta)*a+np.sin(u*theta)*b)
patch=[]
def connect(row,line,side):
    i=j=0
    while i<len(row)-1 or j<len(line)-1:
        # The last forehead triangle must run into the roll, or it doubles back across the temple.
        corner=row[0]==731 and j==len(line)-2
        if j==len(line)-1 or (i<len(row)-1 and (corner or (i+.5)*(len(line)-1)<(j+.5)*(len(row)-1))):
            f=(row[i],row[i+1],line[j])
            i+=1
        else:
            f=(row[i],line[j+1],line[j])
            j+=1
        patch.append(f if side==1 else f[::-1])

rest=iter(top[11:])
rims=[np.arange(731,753),np.r_[731,1794:1814,752]]
fronts=[]
flows=[]
for side,rim,edge in zip((1,-1),rims,([10,25,41,50,59,68],[1111,1125,1140,1148,1156,1164])):
    x=np.array([0,4,8,12,16,21,26,32,38,42.8,46.2])
    v[rim[:11]]=np.array([side*x,-107+.0057*x*x+1.6*np.exp(-(x/9)**2),
                           [1628.7,1630.5,1631.6,1632.3,1632.8,1633,1632.8,1632.1,1630.7,1628.1,1624.0]]).T
    v[edge[:3],0]=side*np.array([50.8,55.4,60.5])
    v[edge[:3],1]=[-92.4,-79,-59.5]
    v[edge[3:5],0]=side*np.array([64.1,66.1])
    fronts.append(np.r_[rim[:11],edge])
    v[rim[11:15]]=[[side*73,-70,1628],[side*83,-47,1627],[side*90,-21,1627],[side*91,3,1627]]
    row=rim[:10]
    for j,count in enumerate([6,7,8,8,8,7,7,6,5,3,2],1):
        angle=np.pi*j/12
        start=np.array([0,-np.cos(angle),np.sin(angle)])
        end=direction(v[rim[9+j]])
        line=[top[j-1]]+[next(rest) for k in range(count)]+[rim[9+j]]
        for k,idx in enumerate(line[:-1]):
            u=k/(count+1)
            if k==1:u*=.88
            if j==1:u*=.91
            r=arc(start,end,u)
            # Bow the locks away from the face before they descend past the temples.
            tangent=unit(np.cross(start,end))*side
            r=unit(r+tangent*(.14+.028*np.cos(angle*3))*min(1,(12-j)/5)*np.sin(np.pi*u))
            relief=(1 if j%2 else -1)*2.35*min(1,(1-u)*3)
            if j>=9:relief*=1.22
            if k==0:relief=-3.5
            v[idx]=surface(r)+radial(r)*relief
            flows.append((idx,j,k,u,r,tangent,side))
        connect(row,line,side)
        row=line
    connect(row,[752],side)
assert next(rest,None) is None
rim_normals=np.zeros_like(v)
rim_normals[t[cap]]=n[cap]
t[cap]=patch
n[cap]=rim_normals[t[cap]]
# Every directed edge has exactly one reverse, including the shared part and hairline.
edges=np.vstack([t[:,[a,b]] for a,b in [(0,1),(1,2),(2,0)]])
edge=set(map(tuple,edges))
assert len(edge)==len(edges) and all((b,a) in edge for a,b in edge)
keep=np.isin(tags,['Hair','Face'])
groups=pairs(v,t[keep],tags[keep],set(map(tuple,d['sharp'])))
free=np.unique(np.r_[top,*rims,*fronts])
np.savez(w/'crown_fit.npz',v=v,tri=t[keep],tags=tags[keep],free=free,sharp=d['sharp'])
subprocess.run([sys.executable,'-B',Path(__file__).with_name('fairing.py'),w/'crown_fit.npz',w/'crown_fit.npy'],check=True)
v=np.load(w/'crown_fit.npy')
# Use the same triangle-centre mask for the temples as in the original shape checks.
hair=np.array(groups['Hair'])
x,y,z=v[t[keep]].mean(1).T
temple=(abs(x)>60)&(y<55)&(z>1535)&(z<1610)
groups['Temples']=hair[temple[hair].any(1)]
groups['Crown']=hair[cap[keep][hair].any(1)]
report=angles(v,t[keep],groups)
assert report['Hair']['maximum_deg']<=35 and report['Temples']['maximum_deg']<=25
# Use the tangent across each lock to round its shoulder in the split normals.
patch_n=np.zeros_like(v)
depths={}
for i,j,k,u,r,tangent,side in flows:
    wave=(1 if j%2 else -1)*.49*min(1,(1-u)*3)
    bank=unit(np.cross(tangent,r))*side
    patch_n[i]=unit(radial(r)+wave*(tangent+.32*bank)-[side*(.45*(k==1)),0,0]) if k else radial(r)
    depths.setdefault((side,j),[]).append((v[i]-surface(r))@radial(r))
# Measure the offset from the same curved scalp at the middle station of each lock.
report['grooves_mm']={}
for side in [1,-1]:
    def level(j):
        a=depths[side,j]
        return np.interp(.5,np.arange(len(a))/len(a),a)
    report['grooves_mm'][side]=[round((level(j-1)+level(j+1))/2-level(j),3) for j in range(2,11,2)]
assert all(3<=val<=6 for values in report['grooves_mm'].values() for val in values)
at=np.isin(t,top)
n[at]=patch_n[t[at]]
sagittal=np.isin(t,top[:11])
side=np.sign(v[t,0].mean(1))
n[sagittal]=unit(n[sagittal]-side[np.where(sagittal)[0],None]*[.085,0,0])
report['top_mm']=float(v[:,2].max())
report['front_range_mm']=float(np.ptp([r for (s,j),row in depths.items() if j<=3 for r in row]))
report['hairline_mm']=[]
for line in fronts:
    p=v[line][:,[0,2]]
    a,b=p[1:-1]-p[:-2],p[2:]-p[:-2]
    off=np.linalg.norm(a-b*((a*b).sum(1)/(b*b).sum(1))[:,None],axis=1)
    report['hairline_mm'].append(float(off.max()))
    assert np.all(np.diff(abs(p[:,0]))>0)
assert np.min((normals(v,t[cap])[:,None]*n[cap]).sum(-1))>.35
assert report['front_range_mm']<=6 and max(report['hairline_mm'])<=3
(w.parent/'review/s2c/crown.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
d['v']=v.astype('f')
if (w/'uv.blend').exists():
    saved=np.load(w/'surface.npz')
    assert all(np.array_equal(val,saved[key]) for key,val in d.items())
    sys.exit(0)
np.savez(w/'surface.npz',**d)
