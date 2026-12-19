"""Audit the local paint handoff against the renewed freeze. No runtime model required."""
from regions import *
from texels import sample
from pigment import level
import hashlib,shutil
import texture_quality as quality
import gutter_fill as gf
out=P/'review/s3b'
def read(key):return json.loads((out/(key+'.json')).read_text())
def write(key,v):(out/(key+'.json')).write_text(json.dumps(v,indent=2)+'\n')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
original=P/'work/s3b/original'
old=np.load(original/'bound.npz')
for k in ('tri','tag','W','uv','head','wood'):assert np.array_equal(old[k],data[k])
current=np.load(work/'actions.npz')
before=np.load(original/'actions.npz')
for k in current:
    if k!='v':assert np.array_equal(current[k],before[k]),k
for k in ['freeze','reimport','contact_neutral','contact_actual','contact_skin']:
    shutil.copyfile(review/(k+'.json'),out/(k+'.json'))
for k,val in read('freeze').items():assert val==digest(P/k)
for k,n in [('neutral',1),('actual',735),('skin',1240)]:
    rows=read('contact_'+k).values()
    assert sum(r['frames'] for r in rows)==n and all(not r['hits'] for r in rows)
delta=(data['v']-old['v'])*1000
idx=np.flatnonzero(delta.any(1))
assert len(idx)==10 and 6<delta[876,2]<8
write('nape',dict(moved_mm={int(i):delta[i].round(5).tolist() for i in idx},unchanged=[k for k in current if k!='v'],
    before_head=digest(original/'head.glb'),after_head=digest(P/'requests/head.glb')))
assert set(read('returns'))=={'body','head'} and sum(d['credits'] for d in read('returns').values())==20
for a,n in [('primary',20),('backup',0)]:assert read('credits_before')[a]['balance']-read('credits_after')[a]['balance']==n
ramps=json.loads((tex/'pmn2_ramps.json').read_text())
assert len(ramps['materials'])==1 and ramps['variants']==['pmn2_'+k for k in 'abcd']
assert set(level['gains'])|set(level['wool'])==set(parts)|{'Staff'}
for name,r in ramps['materials'][0]['ramps'].items():
    assert len(r)==1 and len(r[0]['colors'])==16
    colors=np.array(r[0]['colors'])
    assert colors.min()>=0 and colors.max()<=1 and np.all(np.diff(colors@rv.LUMA)>0)
    if name!='pmn2_b':assert np.all(colors[:,1]<colors.max(1))
quality_data={}
means={}
folds={}
for part,stem,W in [('body','pmn2',2048),('head','pmn2_head',1024),('staff','pmn2_staff',256)]:
    path=(work if part=='staff' else P/'requests')/(part+'.glb')
    m,=quality.measure(path)['materials']
    uv=gf.uv_triangles(path)
    a=np.load(work/f'{part}_uv.npz')
    assert abs(uv-a['uv']*[1,-1]-[0,1]).max()<1e-6
    m['median_px_m']=round(m['density_p50']/np.ptp(a['positions'].reshape(-1,3),axis=0).max())
    assert m['texture']==W and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3 and m['atlas_pct']>=65
    quality_data[part]=m
    cover={}
    for key in ['basecolor','normal','orm','material_classes']+(['region_mask'] if part=='body' else []):
        pic=np.array(Image.open(tex/f'{stem}_{key}.png'))
        h,w=pic.shape[:2]
        assert w==(W if key=='basecolor' else min(W,1024)) and h==max(w,1024)
        if w not in cover:cover[w]=gf.coverage(uv,h,w)
        if key=='material_classes':
            assert np.array_equal(pic>0,cover[w])
            continue
        assert np.array_equal(pic,gf.pad(pic,cover[w])),(part,key)
        if key=='normal':assert abs(np.linalg.norm(pic/127.5-1,axis=-1)-1).max()<.01
        if key=='orm':assert not pic[:,:,2].any() and pic[:,:,1].min()>96
        if key=='region_mask':assert not pic[:,:,1:].any()
        if key!='basecolor':continue
        f,_,valid=sample(part,h)
        tags=parts[a['which']] if part!='staff' else np.full(len(a['uv']),'Staff')
        for label in np.unique(tags):
            rgb=pic[(tags==label)[f]&valid]
            if label in level['wool']:
                folds[label]={}
                for key,rs in ramps['materials'][0]['ramps'].items():
                    r,=rs
                    lum=rv.srgb_to_linear(rgb/255)@rv.LUMA
                    colors=np.stack([np.interp(lum,np.linspace(*r['range'],16),c) for c in np.array(r['colors']).T],1)
                    y=(1.055*(colors*.85)**(1/2.4)-.055)@rv.LUMA
                    ratios=np.array([y.min(),y.max()])/np.median(y)
                    folds[label][key]=ratios.round(5).tolist()
                    assert ratios[0]>=.70 and ratios[1]<=1.20,(label,key,ratios)
            means[label]=[round(float(rgb.mean(0)@rv.LUMA),2),*rgb.mean(0).round(2).tolist()]
        print(part,m['atlas_pct'],m['stretch_p90'],m['fragment_surface_pct'],flush=True)
write('folds',folds)
write('quality',quality_data)
write('base_means',means)
for k,rows in read('cloth').items():
    for row in rows:
        a,b=[np.array(row[s]) for s in ('reference','paint')]
        assert abs(b[3]-a[3])<=5 and abs(b[4]/a[4]-1)<.10
        assert abs(row['lit_median']-b[0])<2,(k,row)
for k,row in read('hair').items():
    a,b=[np.array(row[s]) for s in ('reference','paint')]
    assert np.max(abs(b[[0,3,4]]/a[[0,3,4]]-1))<.05,k
skin=read('skin')
def diff(i,j):return float(np.max(np.abs(np.array(skin[i])-skin[j])))
assert diff('Neck','Collar')<=3
worst=max(diff(a,b) for a in skin if a.startswith('Face') for b in skin if b.startswith(('Arm','Hand')))
assert worst<=8
print('Skin largest delta',worst)
files=[*tex.glob('pmn2*'),P/'work/s3b/stage3.blend',P/'scripts/levels.json']
write('paint_hashes',{str(f.relative_to(P)):digest(f) for f in files})
print('Stage 3b paint gates passed')
