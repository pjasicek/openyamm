"""Dry run of the runtime ramp lookup and brightness estimates."""
from tiers import *
from surface_paint import regions,cloth,tags,sample
face,xyz,inside=sample('body',2048)
src=np.asarray(Image.open(tex/'dru1_basecolor.png').convert('RGB'))
small,_,covered=sample('body',1024)
rv.write_mask([cloth[small].astype(float)],tex/'dru1_region_mask.png',size=1024)
mask=np.asarray(Image.open(tex/'dru1_region_mask.png').convert('RGB').resize(src.shape[:2],Image.Resampling.NEAREST))
assert np.array_equal(mask[inside,0]>0,cloth[face[inside]])
config=json.loads((tex/'dru1_ramps.json').read_text())
ramps=config['materials'][0]['ramps']
results={}
for tier,name in zip('ABC',names):
    pic=np.rint(ramp(src,mask,ramps[name])).astype(np.uint8)
    fabric=mask[:,:,0]>0
    assert np.array_equal(pic[~fabric],src[~fabric])
    if tier!='A':assert not np.any(np.argmax(pic[fabric],axis=1)==1)
    Image.fromarray(pic).save(w/f'{name}.png')
    def mean(label,indices,ratio=1.):
        pixels=pic[indices[face]&inside]
        rgb=pixels.mean(0)
        y=float(rgb@rv.LUMA)
        sat=float(1-rgb.min()/rgb.max())
        spread=np.percentile(pixels@rv.LUMA,[0,50,100])
        results[label]=dict(rgb=rgb.round(2).tolist(),Y=round(y,3),sat=round(sat,4),factor=round(ratio,4),
                            prediction=round(y*ratio,2),range=(spread/spread[1]).round(3).tolist())
        print(label,rgb.round(),round(y,2),round(sat,3),round(ratio,3),'->',round(y*ratio,2),(spread/spread[1]).round(2))
        return y
    if tier=='A':
        for label,indices in [('thigh',tags=='Leg'),('scales',regions=='scales'),('boot',tags=='Boot'),('gold',regions=='gold')]:
            mean(label,indices,before[label]['factor'])
        mean('skin',regions=='skin',before['thigh']['factor'])
        results['skin']['game_sat']=round(results['skin']['sat']*.40/(1-min(before['thigh']['mean'])/max(before['thigh']['mean'])),3)
        mean('belt',tags=='Belt',before['boot']['factor'])
        assert results['boot']['Y']/results['belt']['Y']<1.15
    a=mean('hood'+tier,regions=='hood',factor)
    b=mean('cloak'+tier,regions=='cloak outside',factor)
    c=mean('lining'+tier,regions=='cloak lining',factor)
    assert abs(a/b-1)<=.03 and .65<=c/b<=.75
    for part in ('cloak','hood','lining'):
        lo,_,hi=results[part+tier]['range']
        assert lo>=.70 and hi<=1.2
    for part in ('hood','cloak'):
        lo,hi={'A':(70,80),'B':(56,66),'C':(44,52)}[tier]
        assert lo<=results[part+tier]['prediction']<=hi
for part,(lo,hi) in dict(thigh=(150,160),scales=(40,46),boot=(44,52),gold=(85,110)).items():
    assert lo<=results[part]['prediction']<=hi
assert .36<=results['skin']['game_sat']<=.42
(folder/'prediction.json').write_text(json.dumps(results,indent=2))
assert not np.asarray(Image.open(tex/'dru1_orm.png'))[:,:,2].any()
for path in tex.glob('dru1_*'):
    if path.suffix in ('.png','.json'):(folder/path.name).write_bytes(path.read_bytes())
