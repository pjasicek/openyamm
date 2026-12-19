"""Keep the skin and fine locks of the head draw. Remove its false hood and make-up."""
from paint_detail import *
from raw_head import load

head=np.load(w/'head_uv.npz')
face,pos,inside=sample('head',4096)
labels=head['tags']
raw=np.asarray(load('base_color').convert('RGB'),'f')
lum=raw@Y
rgb=raw.copy()
def mask(*names):
    return np.isin(labels,names)[face]

def hair():
    # Unroll by guide number. Continue the same coordinate along the new tips.
    field=np.zeros((len(V),3),'f')
    for hand,grid in enumerate(np.load(w/'loft.npz')['grids']):
        ring=np.roll(np.array(sections['waves'][1-hand][9:]),1,axis=1)
        assert np.array_equal(grid[-1],ring[0,:13])
        for a,b in [(grid,0),(ring,len(grid)-1)]:
            i,j=np.indices(a.shape)
            field[a,0]=np.where(j>12,36-2*j,j)
            field[a,1]=b+i
            field[a,2]=np.minimum(1,np.minimum(abs(12-j),j))
    for tip in json.loads((w/'tips.json').read_text()):
        root=field[tip['rows'][0]].copy()
        for i,row in enumerate(tip['rows'][1:],1):
            field[row]=root
            field[row,1]+=i*.66
        field[tip['tip']]=root.mean(0)+[0,2.4,0]
    # Continue the root coordinate across the return into the forehead.
    from scipy.spatial import cKDTree
    guides=np.load(w/'loft.npz')['grids']
    root=guides[:,:,0].ravel()
    seam=np.setdiff1d(np.unique(T[G=='Hair']),guides)
    seam=seam[(V[seam,2]>1.46)&(V[seam,1]<.002)]
    near=cKDTree(V[root]).query(V[seam])[1]
    field[seam,1]=field[root[near],1]
    field[seam,0]=-.45
    m=mask('Hair')
    u,v,f=interp(head,face,pos,m,field).T
    # The return put green wool behind and between the locks. Reuse 06's straight strands
    # in those areas, keeping their lengthwise flow in the moving frame of the guides.
    art=np.asarray(Image.open(next((P/'references_hd').glob('06*'))).convert('RGB'),'f')
    l=art@Y
    sy=114+494+mirror(v*17,42)
    sx=285+122+mirror(19*u,28)+.28*(sy-608)
    def detail(img):
        return nd.map_coordinates(img,[sy,sx],order=1)
    fine=detail(l-nd.gaussian_filter(l,3))
    broad=detail(nd.gaussian_filter(l,3)-nd.gaussian_filter(l,21))
    r,g,b=raw[m].T
    valid=smooth((r-g-1)/8)*smooth((146-lum[m])/34)
    local=np.clip(lum[m]-44,-27,42)
    ridge=-np.cos(np.pi*u)*f
    gain=valid*(local*.94+fine*.14)+(1-valid)*(fine*1.35+.59*broad)+10.8*ridge
    # Each row of the loft crosses all the ridges. Sample along a single
    # uninterrupted sweep in 06 from part to temple without folding the strands.
    gain-=np.mean(gain)
    sy=580+v*5.35
    sx=np.interp(sy,[580,610,645,660],[396,406,423,422])+mirror(18.5*(u-3.1),29)
    strands=detail(l-nd.gaussian_filter(l,3.8))
    soft=detail(nd.gaussian_filter(l,3.8)-nd.gaussian_filter(l,14))
    swept=1.27*strands+.38*soft+11.6*ridge
    swept+=5*np.sin(v*.54)-38*np.exp(-(v/.10)**2)-7*np.exp(-(v/.63)**2)
    top=smooth((12.9-v)/2.3)*smooth((u+.42)/1.1)
    gain+=(swept-gain)*top
    value=74+np.clip(gain,-47,32)
    # Hue of the unlit lengths in 06. Match the installed exposure after grading.
    c=art[503:779,359:455].mean((0,1))
    color=tone(c,value)
    rgb[m]=color
    rgb[m]*=72.2/(rgb[m&inside]@Y).mean()
    print('hair',c,flush=True)

def face_grade():
    m=mask('Skin','Neck','Face')
    x,y,z=pos[m].T
    r,g,b=raw[m].T
    l=lum[m]
    face_skin=labels[face[m]]=='Face'
    # Exclude stray paint from the temples and collar. Recover soft cheek colour and pores.
    good=smooth((r-145)/46)*smooth((r-g-22)/29)*smooth((b-65)/30)
    good*=smooth((g-b-3)/12)
    nose=smooth((-y-98)/12)*smooth((15-abs(x))/6)*smooth((15-abs(z-1508))/6)
    eye=np.exp(-((abs(x)-29)/19)**4-((z-1547)/9)**2)
    mid=np.where(face_skin,161,157)
    texture=good*np.clip(l-mid,-14,12)
    value=169+texture-.21*nose*np.maximum(0,149-l)-18*eye
    # Retain the draw's eye sockets, upper lid, waterline and nostril shadow.
    lid=eye*smooth((1561-z)/7)
    value-=lid*np.clip(146-l,0,124)*.80
    value-=.42*nose*np.maximum(0,141-l)
    # Keep the reflected line above the cupid's bow in the skin range.
    value-=smooth((1500-z)/5)*smooth((z-1485)/4)*smooth((22-abs(x))/9)*np.clip(value-166,0,20)
    # Where the neck return changes to the false hood, use the actual chest swatch.
    c=blend(np.broadcast_to(np.array([221,158,116]),(len(x),3)),raw[m],.42*good)
    c=tone(c,value)
    c+=np.exp(-((abs(x)-39)/14)**2-((z-1527)/15)**2)[:,None]*[6,-3,-1]
    # Reduce the stray short dark stroke on the front neck and the bleed past the commissures.
    neck=(~face_skin)&(y<-27)&(z>1410)
    corner=np.exp(-((abs(x)-23)/4.2)**2-((z-1485)/2.8)**2)
    c[neck]=.13*c[neck]+.87*np.array([221,158,116])
    c=blend(c,np.array([222,158,116]),corner)
    flush=np.maximum(np.exp(-((abs(x)-39)/15)**2-((z-1528)/11)**2),
                     np.exp(-(x/9)**2-((z-1510)/7)**2)*smooth((-y-98)/10))
    c+=flush[:,None]*[3.4,-2.4,-1.]
    rgb[m]=c
    for part in ('Face','Skin','Neck'):
        pick=mask(part)
        rgb[pick]*=np.array([221,158,116])/(rgb[inside&pick].mean(0))
    # Keep the same mean luma while restoring the chroma lost in the shaded face.
    c=rgb[m]
    rgb[m]=c+.052*(c-(c@Y)[:,None])*(face_skin*smooth((z-1450)/30))[:,None]
    # Keep the natural transition at the red of the lips and soften the rim.
    m=mask('Lip')
    x,y,z=pos[m].T
    lip_l=lum[m]
    bottom=smooth((1485-z)/3)
    l=115+(.55-.43*bottom)*np.clip(lip_l-87,-64,74)
    l+=bottom*(31*np.exp(-(x/9.3)**2-((z-1480.9)/2.3)**2)-7)
    c=blend(tone(np.array([190.,106,85]),l),tone(raw[m],l),np.full(len(x),.22))
    c*=1-.18*np.exp(-((z-1485+.7*(x/10)**2)/.88)**2)[:,None]
    rgb[m]=blend(c,np.array([226,159,116]),smooth((abs(x)-15)/7))
    m=mask('Brow')
    x,y,z=pos[m].T
    inner=smooth((21-abs(x))/8)
    l=45+.24*np.clip(lum[m]-45,-40,95)+13*smooth((abs(x)-36)/10)
    stroke=z-1558-.12*abs(x)-.85*inner*(abs(x)-16)
    l+=inner*65+np.sin(5.3*stroke+.4*np.sin(abs(x)))*(13+inner*21)
    rgb[m]=tone(np.array([80,49,35]),l)
    def under_lid(x,z):
        edge=np.interp(abs(x),[15.4,18,20,23,26,29,32,35,38,41,43,44.9],
                       [1544.5,1547.4,1549,1550.4,1551.1,1551.4,1551.4,1551,1550,1548.6,1547.2,1546.3])
        depth=edge-z
        line=smooth((.53+.67*smooth((abs(x)-29)/13)-depth)/.67)
        return (1-.43*smooth((3.1-depth)/2.7))*(1-.71*line)
    m=mask('Eye')
    x,y,z=pos[m].T
    l=172+np.clip((lum[m]-140)*.09,-13,8)-19*smooth((abs(abs(x)-29)-8)/6)
    rgb[m]=tone(np.array([191,181,165]),l*under_lid(x,z))
    m=mask('Limbus','Iris','Pupil','Lash')
    x,y,z=pos[m].T
    part=labels[face[m]]
    value=70+.40*np.clip(lum[m]-63,-38,55)+np.clip(1548-z,-3,4)*4
    c=tone(np.array([66,77,57]),value*.91)
    c[part=='Limbus']=[37,39,23]
    c[part=='Pupil']=[18,13,10]
    c*=under_lid(x,z)[:,None]
    c[part=='Lash']=[21,14,12]
    glint=smooth((1.22-np.hypot(x-29.21*np.sign(x)+1.15,z-1548.62))/.52)*(part!='Lash')
    rgb[m]=blend(c,np.array([255,244,218]),glint)

def maps():
    f,p,valid=sample('head',1024)
    code=np.select([np.isin(labels,['Hair','Brow','Lash']),labels=='Lip',
                    np.isin(labels,['Eye','Iris','Limbus','Pupil'])],[2,7,6],1)[f].astype('uint8')
    covered=gutter_fill.coverage(gutter_fill.uv_triangles(w/'head.glb'),1024,1024)
    Image.fromarray(code*covered).save(tex/'dru1_head_material_classes.png')
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024)),'f')/255
    rough=classes.roughness_map(code,rough,1)
    spec=np.select([code==2,code==6,code==7],[.13,.31,.32],.25)
    rough[code==2]=.79
    rough[code==6]=.49
    rough[code==7]=.6
    pixels(255*np.stack((spec,rough,np.zeros_like(spec)),axis=-1)).save(tex/'dru1_head_orm.png')
    normal=load('normal').convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    print('raw head normal correlation',correlation)
    assert abs(correlation)>.15
    n=np.asarray(normal.resize((1024,1024)),'f')/127.5-1
    if correlation<0:n[:,:,1]*=-1
    n[:,:,:2]*=np.select([code==2,code==6],[.14,0],.085)[:,:,None]
    top=(labels[f]=='Hair')&(p[:,:,2]>1520)
    n[top,:2]=0
    n[:,:,2]=np.maximum(n[:,:,2],.6)
    pixels(127.5+127.5*unit(n)).save(tex/'dru1_head_normal.png')
    # Antialias thin lids and brows together with surrounding skin. The 4K
    # coverage pass has already extended colour through the empty gutter texels.
    im=np.asarray(pixels(rgb).resize((1024,1024),Image.Resampling.LANCZOS))
    Image.fromarray(gutter_fill.pad(im,valid)).save(tex/'dru1_head_basecolor.png')

if __name__=='__main__':
    hair()
    face_grade()
    maps()
