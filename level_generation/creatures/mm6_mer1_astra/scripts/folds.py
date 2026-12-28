"""Show what front-face culling does at the three all-key depth flags."""
from boards import *
import re
assert final
items=[]
matches=re.findall(r'depth change (\w+) (\d+) az (\d+) el (-?\d+) part (\w+) face (\d+)',(A/'visibility.txt').read_text())
for role,key,az,el,part,tri in matches:
    az,el=int(az),int(el)
    a,e=np.radians([az,el])
    d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
    w=scene(matrices(role)[int(key)])
    q=w[allfaces]
    n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    front=np.flatnonzero(n@d>0)
    opts=dict(az=az,el=el,at=q[int(tri)].mean(0)*.001,size=.396,res=528,ss=1,buffers=True)
    _,_,_,z=draw(w,**opts)
    rgb,_,_,zf=textured.render(w,allfaces[front],g,stick,selection=front,**opts)
    changed=(z<1e6)&(zf-z>.025)
    sky=changed&(zf>1e6)
    marked=rgb.copy()
    marked[changed]=[1,.12,.52]
    marked[sky]=[1,.94,.03]
    items.append((f'{role} {key}    /   {az}°   {el}°    /    {part} {tri}',pic(rgb)))
    items.append((f'{changed.sum()} depth pixels    /    {sky.sum()} sky    /    0.75 mm per pixel',pic(marked)))
assert len(items)==6
board('folds','Front faces   /   depth change over 25 mm in pink, background in yellow',items,2)
