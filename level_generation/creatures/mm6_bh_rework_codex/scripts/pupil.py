"""Find the centre of the painted pupil on the visible surface of the accepted ocular component."""
from pathlib import Path
import numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw
from glb import Glb
from texlib import raster,corresponding_uv,bilinear
P=Path(__file__).resolve().parents[1]
g=Glb(P/'work/before_rework/mm6_bh.glb')
pr=g.doc['meshes'][0]['primitives'][0]; a=pr['attributes']
xyz=g.accessor(a['POSITION']); uv=g.accessor(a['TEXCOORD_0'])
t=g.accessor(pr['indices']).reshape(-1,3)
t=t[(g.accessor(a['JOINTS_0'])[t[:,0],0]==2)]
v=xyz[t]; n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
t=t[n[:,2]>0]; v=xyz[t]
screen=v[:,:,[0,1]].copy()
screen[:,:,0]=(screen[:,:,0]+.16)/.32
screen[:,:,1]=(.72-screen[:,:,1])/.32
ids,bary=raster(screen,400); cov,coords=corresponding_uv(ids,bary,uv[t])
pic=np.zeros((400,400,3),np.uint8)
pic[cov]=bilinear(np.asarray(g.image(1).convert('RGB')).astype(float),coords)
surface=np.zeros_like(pic,dtype=float); surface[cov]=(bary[cov,:,None]*v[ids[cov]]).sum(1)
# Select the central dark connected component, enclosed by the iris annulus.
yy,xx=np.indices(cov.shape)
l,num=ndimage.label(cov & (pic.max(2)<62) & (((xx-200)/99)**2+((yy-200)/110)**2<1))
k=max(range(1,num+1),key=lambda lab:(l==lab).sum()); cy,cx=np.mean(np.where(l==k),axis=1).round().astype(int)
point=surface[cy,cx]
im=Image.fromarray(pic); d=ImageDraw.Draw(im); d.ellipse((cx-6,cy-6,cx+6,cy+6),outline='magenta',width=2)
im.save(P/'review/pupil_landmark.png'); np.save(P/'work/pupil.npy',point)
print(point, 'pixels', (l==k).sum())

# Compare the front of the approved iris, including a narrow band across the pupil boundary.
if __name__ == '__main__' and (P/'export/mm6_bh.glb').is_file():
    import json
    after=Glb(P/'export/mm6_bh.glb')
    attr=after.doc['meshes'][0]['primitives'][0]['attributes']
    cand_uv=after.accessor(attr['TEXCOORD_0'])
    _,new_coords=corresponding_uv(ids,bary,cand_uv[t])
    old=bilinear(np.asarray(g.image(1).convert('RGB')).astype(float),coords)
    new=bilinear(np.asarray(after.image(1).convert('RGB')).astype(float),new_coords)
    diff=np.zeros(cov.shape);diff[cov]=abs(old-new).max(1)
    pupil=l==k
    masks={'pupil':pupil,'pupil_edge_4px_band':ndimage.binary_dilation(pupil,iterations=2)^ndimage.binary_erosion(pupil,iterations=2),
           'front_iris_and_sclera':cov}
    record={}
    for name,region in masks.items():
        d=diff[region & cov]
        record[name]=dict(pixels=int(len(d)),mean=float(d.mean()),p99=float(np.quantile(d,.99)),max=float(d.max()))
    assert record['pupil_edge_4px_band']['p99']<.1
    (P/'review/after/pupil_edge.json').write_text(json.dumps(record,indent=2)+'\n')
