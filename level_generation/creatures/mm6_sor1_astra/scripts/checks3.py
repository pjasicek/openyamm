"""Measure the packed maps, both unedited returns and the same-light preview."""
from paint3 import *
import texture_quality
import colorsys
from values import shots,load_clip,index
from gutter_fill import coverage
from tier_textures import apply
def texture(part,key):
    return np.array(Image.open(out/f'sor1_{part}_{key}.png'))
def verify(part):
    a=np.load(work/f'{part}_uv.npz')
    q=json.loads((report/f'{part}_quality.json').read_text())
    assert q['atlas_pct']>=65 and q['spread']<=1.3 and q['stretch_p90']<=1.5
    assert q['fragment_surface_pct']<=3 and not q['zero_area']
    metrics={}
    if part!='staff':
        m,=texture_quality.measure(P/f'meshy/{part}/model_urls_glb.glb')['materials']
        print('return',m,flush=True)
        for k in ('triangles','atlas_pct','spread','fragment_surface_pct','stretch_p90'):
            assert abs(q[k]-m[k])<.11,(k,q[k],m[k])
        metrics['return']=m
    filled={}
    for key in ['basecolor','normal','orm','region_mask']:
        im=texture(part,key)
        n=len(im)
        assert im.shape==(n,n,3)
        assert n==(2048 if key=='basecolor' and part=='body' else 512 if part=='staff' else 1024)
        if n not in filled:filled[n]=coverage(a['uv']*[1,-1]+[0,1],n,n)
        assert np.array_equal(im,pad(im,filled[n]))
        if key=='orm':assert not im[:,:,2].any()
        if key=='normal':
            metrics['normal_correlation']=round(measure(im),4)
            assert metrics['normal_correlation']>=0
        if key=='region_mask':
            p,inside,tag,r=mask(part,n)
            assert np.array_equal(im[inside,0],255*r[inside])
            assert not im[:,:,1:].any()
    if part=='staff':return metrics
    color=texture(part,'basecolor')
    n=len(color)
    p,inside,tag,r=mask(part,n)
    x,y,z=p.transpose(2,0,1)
    raw=read(part,'base_color',n)
    sample_area=(tag('Robe')&(z<980)) if part=='body' else tag('Hair')&(z>1610)
    patch=nd.binary_erosion(sample_area&inside,iterations=14)
    def energy(img):
        lum=img@LUMA.astype('f')
        return [round(float((nd.gaussian_filter(lum,lo)-nd.gaussian_filter(lum,hi))[patch].std()),3)
                for lo,hi in [(0,1),(4,16)]]
    metrics['fine_and_broad']=[energy(i) for i in [raw,color]]
    if part=='body':
        border=neck_return(p,tag)&inside&(abs(y+22)<3)&(abs(x)<69)
        for sign,label in [(1,'left'),(-1,'right')]:
            metrics[label]=np.median(color[inside&tag('Hand')&(x*sign>0)],0).tolist()
        metrics['gold']=np.median(color[tag('Gold','Cuff')&inside],0).tolist()
        sel=tag('Robe','Wing','Sleeve')&inside&r
        lum=color@LUMA.astype('f')
        for name,part_sel,low,high in [('skirt',tag('Robe')&(z<1129),.62,1.22),
                                       ('chest',tag('Robe')&(z>=1129),.7,1.2),('sleeve',tag('Sleeve'),.7,1.2)]:
            use=part_sel&sel
            f=nd.gaussian_filter(use.astype('f'),5)
            folds=nd.gaussian_filter(lum*use,5)[use]/f[use]
            folds/=np.median(folds)
            metrics[name+'_range']=np.round([folds.min(),folds.max()],3).tolist()
            print(name,metrics[name+'_range'],flush=True)
            assert folds.min()>=low and folds.max()<=high
        # Apply the shader to every distinct wool colour and compare the hue with native samples.
        rgb=np.unique(color[sel].reshape(-1,3),axis=0)/255
        data=json.loads((out/'sor1_ramps.json').read_text())['materials'][0]
        for t,h in zip('abc',[43,0,264]):
            dst=apply(rgb,np.ones_like(rgb),data['ramps']['sor1_'+t])
            angles=np.array([colorsys.rgb_to_hsv(*row)[0]*360 for row in dst])
            metrics[t+'_hue_error']=round(float(np.max(abs((angles-h+180)%360-180))),2)
            assert metrics[t+'_hue_error']<=6
    else:
        border=tag('Neck')&inside&~r&(abs(y+24)<1)&(z<1463)&(abs(x)<69)&(abs(x)>61)
        for label in ('Face','Ear','Neck'):
            sel=tag(label)&inside&~r
            if label=='Neck':sel&=(z<1510)
            metrics[label]=np.median(color[sel],0).tolist()
    assert border.sum()>0
    metrics['border']=[color[border].min(0).tolist(),color[border].max(0).tolist(),int(border.sum())]
    print(part,metrics,flush=True)
    return metrics
m={part:verify(part) for part in ('head','body','staff')}
for hand in ('left','right'):
    assert np.max(abs(np.subtract(m['body'][hand],m['head']['Face'])))<=8
assert np.ptp(np.array([m[p]['border'][:2] for p in ['head','body']]).reshape(-1,3),axis=0).max()<=3
data={t:shots(t,True) for t in 'abc'}
for t,(low,high) in zip('abc',[(30,36),(17,22),(36,42)]):
    line=data[t]
    for k in ['chest','sleeve']:
        assert low<=line[k][0]<=high
    assert line['skirt'][0]>=.6*line['chest'][0]
    for k in ['chest','sleeve','skirt']:
        assert 5<=line[k][1]<=7
    assert 105<=line['face'][0]<=125 and 35<=line['hair'][0]<=50
    for k in ['handL','handR']:
        assert np.max(abs(np.subtract(line[k][3:],line['face'][3:])))<=8
    for k in ['bracer','belt']:assert 120<=line[k][0]<=150
g=load_clip('Death')
a,b=g[[36,50],index['Spine3'],:3,2]
m['brace_deg']=float(np.degrees(np.arccos(a@b)))
assert m['brace_deg']>=8
(report/'values.json').write_text(json.dumps(data,indent=2))
(report/'paint_checks.json').write_text(json.dumps(m,indent=2))
print('Passed all measurements, brace',m['brace_deg'])
