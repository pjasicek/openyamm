"""Project the four painted turnarounds in bind space. Retain the cut and weight of the actual garment."""
from bake import samples,Tree,outer_robe
from paint_views import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import sys
maps=P/'work/maps'
def smooth(x):
    t=x.clip(0,1)
    return t*t*(3-2*t)
def gauss(x,c,r):return np.exp(-((x-c)/r)**2)
def paint_tiles():
    out=[]
    for key,angles in views.items():
        im=Image.open(paint/(key+'.png')).convert('RGB')
        im=np.asarray(im.resize((768,768) if key=='wood' else (1536,1536),Image.Resampling.LANCZOS),dtype='f4')
        for i,(group,at,size,az) in enumerate(angles):
            tile=im[:,192*i:192*(i+1)] if key=='wood' else im[i//2*768:i//2*768+768,i%2*768:i%2*768+768]
            src,depth=camera(group,at,size,az)
            z=nd.grey_closing(depth,size=(3,3))
            a=np.deg2rad(az)
            rgb=tile.copy()
            bg=(rgb[:,:,2]>rgb[:,:,0]+9)&(rgb[:,:,2]>rgb[:,:,1]+4)
            # Guard a one-pixel silhouette drift from the paint-over.
            if 'Collar' in group:bg&=abs(rgb[:,:,0]-71)<22
            good=nd.distance_transform_edt(~bg)
            out.append((key,i,group,np.array(at),size,np.array([np.sin(a),-np.cos(a),0]),
                        np.array([np.cos(a),np.sin(a),0]),z,rgb,smooth((good-1)/5)))
    return out
def projection(k,p,n,tiles):
    c=np.zeros_like(p)
    wt=np.zeros(len(p))
    for key,i,group,at,size,d,right,depth,tile,valid in tiles:
        label=k
        m=p
        gn=n
        if k.startswith('L_') and k.endswith(('Boot','Palm')):
            label='R_'+k[2:]
            m=p*[-1,1,1];gn=n*[-1,1,1]
        if label not in group:continue
        if key=='head' and i in (1,2):
            flip=np.where(p[:,0]>0,-1.,1.)
            m=p.copy();gn=n.copy()
            m[:,0]*=flip;gn[:,0]*=flip
        u=m-at
        x=(u@right)*(768/size)+tile.shape[1]/2-.5
        y=-u[:,2]*(768/size)+383.5
        a=np.rint(x).astype(int).clip(0,tile.shape[1]-1)
        b=np.rint(y).astype(int).clip(0,767)
        off=abs(-u@d-depth[b,a]*1000)
        w=smooth((gn@d-.04)/.96)**2*smooth(1-off/6)*valid[b,a]
        w*=(x>=0)&(x<tile.shape[1])&(y>=0)&(y<768)
        if key=='head' and i==0:w*=1+3*smooth((60-abs(p[:,0]))/18)
        if key=='head' and i==1:w*=smooth((abs(p[:,0])-20)/34)
        for channel in range(3):
            c[:,channel]+=w*nd.map_coordinates(tile[:,:,channel],[y,x],order=1,mode='nearest')
        wt+=w
    return c/np.maximum(wt[:,None],1e-10),smooth(wt/.13)
def swatch(p,n,tile,scale):
    w=n**4
    w/=w.sum(1,keepdims=True).clip(.0001)
    out=np.zeros(len(p))
    for axis,(j,h) in enumerate([(1,2),(0,2),(0,1)]):
        out+=w[:,axis]*nd.map_coordinates(tile,[p[:,h]*scale,p[:,j]*scale],mode='reflect',order=1)
    return out
def pad(im,take,size):
    dest=np.zeros((size*size,im.shape[1]),'f4')
    dest[take]=im
    uv=np.ones(size*size,bool);uv[take]=False
    near=nd.distance_transform_edt(uv.reshape(size,size),return_indices=True,return_distances=False)
    return dest.reshape(size,size,-1)[tuple(near)]
def save(im,path):
    assert np.isfinite(im).all(),path
    Image.fromarray(np.rint(im).clip(0,255).astype('uint8')).save(path,compress_level=2)
def short_hair(p):
    # Shared paint over the cropped shell and underlying scalp, including the sideburn.
    x,y,z=p.T
    arc=np.arctan2(abs(x),-y-16)*14/np.pi
    hairs=np.sin(arc*113+.34*z)+.61*np.cos(arc*211+.25*z)+.52*np.sin(arc*83+.23*z)
    line=np.interp(arc,[0,3.8,4.35,4.9,5.25,5.85,6.45,7,8,9,10,12,14],
                      [1694,1685,1654,1636,1630,1633,1630,1623,1604,1586,1571,1566,1565])
    line-=35*gauss(arc,5.55,.47)
    ear=smooth((abs(x)-86)/6)*smooth((1638-z)/14)*smooth((y+44)/16)
    mix=smooth((z-line+10+3.1*hairs+noise(p)[:,0]*3)/24)*(1-ear)
    return mix,hairs

def transfer_head(data,idx,w,rgb,normal,mat):
    # Sample the first visible surface of the detailed head along the local outward
    # direction. This keeps coarse triangles poking through the crop the same colour.
    from touchup import adjusted
    import textured
    high=np.load(P/'work/frozen/Head.npz')
    keep=high['lab']!='Cap'
    tri=high['original'][high['f'][keep]]
    tree=Tree(adjusted()*.001,tri)
    use=np.flatnonzero(np.isin(data['lab'][idx],high['lab'][keep]))
    p=np.einsum('ij,ijk->ik',w[use],data['v'][data['f'][idx[use]]])
    x,y,z=p.T
    direction=p-[0,-.021,0]
    direction[:,2]=0
    direction=unit(direction)
    front=smooth((-y-.044)/.043)*smooth((.083-abs(x))/.026)
    direction=unit(direction*(1-front[:,None])+[0,-1,0]*front[:,None])
    origin=p+.23*direction
    t,hit,_=tree.ray(origin,-direction,.33)
    ok=np.isfinite(t)
    point=origin[ok]-t[ok,None]*direction[ok]
    assert np.all(point[y[ok]>.02,1]>-.021) and np.all(point[y[ok]<-.08,1]<-.021)
    _,face,_,bc,_=tree.near(point)
    uv=np.einsum('ij,ijk->ik',bc,high['uv'][keep][face])
    base=np.array(Image.open(maps/'Head_basecolor.png'))
    dst=use[ok]
    rgb[dst]=textured.sample(base,uv)*255
    tags=high['lab'][keep][face]
    mat[dst]=np.where(np.char.endswith(tags,'Eye'),6,np.where(tags=='Crop',2,1))
    normal[dst,:2]*=.20
    print('Visible head transfer',len(dst),'of',len(use),'texels, rear eye hits',
          np.count_nonzero((y[ok]>0)&(mat[dst]==6)),flush=True)
    assert not np.any((y[ok]>0)&(mat[dst]==6))

def compose(key,tiles):
    data=dict(np.load(P/f'work/frozen/{key}.npz'))
    v,f=data['v']*1000,data['f']
    size=int(data['size'])
    take,idx,w=samples(data)
    detail=np.load(P/f'work/{key}_bake.npz')
    ao,cav=detail['surface'].reshape(-1,2)[take].T
    normal=detail['normal'].reshape(-1,3)[take]
    norm=detail['n']
    rgb=np.zeros((len(idx),3),'f4')
    mat=np.zeros(len(idx),'u1')
    region=np.zeros(len(idx),'f4')
    weight=np.zeros(len(idx),'f4')
    rows=data['lab'][idx]
    for label in np.unique(rows):
        k='Club' if key=='Club' else label
        _,verts,tri,cs,_=next(x for x in parts if x[0]==k)
        verts=np.array(verts);tri=np.array(tri)
        tree=Tree(verts*.001,tri)
        # Exact material boundaries from the high-budget triangles, including both sides of each turned hem.
        edge=np.unique(np.sort(np.concatenate([t[:,[a,b]] for t in (tri[np.array(cs)=='Gold'],)
                                          for a,b in [(0,1),(1,2),(2,0)]]),axis=1),axis=0,return_counts=True)
        if len(edge[0]):
            ends=verts[edge[0][edge[1]==1]]
            if len(ends):border=cKDTree(np.concatenate([ends[:,0]+(ends[:,1]-ends[:,0])*t for t in np.arange(0,1,.017)]))
        pick=np.flatnonzero(rows==label)
        for begin in range(0,len(pick),125000):
            j=pick[begin:begin+125000]
            fi=f[idx[j]]
            p=np.einsum('ij,ijk->ik',w[j],v[fi])
            n=unit(np.einsum('ij,ijk->ik',w[j],norm[fi]))
            probe=p*.001
            outer=None
            if k=='Robe' and key.startswith('Far'):
                outer=outer_robe(data,fi,w[j],probe)
            _,ids,nearest,bc,nn=tree.near(probe)
            if key.startswith('Far') or key=='Club':
                p=nearest*1000;n=unit(nn)
            else:ids=data['ids'][idx[j]]-np.where(labels==k)[0][0]
            m=np.array(cs)[ids]
            if outer is not None:
                assert not np.any(m[outer]=='Lining')
                # The last return can become visible under the hem when the
                # skirt swings. Carry the edging round it on each reduced mesh.
                robe=data['original'][f[data['lab']=='Robe']]
                step=18 if key=='Far1' else 12
                rings=np.arange(0,15,2) if step==18 else np.array([0,3,5,8,10,13])
                row=rings[(data['original'][fi]-robe.min())//step]
                h=(row*w[j]).sum(1)
                rim=(h>=7)&(row.min(1)<=10)
                m[rim]='Gold'
            c=np.array([palette[t]*255 for t in np.unique(m)])[np.unique(m,return_inverse=True)[1]]
            src,a=projection(k,p,n,tiles)
            weight[j]=a
            x,y,z=p.T
            lum=src@[.27,.55,.18]
            r,g,b=src.T
            mt=np.full(len(j),8)
            def blend(strength,painted):
                t=np.broadcast_to(strength,(len(j),))[:,None]
                c[:]=c*(1-t)+painted*t
            if k in ['Doublet','Robe','Binding','Collar']:
                raw=swatch(p,n,fibers[0],1.28)
                tunic=m=='Tunic'
                region[j]=tunic
                wear=gauss(z,1040,139)*(gauss(y,-260,140)+gauss(abs(x),366,55))
                tint=(.98+.10*wear+.15*raw+.58*a*(lum/81-1).clip(-.57,.79))
                fleck=smooth((-raw-.72)/1.5)
                c[tunic]=([69,121,73]+fleck[tunic,None]*[-16,-12,6])*tint[tunic,None]
                trim=m=='Gold'
                if trim.any():
                    d=border.query(p[trim])[0] if k!='Binding' else abs(z[trim]-1434)
                    braid=swatch(p[trim],n[trim],fibers[1],1.45)
                    strand=.94+.15*braid-.37*gauss(d,1.3,1.9)+.22*gauss(d,4.2,1.15)
                    strand+=.25*a[trim]*(lum[trim]/127-1).clip(-.48,.5)
                    c[trim]=[166,100,43]*strand[:,None]
                c*=1-.16*gauss(z,292,34)[:,None]
                if k=='Collar':c*=(1+.09*raw[:,None])
            elif k=='Club':
                grainwood=1+.56*a*((lum-94)/94).clip(-.47,.53)
                grainwood+=.053*np.sin(5.3*x+3.1*y+.07*z)+.045*noise(p)[:,0]
                c[:]=[158,88,45]*grainwood[:,None]
                mt[:]=10
            elif k in ['Face','R_Palm','L_Palm']:
                mt[:]=1
                face=k=='Face'
                # Limit the shadows in the original paint, especially under
                # the cap, brows and jaw. Retain the painted lips and pores.
                good=smooth((r-b-9)/20)*smooth((r-73)/46)
                if face:
                    # Diffuse warmth follows the cheekbone into the ear. Keep highlight
                    # headroom in the red channel, including on the bridge of the nose.
                    cheek=gauss(z,1580+.39*(abs(x)-45),22)*gauss(abs(x),50,34)*smooth((-y-21)/53)
                    nose=gauss(z,1585,16)*smooth((-y-124)/12)
                    flush=cheek+.88*nose+.95*(m=='Ear')
                    local=(src-[196,142,116]).clip(-54,42)
                    c[:]=[224,163,120]+.44*(a*good)[:,None]*local
                    # Keep shadowed skin on the same colour scale as the palms.
                    c[:,1:]=.48*c[:,1:]+.52*c[:,:1]*[.723,.544]
                    neck=smooth((1562-z)/45)
                    ear=smooth((abs(x)-78)/12)
                    c+=[4,1,-3]+np.maximum(neck,ear)[:,None]*[7,-3,1]
                    c+=flush[:,None]*[4,-5,-1]
                    lips=gauss(z,1555,7)*smooth((27-abs(x))/9)*smooth((-y-111)/10)
                    nostril=gauss(z,1580,4)*gauss(abs(x),10,6)*smooth((-y-127)/8)
                    blend(lips*.69,np.array([205,116,107]))
                    crease=gauss(z,1555,1.7)*smooth((26-abs(x))/8)*smooth((-y-111)/10)
                    c*=1-(.48*crease+.18*nostril)[:,None]
                    # Subtle capillaries and occasional darker flecks in millimetre space.
                    pores=noise(p*.64)
                    field=noise(p*.047)+.14*noise(p*.23)
                    veins=gauss(field,0,.057)*smooth((noise(p*.078)-.04)/.5)
                    c+=veins*([-13,-3,0]+flush[:,None]*[14,-7,-8])
                    c+=pores*5.2+noise(p*.27)*3-smooth((-pores-.88)/.71)*[11,16,15]
                    jaw=gauss(z,1521+.38*abs(x),32)*smooth((-y-38)/64)
                    shave=jaw+gauss(z,1566,6)*smooth((28-abs(x))/11)*smooth((-y-112)/14)
                    stubble=smooth((noise(p*.93)-.54)/.54)
                    c+=shave[:,None]*(1-lips[:,None])*([-12,-7,-2]-stubble*[32,28,25])
                    lid=gauss(z,1628.6,1.35)*gauss(abs(x),33,13)*smooth((-y-111)/6)
                    c*=1-.15*lid[:,None]
                else:
                    # Restrict projected contrast to fine skin variation so
                    # the thumb, finger webs and palm share one complexion.
                    c[:]=[231,171,131]+(.32*a*good*(lum-149).clip(-46,53))[:,None]
                    c+=gauss(z,803,16)[:,None]*[9,-11,-7]
                    nail=m=='Nail'
                    mt[nail]=4
                    blend(nail*.67,np.array([255,213,193]))
                c+=noise(p)*[6,6,5]+noise(p*.30)*[3,4,4]
                if not face:
                    c+=noise(p*.12)*[2,3,3]
            elif k.endswith('Eye'):
                mt[:]=6
                center=(verts.max(0)+verts.min(0))/2
                dx=x-center[0];dz=z-center[2]
                rad=np.hypot(dx,dz)
                ang=np.arctan2(dx,dz)
                c[:]=[187,170,149]
                iris=np.array([78,97,83])*(1+.11*np.sin(ang*32+rad*2)+.17*np.cos(ang*21)+.21*gauss(rad,4,1.1))[:,None]
                iris*=1-.5*gauss(rad,6.1,.85)[:,None]
                blend(smooth((7.1-rad)/1.0),iris)
                blend(smooth((3.45-rad)/.72),np.array([32,23,19]))
                c*=1-.29*smooth((dz-1.6)/4)[:,None]
                blend(gauss(dx,-2.3,.79)*gauss(dz,1.5,.79),np.array([255,254,239]))
            elif k in ['Crop','Cap','RBrow','LBrow']:
                hair=k!='Cap'
                mt[:]=2 if hair else 8
                if k.endswith('Brow'):
                    c[:]=[143,98,68]
                    c+=np.sin(x*3+z*.8)[:,None]*19
                elif hair:
                    c[:]=[248,188,140]
                else:
                    blend(a*smooth((143-lum)/40)*.78,src*1.43)
                    c*=(1+.089*swatch(p,n,fibers[3],2.2))[:,None]
            else:
                if k in ['Stud','Buckle']:mt[:]=9
                blend(a*.86,src*1.17)
                c*=(1+.104*swatch(p,n,fibers[2],2.2))[:,None]
                if k.endswith('Boot'):
                    fold=.38*a*((lum-92)/90).clip(-.84,.36)+.075*swatch(p,n,fibers[2],2.2)
                    c[:]=[92,44,28]*(1+fold[:,None])
                    c[m=='Sole']*=.57
                if k in ('Belt','Tail'):
                    leather=swatch(p,n,fibers[2],2.2)
                    c[:]=[91,88,84]*(1+.13*leather+.12*a*((lum-70)/70).clip(-.46,.46))[:,None]
            if k in ('Face','Crop'):
                coat,strokes=short_hair(p)
                tone=1+.064*strokes+.12*noise(p)[:,0]+.032*np.cos(z*.84+x+y)
                if k=='Crop':
                    # The rolled-under edge catches less light at the nape.
                    tone+=.25*a*((lum-73)/73).clip(-.54,.6)+.33*smooth((-n[:,2]-.1)/.72)
                blend(coat,np.array([127,99,79])*tone[:,None])
                mt[coat>.5]=2
            shade=(.56+.44*ao[j])*(1+.23*cav[j])
            if k.endswith('Eye'):shade=.46+.54*shade
            if k=='Face':shade=.93+.07*shade
            if k=='Crop':shade=.86+.14*shade
            if k.endswith('Palm'):
                shade=.86+.14*shade
                normal[j,:2]*=.30
            if k=='Club':shade=.61+.39*shade
            rgb[j]=c*shade[:,None]
            mat[j]=mt
    if key.startswith('Far'):
        transfer_head(data,idx,w,rgb,normal,mat)
    assert mat.min()>0
    basecolor=pad(rgb,take,size)
    # Derive fine thread and pore normals after the tangent-space sculpt projection.
    grey=basecolor.mean(2)
    height=grey-nd.gaussian_filter(grey,2)
    dy,dx=np.gradient(height)
    normal[:,:2]*=.74
    normal[:,:2]-=.005*np.c_[dx.ravel()[take],dy.ravel()[take]].clip(-36,36)
    normal=unit(normal)
    spec=np.choose(mat,[0,.82,.86,.81,.62,.56,.25,.58,.94,.46,.78,.85])
    classes=np.zeros(size*size,'u1');classes[take]=mat
    save(classes.reshape(size,size),maps/f'{key}_material_classes.png')
    bump=pad(normal*127+128,take,size)
    if key=='Head' or key.startswith('Far'):
        # Freeze the approved texels, including hairline and normal-filter bleed.
        from parts import Glb
        import textured
        old=Glb(P/'work/beforeB3/mm6_mer1.glb')
        old.j=old.d
        skin=(mat==1)&np.isin(rows,['Face','Crop'])
        mask=pad(skin[:,None],take,size)[:,:,0].astype(bool)
        for channel,pixels in [('basecolor',basecolor),('normal',bump)]:
            i=next(i for i,im in enumerate(old.d['images']) if im['name']==key+'_'+channel)
            pixels[~mask]=textured.image(old,i)[~mask]
    save(basecolor,maps/f'{key}_basecolor.png')
    save(bump,maps/f'{key}_normal.png')
    save(pad(np.c_[ao,spec,np.zeros_like(ao)]*255,take,size),maps/f'{key}_orm.png')
    if region.any():
        save(pad(np.c_[region,np.zeros((len(region),2))]*255,take,size),maps/f'{key}_mask.png')
    tw=np.zeros(size*size,'u1');tw[take]=weight*255
    save(tw.reshape(size,size),P/f'work/tmp/{key}_weight.png')
    print(key,len(take),len(take)/size**2,weight.mean(),flush=True)
rng=np.random.default_rng(42)
grain=rng.normal(size=(121,137,123)).astype('f4')
def noise(p):return nd.map_coordinates(grain,p.T*1.3,order=1,mode='wrap')[:,None]
if __name__=='__main__':
    fibers=[]
    for j in range(4):
        tile=np.array(Image.open(paint/'fibers.png').convert('L').resize((1200,1200)),float)
        tile=tile[j//2*600+8:j//2*600+592,j%2*600+8:j%2*600+592]
        fibers.append(((tile-tile.mean())/tile.std()).clip(-2.1,2.1))
    tiles=paint_tiles()
    for key in sys.argv[1:]:compose(key,tiles)
