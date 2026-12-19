"""Front albedo, candidate v1 daylight transfer and 600 px crop estimates. No runtime measurements."""
from plates import *
from texels import sample
from scipy.ndimage import binary_erosion,laplace,gaussian_filter1d
import colorsys,re
from tier_textures import linear_to_srgb
images=layers()
reference=work/'s4b'
measurements=(folder/'inputs/luma_candidate.txt').read_text()
rows={r[0]:[int(v) for v in re.findall(r'(\d+) /',line)] for line in measurements.splitlines()
      if (r:=line.split()) and len(r)==9 and r[0] in [look[-2:] for look in looks]}
measured=np.array([rows[look[-2:]] for look in looks])
assert measured.shape==(9,4)
prior=json.loads((reference/'colour.json').read_text())
def change(part,area):
    previous=np.array(Image.open(reference/f'graded/{part}_basecolor.png'))
    return float(np.median(rgb[area]@LUMA)/np.median(previous[area]@LUMA))
report={}
medians={}
def crop_stats(img,box):
    f=np.array(img.crop(box))@LUMA
    return (abs(laplace(f)[1:-1,1:-1])/4).mean()/f.mean()*100
for i,part in enumerate(('body','head')):
    rgb,mask,ramps=images[i]
    n=len(rgb)
    f,pos,valid=sample(part,n)
    which=np.load(work/f'{part}_uv.npz')['which'][f]
    kind=tags[which]
    x,y,z=pos.transpose(2,0,1)
    for name in (['Arm','Hand'] if i==0 else ['Face','Ear','Neck']):
        ok=valid&(kind==name)&(mask.max(2)<16)
        if name=='Arm':ok&=z<994
        if name=='Neck':ok&=y<0
        medians[name]=np.median(rgb[ok],axis=0).tolist()
    if i:
        cheek=valid&(abs(x)>21)&(abs(x)<45)&(z>1505)&(z<1524)&(y<-54)&(mask.max(2)<16)
        report['cheek_estimate']=(change(part,cheek)*measured[:,1]).round(2).tolist()
        # Half-mm rows through the cheek and the bare patches below the lower lip.
        for name,centres,stop in [('cheek',range(39,55,3),1510),('lip',range(14,23,2),1468)]:
            widths=[]
            for u in centres:
                k=valid&(abs(abs(x)-u)<1.25)&(y<-32)&(z>1435)&(z<stop)
                rows=((z[k]-1435)*2).astype(int)
                m=gaussian_filter1d(np.bincount(rows,weights=mask[k,2]/255)/np.maximum(1,np.bincount(rows)),2)
                widths.append(float((np.where(m>.2)[0].max()-np.where(m>.8)[0].max())*.5))
            report[name+'_20_80_mm']=widths
            assert min(widths)>=4 and max(widths)<=8, widths
    if not i:
        fore=valid&(abs(x)>291)&(z>945)&(z<991)&(mask[:,:,0]<16)&(y<-15)
        report['forearm_estimate']=(change(part,fore)*measured[:,2]).round(2).tolist()
        assert not mask[:,:,1:].any()
        core=binary_erosion(valid&(ids[which]==1),iterations=2)
        assert mask[:,:,0][core].min()==255
        neutral=binary_erosion(valid&(ids[which]==0),iterations=2)
        assert mask[:,:,0][neutral].max()==0
        bands={'tunic':valid&(kind=='Tunic')&(abs(x)<99)&(y<-75)&(z>1098)&(z<1290)}
    else:
        assert not mask[:,:,0].any()
        ear=binary_erosion(valid&(kind=='Ear'),iterations=2)
        assert mask[ear].max()==0
        bands={'hair':valid&(kind=='Hair')&(abs(x)<47)&(y<-25)&(z>1606)&(z<1645),
               'brow':valid&(kind=='Brow')&(mask[:,:,2]>245),
               'beard':valid&(kind=='Beard')&(mask[:,:,2]>235)}
    for name,k in bands.items():
        report[name]=[round(float(np.median(apply(rgb[k]/255,mask[k]/255,ramps[look])@LUMA)*255),2) for look in looks]
    if not i:
        # Folds excluding the hem and thread, 10 mm diameter.
        from scipy.ndimage import gaussian_filter
        k=valid&np.isin(kind,['Skirt','Tunic','Sleeve'])&(mask[:,:,0]==255)
        avg=gaussian_filter((rgb@LUMA)*k,5)/gaussian_filter(k.astype(float),5).clip(.01)
        report['folds']=(np.percentile(avg[binary_erosion(k,iterations=10)],[0,100])/np.median(avg[k])).round(4).tolist()
report['skin']=medians
m=np.array(list(medians.values()))
report['spread_percent']=np.round((m.max(0)/m.min(0)-1)*100,3).tolist()
report['brow_ratios']=[round(report['brow'][j]/report['hair'][j],3) for j in (4,8)]
report['grain']=[]
for look in looks:
    img=render(model(),images,0,[0,-120,1070],634,175,385,look)
    report['grain'].append([round(float(crop_stats(img,b)),2) for b in [(44,72,131,136),(32,283,136,349)]])
for name,col in [('tunic',3),('hair',0)]:
    change_ratio=np.array(report[name])/np.array(prior[name])
    report[name+'_estimate']=(change_ratio*measured[:,col]).round().astype(int).tolist()
report['hue']={}
for look in looks:
    report['hue'][look]=[]
    for dye in ramps[look][1:]:
        steps=linear_to_srgb(np.array(dye['colors']))
        hues=[round(colorsys.rgb_to_hsv(*row)[0]*360,2) for row in steps]
        assert all(5<h<280 for h in hues)
        report['hue'][look].append([min(hues),max(hues)])
print(report)
(folder/'colour.json').write_text(json.dumps(report,indent=2))
assert max(report['spread_percent'])<=4 and max(report['brow_ratios'])<=.6
assert report['folds'][0]>=.70 and report['folds'][1]<=1.2
assert all(4<=v<=6 for pair in report['grain'] for v in pair)

for name,low,high in [('tunic',[95,85,50,95,42,55,180,120,85],[110,100,65,112,55,68,200,138,100]),
                      ('hair',[24,24,75,85,165,135,60,70,190],[36,36,92,100,190,160,76,86,215])]:
    assert all(lo<=n<=hi for lo,n,hi in zip(low,report[name+'_estimate'],high,strict=True))
assert all(120<=v<=140 for v in report['cheek_estimate'])
assert all(120<=v<=142 for v in report['forearm_estimate'])
