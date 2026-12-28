"""Grade the projected paintings, add local wear, creases, thread and baked detail."""
from project import *
import json
maps=W/'maps'
maps.mkdir(exist_ok=True)
sys.path.insert(0,str(C/'claude_shared'))
from tier_textures import srgb_to_linear
rng=np.random.default_rng(470)
def save(stem,own,fields):
    # Refill all gutters from the closest actual surface texel, including masks.
    near=nd.distance_transform_edt(~own,return_distances=False,return_indices=True)
    for name,val in fields.items():
        assert np.isfinite(val).all(),name
        g=np.zeros(own.shape+(val.shape[-1],),'u1')
        g[own]=np.rint(val).clip(0,255)
        im=Image.fromarray(g[tuple(near)])
        if name in ('orm','normal') and im.width>1024: im=im.resize((1024,1024),Image.Resampling.LANCZOS)
        im.save(maps/f'{stem}_{name}.png',compress_level=4)
def ramp(t):
    # Linear sRGB with denser allocation of the 16 knots at the dark end through the input range.
    lo,hi={'a':([50,39,29],[252,227,189]),'b':([10,8,11],[87,78,79]),'c':([45,17,8],[255,146,69])}[t]
    values=np.linspace(0,.71,16)**.50
    col=lo+values[:,None]*(np.array(hi)-lo)/np.sqrt(.71)
    return dict(range=[0,.71],colors=srgb_to_linear(col/255).round(6).tolist())
def g(x,s):return np.exp(-np.square(x/s))
def eye_colour(x,y):
    # Keep the orange transition inside the original slit.
    up=y-1589.1-.385*(x-31.7)
    r=np.hypot((x-31.7)/16.5,up/5.85)
    bright=ss(1.09,.68,r)
    core=ss(.94,.40,r)
    lid=ss(3.9,5.75,up)
    colour=np.stack([127+128*bright,19+94*bright+94*core,3+34*core],-1)
    return r,colour*(1-.82*lid[:,None]),colour*(1-lid[:,None])
def thread_path(ax,y,z,idx):
    h=y[idx]
    a=ax[idx]
    path=np.interp(h,[95,205,280,362,432,484,522,549,643,735,823,877,916,961,985],
                     [171,161,152,126,116,105,124,120,84,64,60,81,104,126,137])
    dist=abs(a-path)
    dist=np.minimum(dist,abs(h-762-1.02*a)+np.maximum(0,a-61))
    fade=ss(106,234,h)*ss(983,953,h)*ss(5,32,z[idx])
    weight=fade*(.90*g(dist,1.6+1.46*ss(135,490,h))+.36*g(dist,8))
    return h,a,path,fade,weight

def heel_material(mat,fid,y,z):
    ankle=(y<131)&anatomy[fid]
    heel_edge=np.maximum(y-94,17+.16*y-z)
    mat[ankle]=np.where(heel_edge[ankle]>0,'Leather','Bone')
    return ankle,heel_edge

def compose(stem,N):
    r=raster.load(stem,N)
    own=r['part']>=0
    fid=r['part'][own]
    mat=mats[fid].copy()
    xyz=r['pos'][own]*1000
    x,z,y=xyz.T
    z=-z
    ax=abs(x)
    n=r['nor'][own]
    hp=np.load(O/(stem+'.npz'))
    paint=hp['tex']
    value=paint@np.array([.299,.587,.114],'f4')
    detail=hp['detail'].clip(-65,65)
    fine=rng.normal(size=len(x)).astype('f4')
    def weather(scale):
        noise=rng.normal(size=(64,64,64)).astype('f4')
        return nd.map_coordinates(noise,xyz.T/scale,mode='grid-wrap',order=1)
    mottled=weather(35)*9+weather(14)*7+weather(5)*6+weather(1.6)*5
    ao=A(Image.open(W/f'{stem}_ao.png').convert('L'),dtype='f4')/255
    cavity=(ao-nd.gaussian_filter(ao,3))[own].clip(-.27,.23)
    ao=ao[own]
    relief=A(Image.open(W/f'{stem}_normal.png').convert('RGB').resize((N,N),Image.Resampling.LANCZOS),dtype='f4')/127.5-1
    relief=relief[own]
    relief[relief[:,2]<.28]=[0,0,1]
    relief[:,:2]*=.74
    col=np.zeros_like(paint)
    orm=np.zeros_like(col)
    orm[:,:2]=[22,214]
    emission=np.zeros_like(col)
    mask=np.zeros((len(col),4),'u1')
    ankle,heel_edge=heel_material(mat,fid,y,z)
    skin=np.isin(mat,['Bone','Ear'])
    eye=mat=='Eye'
    hair=mat=='Crest'
    mask[hair,0]=255
    def fill(k,base,val):
        col[k]=A(base)+val[k,None]
    # Retain the painted veins and modelled creases across the neck boundary.
    zone=ss(1420,1480,y)
    shade=(value-(180-19*zone)).clip(-76,42)*.74+detail*.32+mottled*.60+fine*4.8
    shade-=ss(30,8,y)*29+ss(155,226,z)*ss(100,50,y)*16
    elbow=g(y-1164,59)*ss(204,293,ax)
    shade+=elbow*(-2-.29*shade)
    shade-=ss(865,760,y)*ss(285,334,ax)*17
    # Match the two atlases across the neck.
    neck=ss(1350,1440,y)*ss(1510,1448,y)
    shade=(1-neck*.78)*shade+neck*(mottled*.65+detail*.17+fine*3)
    front=ss(10,65,z)
    shade-=front*(g(y-1232-ax*.12,21)*ss(156,96,ax)*21+g(y-1364+ax*.09,13)*17)
    shade-=g(ax-159,29)*g(y-1253,58)*30+neck*10
    shade-=ss(305,273,ax)*ss(815,882,y)*ss(975,928,y)*9
    fill(skin,[203,193,174],shade)
    vein_tint=ss(3,19,paint[:,2]-paint[:,0]+8)
    col[skin]+=vein_tint[skin,None]*[-16,-7,7]
    col[skin]+=ss(-10,-54,shade[skin,None])*[-1,0,6]
    # Along the inside of the arm the strokes branch away from the brachial vein.
    dist=ax-(212+.74*(1320-y)+4*np.sin(y*.084)+2*np.sin(.29*y))
    vein=(g(dist,1.3)+.6*g(dist+np.maximum(1286-y,0)*.35,1))*ss(1130,1190,y)*ss(1360,1300,y)
    col[skin]+=vein[skin,None]*[-39,-17,-3]
    eye_dist=np.hypot((ax-32)/24,(y-1589-.34*(ax-32))/15)
    soc=ss(1.44,.68,eye_dist)*ss(67,94,z)*skin
    col=col*(1-soc[:,None]*.69)+soc[:,None]*[4,4,7]
    lid=g(y-1595-.375*(ax-32),1.2)*ss(18,13,abs(ax-32))*ss(93,110,z)*skin
    col*=1-lid[:,None]*.81
    hole=np.hypot(ax/(13-.38*(y-1552).clip(-12,12)),(y-1552)/13.2)
    nasal=(hole<1.38)&(z>98)&anatomy[fid]
    shadow=(mat=='Hollow')&~nasal
    fill(shadow,[49,27,25],(detail*.24+fine*3))
    pal=ss(1.05,.78,hole)*(1-.73*g(ax,1.35))
    col[nasal]=[188,178,156]+(mottled[nasal]*.55+fine[nasal]*4)[:,None]-pal[nasal,None]*[168,162,143]
    # Clean edge around the irregular tooth beds.
    tooth=mat=='Ivory'
    stain=g(y-1508,13)*27+detail*.48+mottled*.48+fine*3
    fill(tooth,[180,159,118],stain)
    leather=np.isin(mat,['Leather','Strap'])
    # Erase the light fragments projected from the open palm and foot cutouts.
    oil=weather(39)+.38*weather(17)
    neutral=(paint[:,0]-paint[:,2]<21)&(value>93)
    dye=np.where(neutral,56+15*oil,value)
    grain=.37*detail+4*fine+.57*mottled
    wear=1.17*(dye-62).clip(-38,53)+grain+19*np.tanh(1.95*oil)
    # Continue the same grain across the two occluded inner thighs and over the heel.
    overpaint=np.maximum(ss(71,28,ax)*g(y-770,105),ss(148,90,y))
    wear=wear*(1-overpaint)+(fine*5+mottled*.87+14*oil-18)*overpaint
    wear-=g(ax,29)*g(y-783,76)*17
    wear+=ss(3,0,abs(heel_edge))*ankle*6
    wear+=ss(7,0,abs(y-(1091+np.minimum(1,ax/69)*181-118*np.minimum(1,ax/165)**4)))*anatomy[fid]*20
    wear=np.clip(wear,-44,74)
    fill(leather,[94,67,44],wear)
    col[leather,0]+=wear[leather]*.13
    col[leather,2]-=wear[leather]*.29
    # A continuous V with a narrowing gold stitch across the knee to the ankle.
    suit=leather&anatomy[fid]
    idx=np.flatnonzero(suit&(y>91)&(y<985)&(z>5))
    h,a,path,fade,weight=thread_path(ax,y,z,idx)
    ochre=g(a-path-19-6*np.sin(h*.038),10)*fade*.33
    gold=A([203,151,73])+grain[idx,None]
    col[idx]+=np.minimum(1,weight+ochre)[:,None]*(gold-col[idx])
    cuff=np.char.endswith(tag[fid],'Cuff')
    col[cuff]=[48,32,23]+(ss(934,1134,y[cuff])*26+wear[cuff]*.50)[:,None]
    orm[leather,:2]=[36,200]
    # A thin raised thread. A periodic dark puncture interrupts it at each stitch.
    thread=mat=='Seam'
    fill(thread,[187,137,64],14*np.sin(y*2.7+ax)+fine*4-69*g(np.sin(.50*y+.18*ax),.36))
    fill(mat=='Cord',[66,38,24],mottled+.35*detail+5*fine)
    # Steel edge and tarnish inside the ring.
    steel=mat=='Metal'
    bright=ss(.44,.93,n[:,2]*.74+abs(n[:,0])*.48)
    fill(steel,[89,89,87],bright*99+fine*8+9*weather(3))
    orm[steel,:2]=[127,126]
    nail=mat=='Nail'
    arc=np.where(ax<312,.84*ax-.5*z,y)
    ridges=6*np.sin(arc*1.35+.23*np.sin(arc*.5))+4*np.sin(arc*3.1)
    fill(nail,[31,27,27],(value-45).clip(-17,21)*.35+detail*.44+mottled*.34+fine*2+ridges)
    orm[mat=='Nail',:2]=[71,149]
    fill(hair,[115,115,115],(value-112).clip(-78,90)*.91+detail*.49+fine*2)
    orm[hair,:2]=[32,180]
    strength=np.where(steel,.59,np.where(skin,.31,.39))
    # The recessed inner thigh and heel had isolated fully lit bake samples.
    # Shade continuously across those triangle boundaries in body space.
    inner=ss(46,15,ax)*ss(690,763,y)*ss(868,825,y)*ss(70,34,z)*suit
    heel=ss(142,90,y)*suit
    ao=ao*(1-inner-heel)+.136*inner+.65*heel
    cavity*=1-inner-heel
    relief[:,:2]*=(1-.85*inner-.60*heel)[:,None]
    col*=np.clip(1-strength*(1-ao)+cavity*.64,.30,1.14)[:,None]
    _,col[eye],emission[eye]=eye_colour(ax[eye],y[eye])
    relief[eye]=[0,0,1]
    assert np.all(col.max(1)>-40)
    for label,region in [('eye',eye),('skin',skin),('suit',suit),('cuff',cuff),('claws',nail&(y>600)),('steel',steel)]:
        if np.any(region):
            print(label,'RGB',np.round(col[region].mean(0),1),'luma percentiles',np.round(np.percentile(col[region]@[.299,.587,.114],[10,50,90]),1))
    field=np.zeros(own.shape,'f4')
    field[own]=(detail*.70+fine*2.9)/255
    extra=np.stack([-nd.sobel(field,1),nd.sobel(field,0)],-1)[own]/5
    relief[:,:2]+=extra.clip(-.18,.18)
    fields=dict(basecolor=col,normal=(unit(relief)+1)*127.5,orm=orm)
    if stem!='Body':fields.update(mask=mask,emission=emission)
    save(stem,own,fields)
    print(stem,len(x),int(eye.sum()),int(hair.sum()),np.round(np.mean(col[skin],0),1),flush=True)
if __name__=='__main__':
    compose('Head',1024)
    compose('Body',2048)
    tiers=['m470_'+t for t in 'abc']
    entries=[dict(base=s,prefix='Ghoul'+s,mask=s+'_mask.png',ramps={v:[ramp(v[-1])] for v in tiers}) for s in ('Head','Far1','Far2','Far3')]
    (maps/'ramps.json').write_text(json.dumps(dict(variants=tiers,materials=entries),indent=2))
