"""Two local grades of the original brow strands, sharing the signed-off 4c head."""
from grade import *
out4d=work/'s4d'
out4d.mkdir(exist_ok=True)
v2=work/'s4c/graded'
versions={'A':(2.75,.15),'B':(3.05,.22)}

def samples():
    # Keep only forehead and socket samples from the 4K atlases during iteration.
    path=out4d/'eyes.npz'
    if not path.exists():
        f,pt,ok=sample('head',4096)
        x,y,z=pt.transpose(2,0,1)
        k=(abs(x)<54)&(z>1530)&(z<1563)&(y<-53)
        which=np.load(work/'head_uv.npz')['which'][f[k]]
        k[k]=np.isin(tags[which],['Face','Brow'])
        source=raw('head','base_color')
        def grade4(version):
            return np.array(Image.open(work/version/'graded4k.png'))[k]
        pore=source@LUMA.astype('f')
        high=pore-blur(pore,3.8)
        row,col=np.where(k)
        np.savez(path,xyz=pt[k],valid=ok[k],rawY=pore[k],detail=high[k],
                 skin_noise=high[(row-57)%4096,(col-37)%4096],row=row,col=col,
                 previous=grade4('s4b'),current=grade4('s4c'))
    return np.load(path)

def footprint():
    f,pt,ok=sample('head',1024)
    kind=tags[np.load(work/'head_uv.npz')['which'][f]]
    return pt,ok,kind

def grade_brows(version,s,pts,valid,kind):
    height,lift=versions[version]
    x,y,z=s['xyz'].T
    u=abs(x)
    a=s['rawY']
    # Preserve the taper and the variation between sides. Follow the centre of
    # gravity of each raw arch outwards, levelling just the inner third.
    raw_alpha=ramp01(a,145,34)*ramp01(z,1545,1547)*ramp01(u,9,13)*ramp01(u,51,46)
    strip=(z>1544)&(z<1559)&(u>8)&(u<52)&(y<-55)
    source=strip&s['valid']
    bu,bz=u[strip],z[strip]
    plane=np.stack([x[source],z[source]],1)
    column=(u[source]*4).astype(int)
    weights=raw_alpha[source]
    def smooth(w):
        return nd.gaussian_filter1d(np.bincount(column,weights=w,minlength=210),4)
    centre=smooth(z[source]*weights)/np.maximum(.001,smooth(weights))
    arch=np.interp(bu,np.arange(210)/4+.125,centre)
    level=1550.9
    target=level+(arch-level)*ramp01(bu,26,34)-.10*band(bu,17,6)
    # Give the inner hairs some extra depth and keep the original outer sweep.
    width=height/4.154*(1+.10*band(bu,18,6))
    query=np.stack([x[strip],arch+(bz-target)/width],1)
    near=cKDTree(plane).query(query)[1]
    strength=np.zeros_like(z)
    strength[strip]=raw_alpha[source][near]*ramp01(query[:,1],1559,1557)*.96
    detail=s['detail'][source][near].clip(-15,15)
    # Keep the low beard stops shared. A warm undertone through the tips
    # counters the cool grey without changing a single beard or hair swatch.
    warm=mix(np.array([115,83,56]),np.array([135,70,37]),ramp01(strength[strip],.55,.93))
    carrier=warm+detail[:,None]*.32

    # Interpolate the actual two socket grades below the brow. Only the strip
    # vacated by old hairs needs neighbouring forehead skin and pore detail.
    before=s['previous'].astype('f')
    after=s['current'].astype('f')
    root=ramp01(z,1542,1539)+ramp01(u,18,13)
    # Blend amounts calibrated on the same bare-shadow samples used in 4c.
    socket_mix,root_mix={'A':(.392,.405),'B':(.649,.589)}[version]
    factor=socket_mix+(root_mix-socket_mix)*sat(root)
    base=mix(before,after,factor)
    skin_tone=skin+s['skin_noise'].clip(-5,5)[:,None]
    shade=band(u,17,17)*band(z,1546,6)
    skin_tone-=shade[:,None]*[24,23,20]*(1-lift)
    # Feather a shallow contact shadow into the socket under the lower edge.
    skin_tone-=band(z,1549.3,1.9)[:,None]*[10,9,7]*ramp01(u,10,16)[:,None]
    skin_tone+=.15*s['detail'].clip(-6,6)[:,None]
    repair=ramp01(z,1544.2,1546.3)*ramp01(z,1559,1556.5)
    repair*=ramp01(u,7,11)*ramp01(u,52,48)
    base=mix(base,skin_tone,repair)
    base=mix(after,base,ramp01(u,3,7)*ramp01(u,53,50)*ramp01(z,1531,1534)*ramp01(z,1560,1558)*ramp01(-y,54,57))
    # The upper lid faces the key light. Soften its highlight at the crease.
    ridge=1544.15-.032*(u-28.6)**2
    lid=band(z,ridge,1.22)*ramp01(u,19,25)*ramp01(u,42,36)*ramp01(y,-88,-86)
    base*=(1-.225*lid)[:,None]
    base[strip]=mix(base[strip],carrier,ramp01(strength[strip],.02,.92)**.62)

    # Refilter only the affected 4K samples. Discard Lanczos ringing beyond
    # the face charts and carry the new colour across the same atlas gutters.
    row,col=s['row'],s['col']
    buf=np.array(Image.open(work/'s4c/graded4k.png'))
    buf[row,col]=scale(base)
    painted=np.array(Image.fromarray(buf).resize((1024,1024),Image.Resampling.LANCZOS))
    matte=np.zeros((4096,4096),'u1')
    matte[row,col]=scale(strength*255)
    matte=np.array(Image.fromarray(matte).resize((1024,1024),Image.Resampling.BOX))
    x,y,z=pts.transpose(2,0,1)
    u=abs(x)
    zone=valid&(u<53)&(y<-54)&(z>1530)&(z<1561)&np.isin(kind,['Brow','Face'])
    rgb=np.array(Image.open(maps/'head_basecolor.png'))
    mask=np.array(Image.open(maps/'head_mask.png'))
    # A few shared gutter pixels belong to the temple. Keep the hairline byte-identical.
    zone&=mask[:,:,1]==0
    rgb[zone]=painted[zone]
    mask[zone,2]=matte[zone]
    margin=gf.pad(zone,valid)&(mask[:,:,1]==0)
    for name,value in [('basecolor',rgb),('mask',mask)]:
        pad=gf.pad(value,valid)
        value[margin]=pad[margin]
        Image.fromarray(value).save(out4d/version/f'head_{name}.png')
    return rgb,mask

def measure(version,pts,valid,kind,rgb,mask):
    old=np.array(Image.open(v2/'head_basecolor.png'))@LUMA
    prior=np.array(Image.open(v2/'head_mask.png'))
    x,y,z=pts.transpose(2,0,1)
    u=abs(x)
    k=valid&(u>=12)&(u<49)&(z>1544)&(z<1559)&(y<-55)
    col=u[k].astype(int)-12
    heights=np.bincount(col,weights=mask[k,2]/255)*15/np.bincount(col)
    def arch(a,b,side):
        q=k&(u>=a)&(u<b)&(x*side>0)
        return float(np.average(z[q],weights=mask[q,2]))
    result=dict(height=float(heights.mean()),inner_offset=[arch(15,21,s)-arch(25,31,s) for s in (-1,1)])
    face=valid&np.isin(kind,['Brow','Face'])&(y<-70)&(prior.max(2)==0)
    for name,area in [('socket',(u>16)&(u<40)&(z>1543)&(z<1549)&(old<125)),
                      ('root',(u>10)&(u<17)&(z>1535)&(z<1545))]:
        a=face&area
        before=np.median(old[a])
        after=np.median(rgb[a]@LUMA)
        result[name]=float(100*(after/before-1))
    target,boost=versions[version]
    assert abs(result['height']-target)<.005 and max(map(abs,result['inner_offset']))<.3
    assert all(abs(result[k]-boost*100)<.35 for k in ('socket','root')),result
    return result

if __name__=='__main__':
    s=samples()
    pt=footprint()
    for version in sys.argv[1:] or versions:
        (out4d/version).mkdir(exist_ok=True)
        rgb,m=grade_brows(version,s,*pt)
        print(version,measure(version,*pt,rgb,m),flush=True)
