"""Sample both sides of physical skin edges and audit membership away from mixed edge texels."""
from proof import *
from texels import sample
from scipy import ndimage as nd
from collections import defaultdict

art,ramps=embedded()
raw=maps('raw')
edges=defaultdict(list)
for i,t in enumerate(T):
    if tags[i] not in ('Face','Ear','Arm','Skin','Neck','Hair'):continue
    for j in range(3):
        k=(j+1)%3
        v0,v1=t[j],t[k]
        if v1<v0:j,k=k,j
        edges[t[j],t[k]].append((i,uv[i,[j,k]]))
samples=defaultdict(list)
for (v0,v1),sides in edges.items():
    if len(sides)!=2: continue
    (a,c),(b,d)=sides
    seam=layers[a]!=layers[b] or abs(c-d).max()>1e-6
    x,y,z=(V[v0]+V[v1])/2
    if ('Hair' in (tags[a],tags[b])):
        if tags[a]!=tags[b] or not seam:continue
        region='hair'
    elif layers[a]!=layers[b]:region='jaw_to_neck'
    elif z>1585 and z<1616 and y<-40 and 25<abs(x)<49 and not seam:region='cheek_control'
    elif 1340<z<1460 and abs(x)>135 and not seam:region='shoulder_control'
    elif not seam: continue
    elif z>=1540:region='temple_ear_jaw'
    elif z>1460 and abs(x)<75:region='neck'
    elif z>1340:region='shoulder'
    else:continue
    u=np.linspace(.15,.85,9)
    for i,coords in sides:
        st=coords[0]+u[:,None]*(coords[1]-coords[0])
        if region.endswith('_control'):
            # No chart cut through either cheek. Compare a 1 mm span centred on the shared edges.
            towards=uv[i].mean(0)-st
            st+=unit(towards)*np.minimum(.00082 if layers[i] else .00071,.66*np.linalg.norm(towards,axis=1,keepdims=True))
        samples[region].append([sample_pixels(x[layers[i]][0],st) for x in (raw,art)])
result={}
for key,values in samples.items():
    m=np.array(values).reshape(-1,2,2,9,3)
    diff=np.max(abs(m[:,0]-m[:,1]),axis=-1).transpose(1,0,2).reshape(2,-1)
    result[key]=dict(samples=diff.shape[1],raw_and_final_mean=diff.mean(1).round(2).tolist(),
                     raw_and_final_p95=np.percentile(diff,95,axis=1).round(2).tolist())
    print(key,result[key])
for i,part in enumerate(partnames):
    base,mask=art[i]
    n=len(mask)
    face,pos,inside=sample(part,n)
    tags=np.load(W/f'{part}_uv.npz')['tags']
    allowed=np.isin(tags,['Hair'] if i else ['Seam','Trousers'])[face]
    core=nd.binary_erosion(~allowed&inside,iterations=1)
    leak=(core&(mask[:,:,i]>0)).sum()
    assert mask[:,:,1-i].max()==0
    print(part,'recoloured protected centres',leak,'of',core.sum())
    result[part]=dict(interior=int(core.sum()),leak=int(leak))
    assert leak==0
    code=np.array(Image.open(tex/f'{part}_material_classes.png'))
    orm=np.array(Image.open(tex/f'{part}_orm.png'))
    assert orm[:,:,2].max()==0 and (code[inside]>0).all()
    assert np.all(mask[(code==9)&inside,i]<255)
    assert np.all(mask[(code==6)&inside,i]==0)
if '--s5' in sys.argv:
    S=P/'review/s5'
(S/'seams.json').write_text(json.dumps(result,indent=2))
