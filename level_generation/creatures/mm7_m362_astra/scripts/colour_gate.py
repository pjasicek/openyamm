"""Measure the shared maps and the nine offline renders. Game light is a separate check."""
from plates import *
from texels import sample
from scipy.ndimage import binary_erosion,gaussian_filter,laplace
from hashlib import sha256
sources=json.loads((folder/'freeze.json').read_text())
jobs=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']
assert len(jobs)==2 and sum(job['consumed_credits'] for job in jobs.values())<=60
for job in jobs.values():
    assert job['status']=='SUCCEEDED' and len(job['downloads'])==6
    for item in job['downloads'].values():
        sources[item['path']]=item['sha256']
for file,digest in sources.items():
    assert sha256((P/file).read_bytes()).hexdigest()==digest,file

images=layers()
report=dict(checked_hashes=len(sources),skin={})
for j,part in enumerate(('body','head')):
    rgb,mask,ramps=images[j]
    n=len(rgb)
    assert n==(1024 if j else 2048) and not mask[:,:,3].any()
    assert not np.array(Image.open(maps/f'{part}_orm.png'))[:,:,2].any()
    f,pos,valid=sample(part,n)
    which=np.load(work/f'{part}_uv.npz')['which'][f]
    kind=tags[which]
    x,y,z=pos.transpose(2,0,1)
    u=abs(x)
    for name in (['Hand','Chest'] if j==0 else ['Face','Ear','Neck','Forehead','Chin']):
        if name=='Chest':k=(kind=='Shirt')&(u<3)&(z>1325)&(z<1350)
        elif name=='Forehead':k=(kind=='Face')&(u<31)&(z>1608)&(z<1627)
        elif name=='Chin':k=(kind=='Face')&(u<27)&(z>1493)&(z<1517)
        else:k=kind==name
        k&=valid&(mask.max(2)<16)
        assert k.sum()>100
        report['skin'][name]=np.median(rgb[k],0).tolist()
    if not j:
        assert not mask[:,:,1:].any()
        fixed=valid&~np.isin(kind,['Roll','Stripe'])
        core=binary_erosion(fixed&(ids[which]==1),iterations=2)
        assert mask[:,:,0][core].min()==255
        neutral=binary_erosion(fixed&(ids[which]==0),iterations=2)
        assert mask[:,:,0][neutral].max()==0
        bands={'vest':valid&(kind=='Tunic')&(u<140)&(y<-66)&(z>1154)&(z<1290)}
        k=valid&np.isin(kind,['Skirt','Tunic'])&(mask[:,:,0]==255)
        avg=gaussian_filter((rgb@LUMA)*k,5)/gaussian_filter(k.astype(float),5).clip(.01)
        report['folds']=(np.percentile(avg[binary_erosion(k,iterations=10)],[0,100])/np.median(avg[k])).round(4).tolist()
    else:
        assert not mask[:,:,0].any()
        bands={'hair':valid&(kind=='Hair')&(u<47)&(y<-67)&(z>1648)&(z<1683),
               'brow':valid&(kind=='Brow')&(mask[:,:,2]>245)}
    for name,k in bands.items():
        report[name]=[round(float(np.median(apply(rgb[k]/255,mask[k]/255,ramps[look])@LUMA)*255),2) for look in looks]
def grain(image):
    y=np.asarray(image)@LUMA
    return round(float(abs(laplace(y)[1:-1,1:-1]/4).mean()/y.mean()*100),2)
report['grain']=[]
for look in looks:
    crops=[render(model(),images,0,[x,-120,z],64,28,40,look) for x,z in [(111,1195),(-110,1195),(91,945)]]
    report['grain'].append([grain(crop) for crop in crops])
print(report)
(folder/'colour.json').write_text(json.dumps(report,indent=2))
assert np.min(report['grain'])>=4 and np.max(report['grain'])<=6
assert np.ptp(np.array(list(report['skin'].values())),axis=0).max()<=10
assert report['folds'][0]>=.70 and report['folds'][1]<=1.20
assert np.all(np.array(report['brow'])<np.array(report['hair']))
