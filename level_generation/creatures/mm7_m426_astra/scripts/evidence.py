"""Bandpass comparison on the 1–12 mm scales and palette inspection through 64 px."""
from ramps import *
from scipy import ndimage as nd
from PIL import Image
work=P/'work'
review=P/'review/s5'
def detail(key,size):
    data=np.load(work/f'{key}_uv.npz')
    labels=data['tags']
    face,xyz,inside=sample(key,size)
    prefix='m426_head' if key=='head' else 'm426'
    raw=np.array(Image.open(work/f'{key}_raw.png'),dtype='f')
    end=np.array(Image.open(tex/f'{prefix}_basecolor.png'),dtype='f')
    x,y,z=xyz.transpose(2,0,1)
    r,g,b=raw.transpose(2,0,1)
    masks={}
    if key=='head':
        masks['nape strand repair']=(labels=='Hair')[face]&(y<104)&(z<1595)
        masks['eyes, lips, jewellery']=np.isin(labels,['Eye','Iris','Pupil','Lip','Earring','Lash'])[face]
        masks['ear spill']=((labels=='Hair')[face]&(z<1590)&(y>-50)&(b>36))|((abs(x)>53)&(z<1588)&((g-b>43)|(g>153))&np.isin(labels,['Face','Ear'])[face])
        masks['skin repairs']=(labels=='Skin')[face]&((abs(x)>114)|(z<1372)|((abs(x)<80)&(z<1414)))
        masks['neck edge']=(labels=='Neck')[face]&(r<178)
    else:
        masks['removed weave']=np.isin(labels,['Foot','Hand','Arm','Leg'])[face]
        masks['cord and piping shadows']=(labels=='Bodice')[face]&((z<1202)|(z>1260)|(abs(x)>114))
        masks['trim and lining']=np.isin(labels,['Gold','Belt','Cuff','Chain','Inlay','Lining'])[face]
        masks['shoulder seam']=(labels=='Arm')[face]&(abs(x)<194)
        masks['cloth bleed']=np.isin(labels,['Bodice','Skirt'])[face]&((r<=64)|(r<=1.55*g)|(r<=1.45*b)|(g>=94)|(z<253))
        masks['cape spill']=(labels=='Cloak')[face]&((r>35)|(g>40)|(b<47)|(b>117)|(r>b*.39)|((z>1080)&(abs(x)<185)))
        masks['band spill']=np.isin(labels,['Border','Binding'])[face]&((b<=153)|(r<=105)|(r>=189))
        masks['arm, foot and leg spill']=np.isin(labels,['Arm','Hand','Foot','Leg'])[face]&((r<164)|(g<103)|(b<75)|(g>190)|(r-g<28)|(r-g>90)|(g-b>56)|(g-b<17))
    good=inside.copy()
    codes=np.zeros_like(face,dtype='u1')
    for j,m in enumerate(masks.values(),1):
        good&=~m
        codes[m&inside]=j
    Image.fromarray(codes*23).save(review/f'{key}_local_edits.png')
    resolution=json.loads((P/f'review/s3/{key}_layout.json').read_text())['median_px_m']/1000
    delta=np.zeros((*face.shape,2),'f')
    # Normalised convolution omits edited pixels and empty gutters.
    for sign,mm in [(1,1),(-1,12)]:
        sigma=mm*resolution/2.355
        w=nd.gaussian_filter(good.astype('f'),sigma)
        for j,img in enumerate([raw,end]):
            delta[:,:,j]+=sign*nd.gaussian_filter((img@LUMA).astype('f')*good,sigma)/np.maximum(w,.001)
    def score(m):
        a,b=delta[m].T
        return [float(np.corrcoef(a,b)[0,1]),float(b.std()/a.std()),len(a)]
    interior=nd.binary_erosion(good,iterations=2)
    result={'detail':score(interior),'surface_pct':100*good.sum()/inside.sum(),'masks':list(masks)}
    print(key,result,flush=True)
    for k in np.unique(labels):
        m=interior&(labels==k)[face]
        if m.sum()>400:result[k]=score(m)
    return result
def folds():
    face,xyz,inside=sample('body',2048)
    d=np.load(work/'body_uv.npz')
    t=np.load(work/'bound.npz')['tri'][d['which']]
    outer=np.isin(t,np.ravel(json.loads((work/'sections.json').read_text())['cloak'])).any(1)
    y=(np.array(Image.open(tex/'m426_basecolor.png'))@LUMA).astype('f')
    z=xyz[:,:,2]
    # Remove grain with a 12 mm FWHM kernel. Normalise at chart edges to exclude neighbouring paint.
    sigma=12*json.loads((P/'review/s3/body_layout.json').read_text())['median_px_m']/2355
    results={}
    for part in ('Skirt','Cloak'):
        labels=d['tags']==part
        if part=='Cloak':labels&=outer
        m=inside&labels[face]
        use=m&(z>250)&(z<950)
        light=nd.gaussian_filter(y*m,sigma)[use]/nd.gaussian_filter(m.astype('f'),sigma)[use]
        q=np.percentile(light,[0,1,50,99,100])
        results[part]=dict(median=float(q[2]),relative=(q/q[2]).round(4).tolist(),samples=int(use.sum()))
    print(results,flush=True)
    for key,lo,hi in [('Skirt',.62,1.22),('Cloak',.65,1.25)]:
        q=results[key]['relative']
        assert lo<=q[0] and q[-1]<=hi
    return results
def mips():
    ramps=json.loads((tex/'m426_ramps.json').read_text())['materials'][0]['ramps']
    base=Image.open(tex/'m426_basecolor.png')
    mask=Image.open(tex/'m426_region_mask.png')
    core=np.load(work/'tier.npy')
    cloth=core&sample('body',2048)[2]&(np.load(work/'coverage.npy')==1)
    color=np.array(base)[cloth]
    assert (np.ptp(color,1)==0).all()
    result={}
    for n in (2048,1024,512,256,128,64):
        v=np.asarray(base.resize((n,n),Image.Resampling.BOX))
        channels=np.asarray(mask.resize((n,n),Image.Resampling.BOX))[:,:,:2]
        m=channels.sum(-1)
        result[n]={}
        # Every source sample belongs to the garment. This excludes mixed footprints along gold trim.
        inside=cloth.reshape(n,2048//n,n,2048//n).all((1,3))
        assert np.all(m[inside]>0)
        for t,stops in ramps.items():
            src=v[m>0]/255.
            # Inspect every active dye sample before the mask mixes in uncoloured surfaces.
            r,g,b=apply(src,channels[m>0]/m[m>0,None],stops).T
            ok={'a':(r>g)&(r>b),'b':(b>r)&(b>g),'c':(g>r)&(g>b)}[t[-1]]
            assert ok.all()
            use=inside|(m==255)
            rgb=apply(v[use]/255.,channels[use]/255.,stops)
            axis={'a':0,'b':2,'c':1}[t[-1]]
            tinted=rgb[:,axis]>np.delete(rgb,axis,1).max(1)
            assert tinted.all()
            result[n][t]=dict(active=len(ok),wrong_dye=int((~ok).sum()),
                              interior=len(tinted),wrong_after_blend=int((~tinted).sum()))
    return result
if __name__=='__main__':
    data={n:detail(n,s) for n,s in [('head',1024),('body',2048)]}
    data['mips']=mips()
    data['folds']=folds()
    (review/'detail.json').write_text(json.dumps(data,indent=2))
    for k in ('head','body'):
        a,b,n=data[k]['detail']
        assert a>=.85 and .75<=b<=1.1
