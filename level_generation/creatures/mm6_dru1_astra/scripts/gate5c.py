"""Audit the candidate itself against the read-only models, paintings and pose cache."""
from druid5c import *
from gate5 import chest_gate
from features import sections

def stretches():
    z=pv[pt,2].mean(1)
    groups=dict(mouth=pg=='Lip',lids=np.isin(pg,['Lash','Eye','Iris','Pupil','Limbus']),
                nostrils=(pg=='Face')&(z>=1480)&(z<1500)&(abs(pv[pt,0]).max(1)<19)&(pv[pt,1].mean(1)<-92))
    data={}
    for key,mask in groups.items():
        t=pt[mask]
        def mat(v):
            a,b,c=v[t].transpose(1,0,2)
            return np.stack((b-a,c-a),axis=2)
        _,r=np.linalg.qr(mat(pv))
        factors=np.linalg.svd(mat(sculpt(pv))@np.linalg.inv(r),compute_uv=False)
        data[key]=[factors.min(),factors.max()]
    return data

def expression():
    after=sculpt(pv)
    left=cKDTree(pv).query(pv[611]*[-1,1,1])[1]
    corners=.94*(after[[left,611],2]-after[602,2])
    length=(after[385,2]-after[325,2])/(pv[385,2]-pv[325,2])
    width=after[354,0]/pv[354,0]
    ratios=stretches()
    assert abs(corners).max()<=1 and 1.04<=length<=1.06 and .95<=width<=.97
    assert all(.92<=lo<=hi<=1.08 for lo,hi in ratios.values())
    return dict(pupil_chin_ratio=length,jaw_width_ratio=width,corners_mm=corners,
                local_stretch_against_uniform_fit=ratios,uniform_scale=.94)

def texture(g,old,l,v):
    h,f=topology(l,old)
    m=layout(l,old,h,f)
    pr,a,ids,t,_=f
    side=int(m['side'])
    orig=material_maps(donor,pr)
    dest=material_maps(g,h[0])
    size=img(donor,orig[0]).width
    uv=m['uvf'][t]*side
    shift=uv-a['TEXCOORD_0'][t].astype(float)*size
    assert np.abs(shift-shift[:,:1].round()).max()<1.e-4
    def area(x):
        a,b,c=x.transpose(1,0,2)
        return norm(np.cross(b-a,c-a),axis=1).sum()
    density=np.sqrt(area(pv[ids[t]-offset])/area(v[ids[t]]))
    assert density>=1
    data=dict(atlas=side,face_source=size,hair_scale=float(m['scale']),
              donor_triangles=len(t),linear_density_ratio=density)
    if l:return data
    x,y=m['xy'].round().astype(int).clip(0,side-1).transpose(2,0,1)
    def pair(k):
        source=np.asarray(img(donor,orig[k]))[y,x,:3]
        output=np.asarray(img(g,dest[k]))[:,:,:3]
        return source,output
    used=m['use']==1
    used[:int(m['reserved'])]=False
    for k in (1,2):
        src,dst=pair(k)
        assert np.array_equal(src[used],dst[used])
    q=np.dstack([uv,np.ones(t.shape)])
    depth=buffer(q,pv[ids[t]-offset,1],side,side)
    mask=nd.binary_erosion((depth<-32)&used,iterations=2)
    def highpass(image):
        lum=image@[.2126,.7152,.0722]
        return (lum-nd.gaussian_filter(lum,1.15))[mask]
    src,dst=map(highpass,pair(0))
    corr=np.corrcoef(src,dst)[0,1]
    gain=dst.std()/src.std()
    assert mask.sum()>10000 and corr>.85 and gain>.85
    data.update(detail_pixels=mask.sum(),detail_correlation=corr,detail_rms_ratio=gain,
                identical_donor_normal_and_orm=True)
    return data

def body(path,v):
    clay=render(path,0,(0,0,1.225),.32,(480,480),aa=1,game=True)[1]
    lum=np.asarray(clay)@[.2126,.7152,.0722]
    y,x=np.indices(lum.shape)
    z=1225-(y-240)/1.5
    patches=(abs(x-240)>42*1.5)&(abs(x-240)<82*1.5)
    upper,lower=[lum[patches&(z>=lo)&(z<lo+24)].mean() for lo in (1258,1188)]
    triangles=tri[np.isin(tags,['Bodice','Skin','Leather edge','Neck','Belt'])]
    widths=[]
    for height,row,x0,x1 in [(1240,390,410,614),(1183,440,420,601),(1076,530,426,595)]:
        ref=(x1-x0)/.844
        actual=np.ptp(sections(v[triangles],height)[:,:,0])
        widths.append(dict(height_mm=height,row_01=row,x_01=[x0,x1],reference_mm=ref,model_mm=actual,
                           relative_error=actual/ref-1))
    tips=[v[hairids[sign*v[hairids,0]>0],2].min() for sign in (-1,1)]
    return dict(luma_upper=upper,luma_lower=lower,contrast=1-lower/upper,widths=widths,side=chest_gate(v),
                lock_tips_mm=tips,torc_to_belt_fraction=(v[1518,2]-np.array(tips))/(v[1518,2]-1142))

def level(g,old,l):
    d=np.load(bs/f'level{l}.npz')
    v=d['v']
    bp,b,bt=raw(g,l,0)
    hp,a,at=raw(g,l,1)
    _,s,st=raw(g,l+4,0)
    _,prev,pt=raw(old,l,0)
    n=len(bt)+len(at)+len(raw(g,l,2)[2])
    assert n==len(st) and (l or n<=12900)
    assert np.array_equal(bt,pt)
    bi=cKDTree(readlevel(l)[0]).query(blender(prev['POSITION'])*1000)[1]
    arm=np.isin(bi,arm_ids)
    assert arm.any() and all(np.array_equal(b[k][arm],prev[k][arm]) for k in b)
    hi=cKDTree(v).query(blender(a['POSITION'])*1000)[1]
    assert np.array_equal(hi[at],d['head']) and np.array_equal(bi[bt],d['body'])
    for attrs,idx in [(a,hi),(b,bi)]:
        assert np.max(abs(blender(attrs['POSITION'])*1000-v[idx]))<.0004
        weights=np.zeros((len(idx),d['w'].shape[1]))
        np.add.at(weights,(np.arange(len(idx))[:,None],attrs['JOINTS_0'].astype(int)),attrs['WEIGHTS_0'])
        assert np.max(abs(weights-d['w'][idx]))<1.e-6
        assert np.max(abs(norm(attrs['NORMAL'],axis=1)-1))<.0001
    for key in ('WEIGHTS_0','JOINTS_0'):
        assert np.array_equal(s[key][st[-len(at):]],a[key][at])
    for i in range(1518,1534):
        for key in ('WEIGHTS_0','JOINTS_0','POSITION','NORMAL'):
            shared=np.vstack([a[key][hi==i],b[key][bi==i]])
            assert (hi==i).any() and (bi==i).any() and (shared==shared[0]).all()
    assert d['cloth_start']==len(bt)+len(raw(old,l,1)[2])
    assert hp['extensions']['KHR_materials_variants']['mappings'][0]['variants']==[0,1,2]
    assert np.all(d['w'][np.unique(hi[hi>=offset]),5]==1)
    return dict(visible=n,shadow=len(st),arm_vertices_identical=arm.sum(),neck_ring_identical=16,
                head=texture(g,old,l,v))

def neck_colour(g):
    # Compare visible skin just outside the gold torc. Check the actual dye mask for all variants.
    patches=[]
    for j,(lo,hi) in enumerate([(1330,1355),(1390,1415)]):
        p,a,_=raw(g,0,j)
        x,y,z=blender(a['POSITION']).T*1000
        take=(abs(x)<25)&(y<0)&(z>lo)&(z<hi)
        def rgb(slot):
            im=np.asarray(img(g,slot))[:,:,:3]
            return sample([im],a['TEXCOORD_0'][take],np.zeros(take.sum()))
        for binding in p['extensions']['KHR_materials_variants']['mappings']:
            mat=g.json['materials'][binding['material']]
            if j==0:
                assert not rgb(mat['extras']['openyamm_region_mask']['index']).any()
            assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==material_maps(g,p)[0]
        patches.append(rgb(material_maps(g,p)[0]).mean(0))
    assert abs(patches[0]-patches[1]).max()<10
    return dict(body_rgb=patches[0],neck_rgb=patches[1],shared_tiers=['A','B','C'])

def verify():
    assert sha(target)==sha(v4)==archive
    old,g=Glb(new),Glb(candidate)
    for k in ('nodes','animations','skins','materials','meshes','extensions'):
        assert old.json[k]==g.json[k]
    for anim in g.json['animations']:
        for channel in anim['samplers']:
            for key in ('input','output'):
                i=channel[key]
                assert np.array_equal(old.accessor(i),g.accessor(i))
    assert g.json['nodes'][g.json['skins'][0]['joints'][5]]['name']=='B_Head'
    data=dict(v4_sha256=archive,input_sha256=sha(new),candidate_sha256=sha(candidate),donor_sha256=sha(pfem),
              expression=expression(),neck=neck_colour(g),levels=[level(g,old,l) for l in range(4)],
              clips_unchanged=[a['name'] for a in g.json['animations']])
    for key,path,v in [('v4',v4,base),('5a',new,av),('5c',candidate,np.load(bs/'level0.npz')['v'])]:
        data[key]=body(path,v)
        assert (data[key]['contrast']>=.15)==(key=='5c')
    result=data['5c']
    result['lock_shortening_mm']=np.subtract(result['lock_tips_mm'],data['5a']['lock_tips_mm'])
    assert all(abs(d['relative_error'])<=.04 for d in result['widths'])
    assert all(result['side'][key]['maximum_px']<=6 for key in ('3','4'))
    contacts=json.loads((proof/'contacts.json').read_text())
    assert len(contacts)==4
    for l,reports in contacts.items():
        assert sum(r['samples'] for r in reports.values())==721 and reports['Look']['samples']==8
        assert all(not r['pairs'] for r in reports.values())
        lo=min(min(r['gap_min']) for r in reports.values())
        hi=max(max(r['gap_max']) for r in reports.values())
        assert 0<lo<=hi<=5
        data['levels'][int(l)].update(samples=721,contacts=0,nearest_lock_mm=[lo,hi])
    assert (proof/'gait.txt').read_text().strip().endswith('PASSED')
    assert (proof/'winding.txt').read_text().strip().endswith('inverted closed parts: 0')
    assert 'sheet ' in (proof/'look.log').read_text()
    for name in ('user_view','transplant','faces','head','arms','levels','torso','look'):
        with Image.open(proof/(name+'.png')) as im:im.verify()
    (proof/'measurements.json').write_text(json.dumps(data,indent=2,default=lambda u:u.tolist())+'\n')
    print('Passed',sha(candidate),data['neck'],flush=True)

if __name__=='__main__':verify()
