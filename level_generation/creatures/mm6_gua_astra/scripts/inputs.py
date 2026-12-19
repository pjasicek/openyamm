"""Reference measurements. Only the approved pole is copied into work."""
import sys, json, shutil, struct
from pathlib import Path
import numpy as np
from PIL import Image

P=Path(__file__).resolve().parents[1]
root=P.parents[2]
work=P/'work'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
src=root/'assets_source/worlds/mm6/models'
pole=work/'mm6_gua_halberd.glb'
shutil.copyfile(src/pole.name,pole)
def geometry(model,pose):
    pts=[]; faces=[]; n=0
    for v,f in model.skinned_positions(pose):
        pts.extend(v)
        faces.extend(f+n)
        n+=len(v)
    return np.array(pts),np.array(faces)
old=Model(Glb(work/'before_install/mm6_gua.glb'))
standing=old.world(old.sample("Standing",0))
v,f=geometry(old,standing)
heights=[np.ptp(geometry(old,old.world(old.sample("Standing",t)))[0][:,1]) for t in old.clip_times('Standing')]
print('installed',v.min(0),v.max(0),np.ptp(v,0),min(heights),max(heights))
m=Model(Glb(pole))
x,tri=geometry(m,m.world({}))
xb=standing[next(i for i,n in enumerate(old.glb.json["nodes"]) if n.get("name")=="Xbase")]
x=x@xb[:3,:3].T+xb[:3,3]
print('pole',x.shape,x.min(0),x.max(0))
# Fit four bare octagons spanning the grip. Exclude the ferrules and butt.
shaft=np.unique(x[(x[:,1]>.40)&(x[:,1]<1.24)].round(6),axis=0)
rings=np.split(shaft[np.argsort(shaft[:,1])],4)
assert all(len(row)==8 for row in rings)
centres=np.mean(rings,axis=1)
c=centres.mean(0)
a=centres[-1]-centres[0]
a/=np.linalg.norm(a)
r=np.linalg.norm(np.cross(shaft-c,a),axis=1)
print('grip diameter mm',2000*r.min(),2000*r.max())
assert np.ptp(r)<1e-5
def blender(v):return v[:,[0,2,1]]*[1,-1,1]
np.savez(work/'reference.npz',v=blender(v),f=f,x=blender(x),tri=tri,center=blender(c[None])[0],axis=blender(a[None])[0])
table=(root/'assets_dev/worlds/mm6/_legacy/bin_tables/dsft.bin').read_bytes().lower()
pal={table[i:i+12].split(b'\0')[0].decode():struct.unpack_from('<h',table,i+50)[0]
     for i in range(8,len(table)-60,60) if table[i+12:i+20]==b'guastaa\0'}
print(pal)
assert list(pal.values())==[748,749,750]
measure={}
for master in sorted((P/'references_hd').glob('*.png')):
    im=Image.open(master)
    mask=np.array(im)[:,:,3]>127
    y,u=np.nonzero(mask)
    h=int(np.ptp(y)+1)
    measure[master.name]=h
    print(master.name,im.size,h,u.min(),u.max(),y.min(),y.max())
(work/'inputs.json').write_text(json.dumps(dict(occupied_height_px=measure,standing_m=np.ptp(v[:,1]),
    standing_range_m=[min(heights),max(heights)],palettes=pal,shaft_diameter_mm=2000*np.median(r)),indent=2))
