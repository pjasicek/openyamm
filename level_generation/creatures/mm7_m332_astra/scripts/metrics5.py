"""Compare texture distributions on fixed patches of the approved surface, before lighting."""
from grade import np,Image,cKDTree,json,work,sample,edge,tags,apply
from pack5 import P,bitmap,out,export,digest

report={'sha256':digest(export)}
cfg=json.loads((P/'textures/final/ramps.json').read_text())
seam=edge('Neck','Chest').data
join={}
luma=np.array([.299,.587,.114])
for j,part in enumerate(('body','head')):
    result=report[part]={}
    def fields(n):
        face,xyz,valid=sample(part,n)
        labels=tags[np.load(work/f'{part}_uv.npz')['which'][face[valid]]]
        x,y,z=xyz[valid].T
        u=abs(x)
        if j:
            patches=dict(cheek=(labels=='Face')&(u>23)&(u<49)&(z>1591)&(z<1615)&(y<-70),
                         throat=(labels=='Neck')&(y<-47),ear=labels=='Ear',lip=labels=='Lip',
                         eye=np.isin(labels,['Eye','Iris','Pupil','Limbus']),
                         scalp=labels=='Hair',tail=labels=='Tail')
        else:
            patches=dict(chest=(labels=='Chest')&(z>1370),shoulder=(labels=='Arm')&(z>1350)&(y<-15),
                         hand=labels=='Hand',leather=labels=='Vest',brass=labels=='Brass',hose=labels=='Trousers')
        return valid,xyz[valid],labels,dict(covered=labels!='',**patches)
    def read(rev,kind):
        folder=P/'textures'/('final' if rev=='S4' else 's5')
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
    join_tag=labels==('Neck' if j else 'Chest')
    distances,near=cKDTree(xyz[join_tag]).query(seam)
    assert distances.max()<4
    for rev in ('S4','S5'):
        pixels=read(rev,'basecolor')[ok]
        join[part,rev]=pixels[join_tag][near].astype(float)
        for name,k in patches.items():
            y=pixels[k]@luma
            result[rev][name].update(count=int(k.sum()),mean=round(y.mean(),3),sd=round(y.std(),3))
        if j:
            mask=np.asarray(Image.open(bitmap(0,j,'mask')))[ok]
            for name in ['scalp','tail']:
                k=patches[name]&(mask[:,1]>=250)
                result[rev][name]['dyed_sd']=[round((255*apply(pixels[k]/255.,mask[k]/255.,ramps)@luma).std(),3)
                        for ramps in cfg['materials'][1]['ramps'].values()]
    for level in range(4):
        mr=np.asarray(Image.open(bitmap(level,j,'mr')))
        assert not mr[:,:,2].any() and mr[:,:,0].any()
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
        else:print(k,old['xy'],v['xy'],old['mean'],v['mean'],old['sd'],v['sd'],v['spec'],v['rough'])
