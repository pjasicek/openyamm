"""Sample the 50 percent dye crossing on the straight portions of each raised trim edge."""
from sheets4 import *
from collections import defaultdict
from scipy.ndimage import map_coordinates
a=np.load(work/'body_uv.npz')
uv=a['uv']*[2048,-2048]+[0,2048]
m=np.array(Image.open(tex/'m426_region_mask.png'),'f')[:,:,:2].sum(-1)/255
d=defaultdict(list)
for face,verts in enumerate(T[a['which']]):
    for k,j in [(0,1),(1,2),(2,0)]:
        d[tuple(sorted([verts[k],verts[j]]))].append((face,k,j))
samples=defaultdict(list)
for edge,pair in d.items():
    if len(pair)!=2:continue
    for first,second in [pair,pair[::-1]]:
        i,k,j=first
        if a['tags'][i] not in ('Skirt','Bodice') or a['tags'][second[0]] not in ('Gold','Belt'):continue
        start,end=uv[i,[k,j]]
        if np.max(abs(uv[second[0],[second[2],second[1]]]-[start,end]))>.001:continue
        length=norm(end-start)
        if length<5:continue
        along=np.linspace(2,length-2,int((length-4)*2)+1)
        tangent=(end-start)/length
        perpendicular=tangent[::-1]*[-1,1]
        height=bind[list(edge),2].mean()
        group='hem' if height<260 else 'belt' if height<1080 else 'cord' if height<1210 else 'neckline'
        dist=np.linspace(-2,2,81)
        xy=start+along[:,None,None]*tangent+dist[None,:,None]*perpendicular
        w=map_coordinates(m,(xy-.5).transpose(2,0,1)[::-1]/2-.25,order=1)
        cross=np.where((w[:,1:]-.5)*(w[:,:-1]-.5)<=0,abs(dist[:-1]+.025),np.inf)
        samples[group].extend(cross.min(1))
result={}
for key,vals in samples.items():
    vals=np.array(vals)
    result[key]=[len(vals),int(np.isinf(vals).sum()),*np.percentile(vals[np.isfinite(vals)],[50,99,100]).round(3).tolist()]
print(result,flush=True)
(r4/'edge.json').write_text(json.dumps(result,indent=2))
panel('trim_2m',[(render3(posed(),a,(465,463),790,[0,0,z],distance=2000,ss=2),f'2 m    {a}°')
                   for z in [1194,335] for a in [0,-35,35]],3)
