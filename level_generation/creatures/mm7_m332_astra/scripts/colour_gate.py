"""Measure graded maps on covered texels. Compare the face at matching sampling and resolution."""
from ramps import *
from texels import sample
from grade import edge
from scipy.spatial import cKDTree
border=edge('Neck','Chest').data
samples=[]
from scipy.ndimage import gaussian_filter,binary_erosion
report=dict(skin={},looks={look:{} for look in looks})
cfg=json.loads((maps/'ramps.json').read_text())
assert cfg['variants']==looks
for part,mat in zip(('head','body'),reversed(cfg['materials'])):
    def read(name):
        return np.array(Image.open(maps/f'{part}_{name}.png'))
    mask=read('mask')
    rgb=read('basecolor')
    assert not mask[:,:,2:].any() and not mask[:,:,0 if part=='head' else 1].any()
    assert not read('orm')[:,:,2].any()
    n=len(mask)
    assert n==(1024 if part=='head' else 2048)
    f,pos,valid=sample(part,n)
    x,y,z=pos.transpose(2,0,1)
    u=abs(x)
    tag=np.load(work/f'{part}_uv.npz')['tags'][f]
    skin=valid&(mask.max(2)==0)
    if part=='head':
        m=mask[:,:,1]
        assert not m[binary_erosion(valid&np.isin(tag,['Eye','Tie','Pupil','Iris','Ear','Lip','Neck']),iterations=2)].any()
        # The four patches exclude makeup, hair, eye whites and lip paint.
        face=skin&(tag=='Face')
        patches={'cheek':(u>23)&(u<49)&(z>1582)&(z<1608)&(y<-71),
                 'nose':(u<10)&(z>1591)&(z<1615)&(y<-115),
                 'temple':(u>46)&(u<59)&(z>1611)&(z<1641)&(y<-70),
                 'lower_lid':(u>16)&(u<43)&(z>1616)&(z<1624)&(y<-87)}
        raw_y=np.array(Image.fromarray(raw(part,'base_color')).resize((n,n),Image.Resampling.LANCZOS))@LUMA
        images=[raw_y,rgb@LUMA]
        report['detail']={}
        for label,patch in patches.items():
            zone=binary_erosion(patch&face,iterations=2)
            assert zone.sum()>50
            high=[float(np.std((a-gaussian_filter(a,1))[zone])) for a in images]
            report['detail'][label]=[round(v,3) for v in high+[high[1]/high[0]]]
        regions={'cheek':face&patches['cheek'],'throat':(tag=='Neck')&(y<-41)&(z<1512),
                 'ear':tag=='Ear','tip':(tag=='Ear')&(u>98)}
        dyes=dict(hair=(tag=='Hair')&(m>250)&(z>1640),tail=(tag=='Tail')&(m>250),
                  brow=(u>15)&(u<44)&(z>1636)&(z<1648)&(y<-78)&(m>192))
    else:
        regions={k:tag==k for k in ['Chest','Arm','Hand']}
        regions['fingers']=(tag=='Hand')&(z<856)
        m=mask[:,:,0]
        assert not m[binary_erosion(valid&(tag!='Trousers'),iterations=2)].any()
        assert m[binary_erosion(valid&(tag=='Trousers'),iterations=2)].min()==255
        dyes=dict(hose=(tag=='Trousers')&(m==255))
    # Compare medians of the nearest 14 skin texels on each side of the open V collar.
    k=skin&(tag==('Neck' if part=='head' else 'Chest'))
    dist,i=cKDTree(pos[k]).query(border,k=14)
    samples.append(np.median(rgb[k][i],axis=1))
    for label,zone in regions.items():
        report['skin'][label]=np.median(rgb[skin&zone],axis=0).tolist()
    for label,zone in dyes.items():
        k=zone&valid
        for key in looks:
            result=apply(rgb[k][::7]/255,mask[k][::7]/255,mat['ramps'][key])
            luma=(result@LUMA)*255
            report['looks'][key][label]=np.percentile(luma,[5,50,95]).round(1).tolist()
            if label=='hair':report['looks'][key]['clipped_pct']=round(float((luma>=254).mean()*100),3)
delta=abs(samples[1]-samples[0])@LUMA
report['collar_luma_delta_p50_p95_peak']=np.percentile(delta,[50,95,100]).round(2).tolist()
print(report['skin'],report['detail'],report['collar_luma_delta_p50_p95_peak'])
assert max(np.ptp(list(report['skin'].values()),axis=0))<=8
assert all(x[2]>.85 for x in report['detail'].values())
assert all(x['clipped_pct']==0 for x in report['looks'].values())
assert np.percentile(delta,95)<6
for k,d in report['looks'].items():print(k,d['hair'],d['brow'],d['tail'],d['hose'])
(folder/'colour.json').write_text(json.dumps(report,indent=2)+'\n')
