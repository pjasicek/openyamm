"""Sample the shared arm rings through each map's own UVs and the bilinear filter."""
from texels import *
import json
from PIL import Image
w=P/'work'
d=np.load(w/'bound.npz')
T,tags=d['tri'],d['tag']
loops={}
log={}
for key,section,size in [('head','Skin',1024),('body','Arm',2048)]:
    data=np.load(w/f'{key}_uv.npz')
    uv=data['uv']*[1,-1]+[0,1]
    prefix='m426_head' if key=='head' else 'm426'
    rgb=np.array(Image.open(P/f'textures/{prefix}_basecolor.png'),'f')
    orm=np.array(Image.open(P/f'textures/{prefix}_orm.png'))
    assert orm[:,:,2].max()==0
    face,xyz,inside=sample(key,size)
    for name in ('Face','Ear','Skin','Neck','Arm','Hand','Foot'):
        use=(data['tags']==name)[face]&inside
        if use.any():log[name]=np.mean(rgb[use].astype(float),0).round(2).tolist()
    edges={}
    use=data['tags']==section
    for t,b in zip(T[data['which'][use]],uv[use]):
        for i,j in ((0,1),(1,2),(2,0)):
            if t[i]>t[j]:i,j=j,i
            edges[(int(t[i]),int(t[j]))]=b[[i,j]]
    loops[key]=edges,rgb
a,b=loops.values()
shared=sorted(set(a[0])&set(b[0]))
assert len(shared)==32
def trace(item):
    edges,rgb=item
    xy=np.concatenate([np.linspace(*edges[k],31) for k in shared])*len(rgb)-.5
    return np.stack([nd.map_coordinates(ch,xy.T[::-1],order=1) for ch in rgb.transpose(2,0,1)],1)
log['max_seam']=np.max(abs(trace(a)-trace(b)),axis=0).tolist()
log['samples']=len(trace(a))
print(log)
(P/'review/s5/skin.json').write_text(json.dumps(log,indent=2))
assert max(log['max_seam'])<=3
assert np.max(np.abs(np.array([log[k] for k in ['Hand','Foot']])-log['Face']))<=8
