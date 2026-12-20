"""Compare texture distributions on fixed patches of the approved surface, before lighting."""
import sys
from PIL import ImageFilter
from complexion5 import opening
from grade import np,Image,json,work,sample,tags,apply,edge,cKDTree
from pack5 import P,bitmap,out,export,digest

report={}
# Only the centre of the V crosses directly from exposed skin to skin.
seam=edge('Neck','Binding').data
seam=seam[(seam[:,1]<-80)&(abs(seam[:,0])<13)]
join={}
cfg=json.loads((P/'textures/graded/ramps.json').read_text())
luma=np.array([.299,.587,.114])
for j,part in enumerate(('body','head')):
    result=report[part]={}
    def fields(n):
        face,xyz,valid=sample(part,n)
        labels=tags[np.load(work/f'{part}_uv.npz')['which'][face[valid]]]
        x,y,z=xyz[valid].T
        u=abs(x)
        if j:
            m=np.asarray(Image.open(bitmap(0,j,'mask')))[valid]
            skin=np.isin(labels,['Face','Ear','Neck'])&(m.max(1)<16)
            patches=dict(skin=skin,cheek=skin&(u>23)&(u<49)&(z>1552)&(z<1574)&(y<-75),
                    forehead=skin&(u<32)&(z>1609)&(z<1624)&(y<-75),
                    throat=skin&(labels=='Neck')&(y<-47),ear=skin&(labels=='Ear'),
                    lip=labels=='Lip',eye=np.isin(labels,['Eye','Iris','Pupil','Limbus']),
                    scalp=(m[:,1]>250)&(labels=='Hair'))
        else:
            gap=opening(xyz)[valid]
            patches=dict(chest=(gap>.95)&(labels=='Shirt'),hand=labels=='Hand',vest=labels=='Tunic',
                    sleeve=labels=='Sleeve',trousers=labels=='Trousers',belt=labels=='Belt')
        return valid,xyz[valid],labels,dict(covered=labels!='',**patches)
    def read(rev,kind):
        folder=P/'textures'/('graded' if rev=='S4' else 's5')
        return np.array(Image.open(folder/f'{part}_{kind}.png'))
    ok,xyz,labels,patches=fields(1024)
    for rev in ('S4','S5'):
        normal=read(rev,'normal')
        delta=abs(normal[:,:,:2].astype(float)-128)
        mr=read(rev,'orm')[ok]/255.
        result[rev]={'atlas_xy':round(delta.mean(),4)}
        for name,k in patches.items():
            assert k.any(),name
            result[rev][name]=dict(xy=round(delta[ok][k].mean(),4),
                    spec=round(mr[k,0].mean(),4) if rev=='S5' else 0.,rough=round(mr[k,1].mean(),4))
    if not j:ok,xyz,labels,patches=fields(2048)
    junction=labels==('Neck' if j else 'Binding')
    d,h=cKDTree(xyz[junction]).query(seam)
    assert d.max()<2
    for rev in ('S4','S5'):
        raw=read(rev,'basecolor')
        pixels=raw[ok]
        join[part,rev]=pixels[junction][h].astype(float)
        y=raw@luma
        blurred=np.array(Image.fromarray(y.astype('u1')).filter(ImageFilter.GaussianBlur(3)))
        fine=abs(y-blurred)[ok]
        for name,k in patches.items():
            y=pixels[k]@luma
            result[rev][name].update(count=int(k.sum()),mean=round(y.mean(),3),sd=round(y.std(),3),fine=round(fine[k].mean(),3))
        if j:
            mask=np.asarray(Image.open(bitmap(0,j,'mask')))[ok]
            for name in ['scalp']:
                k=patches[name]&(mask[:,1]>=250)
                result[rev][name]['dyed_sd']=[round((255*apply(pixels[k]/255.,mask[k]/255.,ramps)@luma).std(),3)
                        for ramps in cfg['materials'][1]['ramps'].values()]
    if len(sys.argv)==1:
        for level in range(4):
            mr=np.asarray(Image.open(bitmap(level,j,'mr')))
            assert not mr[:,:,2].any() and mr[:,:,0].any()
        report['sha256']=digest(export)
for rev in ('S4','S5'):
    diff=abs(join['body',rev]-join['head',rev])
    report[rev+'_neck_join']=dict(samples=len(diff),mean_rgb=round(diff.mean(),3),
                                p95_channel=round(np.percentile(diff,95),3),max_channel=round(diff.max(),3))
    print(report[rev+'_neck_join'])
assert report['S5_neck_join']['p95_channel']<6
(out/'patches.json').write_text(json.dumps(report,indent=2)+'\n')
for part in ('head','body'):
    for k,v in report[part]['S5'].items():
        old=report[part]['S4'][k]
        if k=='atlas_xy':print(part,k,old,v)
        else:print(k,old['xy'],v['xy'],old['mean'],v['mean'],old['sd'],v['sd'],v['spec'],v['rough'],v['fine'])

skin=report['head']['S5']['skin']
assert skin['sd']>=20 and skin['fine']>=4.5,skin
for part,limit in [('head',1.8),('body',1.5)]:
    result=report[part]['S5']
    assert min(result['atlas_xy'],result['covered']['xy'])>=limit
