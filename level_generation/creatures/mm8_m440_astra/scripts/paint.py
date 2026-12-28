"""Grade the projected paint in material regions and bake high detail to the shared atlases."""
from view import *
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import sys,json
from leather import panels
work=P/'work'
folder=work/'paint'
colors=dict(Skin=(130,85,59),White=(218,199,147),Amber=(166,108,30),Dark=(26,13,16),
    Iron=(51,47,45),Steel=(97,98,97),Brass=(159,111,53),Horn=(186,159,108),Strap=(48,51,43),
    Leather=(76,48,33),Mail=(55,56,60),Green=(71,99,51),Loin=(56,36,29),Fur=(108,72,48),
    Hide=(78,51,33),Bone=(169,134,85),Oak=(76,49,32),Tooth=(178,139,83))
names=list(colors)
def mat(key):return names.index(key)
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def gauss(x,c,w):return np.exp(-((x-c)/w)**2)
def reduce_paint(target,level,idx,a,tone):
    # Filter in object space so the averaging window crosses UV seams, but not material edges.
    # A texel represents its share of a triangle's physical area.
    d=np.load(work/('Club.npz' if target=='club' else 'M440.npz'))
    layout=np.load(work/(target+'_uv.npz'))
    near=layout['idx'][layout['level']==0]
    v=d['v'][d['f'][near]]*1000
    area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
    f=a['face']
    size=area/np.maximum(np.bincount(f)[:len(area)],1)
    pos=a['rest']
    for material in np.unique(idx[level>=2]):
        src=np.flatnonzero((level==0)&(idx==material))
        if not len(src):continue
        origin=pos[src].min(0)
        step=10.
        at=np.rint((pos[src]-origin)/step).astype(int)
        shape=at.max(0)+1
        ij=np.ravel_multi_index(at.T,shape)
        weight=size[f[src]]
        def raster(value):
            return np.bincount(ij,weight*value,minlength=np.prod(shape)).reshape(shape)
        density=raster(1)
        rgb=[raster(c) for c in tone[src].T]
        for lod,radius in [(2,19),(3,34)]:
            dst=np.flatnonzero((level==lod)&(idx==material))
            if not len(dst):continue
            coords=((pos[dst]-origin)/step).T
            def blurred(grid):
                sm=nd.gaussian_filter(grid,radius/step,mode='constant')
                return nd.map_coordinates(sm,coords,order=1,mode='nearest')
            den=blurred(density)
            color=np.stack([blurred(channel) for channel in rgb],axis=1)
            tone[dst]=np.divide(color,den[:,None],out=np.broadcast_to(np.average(tone[src],axis=0,weights=weight),
                                 color.shape).copy(),where=den[:,None]>1e-8)
def grade(target, tone, idx, level, rest):
    # Work on the actual 8-bit values after the distance filter. Keep the ungraded
    # height source, the palette ramps and every material outside these two intact.
    use = idx == mat('Oak' if target == 'club' else 'Skin')
    rgb = tone.astype('u1')
    before = rgb[use].astype(float)
    if target == 'club':
        gain = [1.159/1.281, 1., 1.083/1.185]
    else:
        _,y,z = rest[use].T
        # Both atlases use one smooth transition from the nape to the forward jaw.
        blend = smooth((z-140)/213)*smooth((y-1120)/115)
        rg = 1.401 - .062*blend
        gb = 1.457 - .155*blend
        base_rg,base_gb = (1.459,1.20) if target == 'head' else (1.373,1.263)
        gain = np.column_stack((rg/base_rg, np.ones_like(rg), base_gb/gb))
    luma = np.array([.2126,.7152,.0722])
    after = before*gain
    after *= ((before@luma)/(after@luma))[:,None]
    after = np.rint(after)
    # Absorb the 8-bit rounding error in red, keeping luma within 0.107 of the original.
    after[:,0] += np.rint(((before-after)@luma)/luma[0])
    assert after.min()>=0 and after.max()<=255
    rgb[use] = after
    lod = level[use]
    for i in range(4):
        sel = lod==i
        old_y,new_y = before[sel]@luma,after[sel]@luma
        delta = abs(new_y-old_y)
        assert delta.max()<=.107 and abs(old_y.mean()-new_y.mean())<.05, (target,i,delta.max(),old_y.mean()-new_y.mean())
        r,g,b = after[sel].mean(0)
        print(target,i,len(delta),'RG GB',round(r/g,4),round(g/b,4),
              'Y mean, sigma before / after, max error',
              *(round(x,4) for x in (old_y.mean(),old_y.std(),new_y.mean(),new_y.std(),delta.max())))
    return rgb

def paint(target):
    a=dict(np.load(work/(target+'_samples.npz')))
    proj=dict(np.load(work/(target+'_proj.npz')))
    f=a['face']
    size=int(a['size'])
    pos,n,rest=(a[k] for k in ('xyz','n','rest'))
    x,y,z=rest.T
    ax=abs(x)
    level=a['level'][f]
    idx=np.array([mat(k) for k in a['mat']],np.uint8)[f]
    has=lambda *keys:np.isin(a['part'],keys)[f]
    starts=lambda k:np.char.startswith(a['part'],k)[f]
    detail=np.zeros_like(y)
    grime=np.zeros_like(y)
    if target=='body':
        # Continuous curves across the far triangles. Only the raised LOD0/1 vest has its own surface.
        far=(level>=2)&has('Barrel','Nape','ArmR','ArmL')
        idx[far&(idx==mat('Strap'))]=mat('Skin')
        idx[np.flatnonzero(far)[panels(rest[far],a['part'][f[far]])>0]]=mat('Strap')
        limb=has('LegR','LegL')
        # A wrist triangle can start at the palm even if its other two vertices are arm.
        arm=has('ArmR','ArmL','PalmR','PalmL')
        # Near cuffs have real geometry. The underlying forearm is unpainted skin.
        idx[(level<2)&arm&np.isin(idx,[mat('Green'),mat('Steel')])]=mat('Skin')
        # Back the elbow end only between cord turns, where the skin can meet the wrap.
        lining=(level<2)&arm&(y>782)&(y<925)
        idx[lining]=mat('Green')
        for area,cx,cz,lo,hi,angle,word in [(limb,135,-17,175,450,.27,'Fur'),(arm,267,119,725,943,.79,'Green')]:
            cut=(level>=(2 if word=='Green' else 1))&area
            idx[cut&np.isin(idx,[mat('Steel'),mat(word)])]=mat('Skin')
            theta=np.arctan2(ax-cx,z-cz)
            strip=cut&(y>lo+7*np.sin(theta*8))&(y<hi+4*np.sin(theta*5))
            idx[strip]=mat(word)
            plate=strip&(np.cos(theta-angle)>.83+.16*((y-(lo+hi)*.5)/((hi-lo)*.5))**2)
            idx[plate]=mat('Steel')
        # Toe nails lie on the curved toe skin, and fingernails come from the high sculpt.
        high=dict(np.load(work/'Detailed_relief.npz'))
        nails=high['v'][np.isin(high['part'],['Fingernail','NailsL','NailsR'])]
        near=np.flatnonzero(starts('Digit')|starts('Toes')|starts('Foot'))
        dist=cKDTree(nails).query(pos[near])[0]
        digit=starts('Digit')
        idx[near[dist<np.where(digit[near],4.1,7)]]=mat('Tooth')
        grime+=smooth((95-y)/75)*.26+starts('Digit')*.11
    elif target=='head':
        cap=has('Helmet')
        idx[(level>0)&cap&((y<1438)|(ax<17))]=mat('Iron')
        # Painted eyes and nose strap when the eye mesh drops out.
        low=(level>1)&has('Face')&(z>368)
        eyes=low&(((ax-48)/18)**2+((y-1367)/7)**2<1)
        idx[eyes]=mat('White')
        idx[eyes&(abs(ax-48)<6)]=mat('Dark')
        idx[low&(ax<15)&(y>1353)]=mat('Iron')
        # The coarsest helmet and horn roots share the head surface. Cut a level rim through the triangles.
        cap3=(level==3)&(y>=1410)&(z>124)
        idx[(level==3)&~cap3&(idx==mat('Steel'))]=mat('Skin')
        idx[cap3&((idx!=mat('Horn'))|(ax<132))]=mat('Steel')
        grime+=.19*smooth((y-1375)/55)
    source,weight=proj['color'],proj['weight']
    tone=np.array(list(colors.values()),'f')[idx]
    rng=np.random.default_rng(440)
    def noise(period):
        field=rng.normal(size=(92,92,92)).astype('f')
        return nd.map_coordinates(field,(pos/period).T,order=1,mode='grid-wrap')
    broad,medium,small=noise(37),noise(8),noise(2.6)
    grain=rng.normal(size=len(x)).astype('f')
    skin=idx==mat('Skin')
    metal=np.isin(idx,[mat('Steel'),mat('Iron'),mat('Brass'),mat('Mail')])
    for i,k in enumerate(names):
        ids=np.flatnonzero(idx==i)
        if not len(ids):continue
        samples=ids[(weight[ids]>.16)&(source[ids].max(1)<222)]
        if len(samples)<32 or k in ('Dark','Amber','White','Tooth'):continue
        # Treat outliers near a material boundary as hidden.
        ref=source[samples]
        mid=np.median(ref,axis=0)
        light=source[ids].mean(1)
        ratio=np.clip(light/(mid.mean()+1),.46,1.66)
        projected=source[ids]*np.clip(colors[k]/np.maximum(mid,12),.48,2)
        painted=projected*.41+tone[ids]*ratio[:,None]*.59
        trust=smooth(weight[ids]*6)*smooth((244-source[ids].max(1))/44)
        if k=='Skin':trust*=smooth((source[ids,0]-source[ids,2])/25)
        if k=='Green':trust*=smooth((source[ids,1]-source[ids,2])/13)
        seen=trust>.68
        hidden=trust<.99
        if seen.sum()>40 and hidden.any():
            tree=cKDTree(pos[ids[seen]][::4])
            dist,nn=tree.query(pos[ids[hidden]],workers=3)
            fade=.73*np.exp(-dist/18)
            tone[ids[hidden]]+=(painted[seen][::4][nn]-tone[ids[hidden]])*fade[:,None]
        tone[ids]+=(painted-tone[ids])*trust[:,None]
    lift=.11*broad+.094*medium+.115*small+.055*grain
    if skin.any():
        base=np.array([143,99,82] if target=='head' else [150,109,86])
        # Suppress the projected colour clouds while keeping pore-scale relief.
        tone[skin]=base*(.48+.52*tone[skin]/colors['Skin'])
        lift[skin]=(.055*broad+.063*medium+.075*small+.043*grain)[skin]
    if target=='head':
        flush=gauss(y,1312,34)*gauss(ax,0,61)*smooth((z-382)/22)+.4*gauss(y,1360,35)*smooth((ax-89)/20)
        tone[skin]+=flush[skin,None]*[11,-3.5,-2.5]
        grime+=.21*gauss(y,1369,14)*gauss(ax,49,28)*smooth((z-366)/25)
        roots=has('Horn')*smooth((y-1380)/92)+has('Tusk')*smooth((1293-y)/35)
        tone*=1-.36*roots[:,None]
        detail+=.08*np.sin(ax*1.6+z*.74+medium)*(idx==mat('Horn'))
    if target=='body':
        wrist=skin&((arm&(y<1040))|starts('Palm'))
        tone[wrist]=np.clip(tone[wrist,1:2]/109,.82,1.14)*[150,109,86]
        tone[digit&(idx==mat('Tooth'))]=[108,78,53]
        fur=np.isin(idx,[mat('Fur'),mat('Hide')])
        ang=np.arctan2(ax-np.where(y>700,267,135),z-np.where(y>700,110,-17))
        strand=np.sin(ang*117+y*.047+broad*3)+.8*np.sin(ang*278+medium+y*.12)
        detail+=fur*(.17*strand+.1*np.sin(y*.033))
        mail=idx==mat('Mail')
        row=(870-y)/33
        u=np.arctan2(x,-z)*11+np.floor(row)*.5
        v=(row%1)+.72*((u%1)-.5)**2
        detail+=mail*(.36*gauss(v,.87,.07)-.37*gauss(v,.99,.08))
        # Two cord turns on the tight cuffs, continuous even where the wrist is a painted region.
        band=(idx==mat('Green'))&~has('Apron')
        turn=np.minimum(abs(y-767-6*np.sin(ang)),abs(y-900-6*np.sin(ang)))
        idx[band&(turn<5)]=mat('Leather')
        tone[band&(turn<5)]=[59,38,25]
        cloth=idx==mat('Green')
        detail+=cloth*(.071*np.sin(y*2+small)+.085*np.sin(x*2+z*2+medium))
        detail+=np.isin(idx,[mat('Strap'),mat('Leather')])*.10*small
        # Broken, pale stitch line along the raised edge.
        panels0=np.load(work/'panels.npz')
        rim=panels0['ids'][panels0['rim'],2]
        mesh=np.load(work/'M440.npz')
        path=mesh['v'][rim]*1000
        points=(path[:,:1]+(path[:,1:]-path[:,:1])*np.linspace(0,1,16)[None,:,None]).reshape(-1,3)
        strap=np.flatnonzero(idx==mat('Strap'))
        dist=cKDTree(points).query(rest[strap])[0]
        detail[strap]+=.24*gauss(dist,5,3)+.51*gauss(dist,9,1.5)*(np.sin((x+y+z)[strap]*.64)>-.4)
    if target=='club':
        angle=np.arctan2(x,y)
        detail+=(idx==mat('Oak'))*(.13*np.sin(angle*74+z*.002+medium)+.1*np.sin(angle*177+broad))
        oak=idx==mat('Oak')
        tone[oak]=tone[oak].mean(1,keepdims=True)*[1.207,.944,.872]
        spikes=has('Spike','Cap')
        tone[spikes]=tone[spikes].mean(1,keepdims=True)*[1.02,1,.97]
        detail+=gauss(z,0,113)*.21
    bend=np.clip(a['bend'],-.36,.42)
    dark=np.clip(a['occ']*.46+bend*.55,0,.49)
    tone[skin]+=np.clip(dark[skin,None]*2,0,1)*[-8,-4,4]
    tone[skin]+=broad[skin,None]*[6,1.5,.5]
    dark[skin]*=.78
    detail+=lift-grime*skin-dark+.07
    detail+=metal*(.14*small-.35*bend)
    tone*=np.clip(1+detail[:,None],.32,1.74)
    steel=(idx==mat('Steel'))&(target=='head')
    if target=='head':
        shade=tone[steel].mean(1,keepdims=True)
        tone[steel]=(74+.27*(shade-100))*[.95,.99,1.05]
    tone=np.clip(tone,6,238)
    reduce_paint(target,level,idx,a,tone)
    if target=='head':
        tone[(level==3)&steel]=[62,65,68]
        tone[(level==3)&(idx==mat('Horn'))]=[155,130,92]
    pix=a['pixel']
    def fill(q):
        t=np.zeros((size*size,)+q.shape[1:],q.dtype)
        t[pix]=q
        return t.reshape((size,size)+q.shape[1:])
    valid=fill(np.ones(len(x),bool))
    ij=tuple(nd.distance_transform_edt(~valid,return_distances=False,return_indices=True))
    def save(name,t):
        Image.fromarray(np.clip(t[ij],0,255).astype('u1')).save(folder/(target+'_'+name+'.png'))
    if '--hue' in sys.argv:
        # Reconstruct the frozen atlas before grading, including all island gutters.
        asset = 'mm8_m440_club_astra.glb' if target=='club' else 'mm8_m440.glb'
        g = G('',work/'b2'/asset)
        image = next(im for im in g.j['images'] if im['name']==f'm440_{target}_color')
        buf = g.j['bufferViews'][image['bufferView']]
        off = buf['byteOffset']
        reference = Image.open(io.BytesIO(g.b[off:off+buf['byteLength']]))
        assert np.array_equal(np.asarray(reference),fill(tone.astype('u1'))[ij])
        save('color',fill(grade(target,tone,idx,level,rest)))
        return
    save('color',fill(tone))
    save('occlusion',fill((1-dark)*255))
    save('coverage',fill(np.clip(weight*255,0,255)))
    # Tangent-space transfer, adding only high frequencies to the sculpt's normal.
    height=fill((tone.mean(1)/127+detail*.47))[ij]
    dy,dx=np.gradient(nd.gaussian_filter(height,.62))
    q=a['normal']*.76+np.stack([-dx,dy],2).reshape(-1,2)[pix]*.61
    q[skin]*=.74
    q[steel]*=.39
    q[level>=2]=0
    norm=unit(np.c_[q,np.sqrt(np.clip(1-(q*q).sum(1),.22,1))])
    save('normal',fill(127.5+norm*127.5))
    spec=np.where(metal,52,5)
    rough=np.where(metal,202,241)+np.clip(8*small,-12,12)
    rough[level>=2]=np.where(metal[level>=2],206,241)
    spec[steel]=72
    rough[steel]=155
    save('orm',fill(np.c_[spec,rough,np.zeros(len(spec))]))
    if target=='body':
        assert not np.any((level<2)&arm&~lining&(idx==mat('Green')))
        mask=fill(np.array([255,0,0,0],'u1')*(idx==mat('Green'))[:,None])
        save('mask',mask)
        print('ramp coverage',np.mean(idx==mat('Green')))
    print(target,'skin mean',tone[skin].mean(0) if skin.any() else '-',flush=True)
for target in sys.argv[1:]:
    if target!='--hue':paint(target)
