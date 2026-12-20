"""Sample the paid maps in the open pose. Separate colour, surface class and palette membership."""
from texels import sample,P
from finish_head import features,locks,mix,smooth,gauss
from garments import garment,details
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import numpy as np
from numpy import exp,sin,cos
import sys,json,hashlib
sys.path.insert(0,str(P.parent/'claude_shared'))
sys.path.insert(0,str(P.parents[2]/'tools'))
import material_classes_to_orm as classes
import normal_map_convention,gutter_fill
from texture_quality import accessor,read_glb

w=P/'work'
out=P/'textures'
labels={1:'Arm Skin Face Lip Neck Hand Ear',2:'Hair Brow Lash',4:'Nail',6:'Pupil Eye Iris Limbus',
        8:'Wrap Guard Boot Sole Edge Vest Trousers Seam Cord Cuff',9:'Brass'}
codes={k:i for i,words in labels.items() for k in words.split()}
def img(data):return Image.fromarray(np.clip(data+.5,0,255).astype('uint8'))
def receipt(part):
    record=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']
    job,=[j for j in record.values() if j['status']=='SUCCEEDED' and j['request']['model_url']==f'@file:work/{part}.glb']
    assert job['consumed_credits']==10
    files={}
    for k,item in job['downloads'].items():
        f=P/item['path']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==item['sha256']
        files[k.removeprefix('texture_urls_0_')]=f
    return files

def validate(part,files):
    src=w/(part+'.glb')
    dst=files['model_urls_glb']
    def geom(path):
        doc,buf=read_glb(path)
        p,=doc['meshes'][0]['primitives']
        ids=accessor(doc,buf,p['indices']).astype(int).reshape(-1,3)
        return tuple(accessor(doc,buf,p['attributes'][k])[ids] for k in ('TEXCOORD_0','POSITION'))
    uv,v=geom(src)
    u2,v2=geom(dst)
    a=np.max(abs(u2-uv))
    def normalized(q):return (q-q.mean((0,1)))/np.ptp(q.reshape(-1,3),axis=0).max()
    b=np.max(abs(normalized(v)-normalized(v2)))
    print('Meshy UV / position errors',part,a,b,flush=True)
    assert a<1.e-6 and b<1.e-5
    return uv

def skin(tag,p,raw,fine):
    x,y,z=p.T
    q=abs(x)
    r,g,b=raw.T
    # Match both sets to the same broad ground and preserve pore and tendon variation.
    # Roll off large deviations and painted garment edges before applying fine contrast.
    valid=smooth((r-125)/54)*smooth((g-77)/47)*smooth((r-b-13)/20)
    natural=.44*fine.clip(-6,6)
    # Continuous skin grain across different UV sets, independent of atlas orientation.
    natural+=1.35*sin(.75*x+.83*y+1.94*z)*cos(1.18*x-.57*y+.79*z)
    natural+=1.7*cos(.31*x-.27*z+cos(.43*y))*.65
    light=1+.016*cos(.047*x+.008*z)+.011*sin(.077*y-.035*z)+.005*sin(1.71*y+.76*x+2*z)
    light-=.12*gauss((z-1510)/45)*smooth((70-q)/30)
    light-=.088*gauss((z-1444)/44)*gauss((q-24)/38)
    light-=.11*gauss((z-1365)/63)*gauss(x/15)
    light-=.20*gauss((z-1118)/6)*gauss(x/4)*smooth((-y-58)/25)
    light-=.09*gauss((z-1275)/120)*gauss((y+117)/32)*gauss(x/44)
    light+=.025*gauss((z-1605)/28)*gauss((q-34)/23)
    rgb=light[:,None]*[206,165,146]+(natural*valid)[:,None]
    if tag=='Hand':
        # Round knuckles and palm pads. Derive each finger station from the open bind rings.
        points=np.load(w/'surface.npz')['v']
        paths=json.loads((w/'mesh.json').read_text())['paths']
        for j in (0,3,6):
            stations=np.array([points[path[j]].mean(0) for path in paths])
            d=cKDTree(stations).query(np.column_stack([q,y,z]))[0]
            rgb+=gauss(d/11)[:,None]*[6,-1,-3]
    if tag=='Nail':rgb=rgb*[1.07,1.05,1.08]
    if tag=='Ear':
        bowl=gauss((z-1617-.58*(y-8))/16)*gauss((q-70)/11)
        rgb+=bowl[:,None]*[-28,-41,-35]
    if tag=='Skin':
        rgb-=smooth((1090-z)/32)[:,None]*[14,15,12]
        shadow=details()[3].query(p,distance_upper_bound=12)[0]
        rgb*=1-.19*gauss(shadow/3.5)[:,None]
    if tag in ('Skin','Arm','Hand'):
        dist=details()[2].query(p,distance_upper_bound=12)[0]
        rgb*=1-.12*gauss(dist/5)[:,None]
    # The stage 3 game captures retained roughly 74% of the diffuse skin chroma.
    # Preserve luminance. Register the eyes and mouth after grading the skin.
    y0=rgb@np.array([.2126,.7152,.0722])
    gain=1.35+.045*gauss((z-1510)/45)
    return y0[:,None]+(rgb-y0[:,None])*gain[:,None]

def colour(part,files,revision=None):
    head=part=='head'
    n=1024 if head else 2048
    a=np.load(w/f'{part}_uv.npz')
    labels=a['tags']
    face,xyz,inside=sample(part,4096)
    im=Image.open(files['base_color']).convert('RGB')
    assert im.size==(4096,4096)
    raw=np.array(im)
    lum=raw.astype('f')@np.array([.2126,.7152,.0722],'f')
    fine=(lum-nd.gaussian_filter(lum,3)).clip(-20,20)
    # Do not transfer a bright or dark gutter gradient into the skin or hair.
    fade=np.minimum(nd.distance_transform_edt(inside)/15,1).astype('f')
    fine*=fade
    if revision and not head:
        # Keep the raw painted strap and its bright stitched outline out of the skin transfer.
        skin_fade=fade*smooth((nd.minimum_filter(raw[:,:,1],size=31).astype('f')-79)/48)
    rgb=np.zeros_like(raw)
    code=np.array([codes[k] for k in labels],dtype='uint8')[face]
    ramp=np.zeros_like(face,'uint8')
    skin_features='Face Eye Brow Lash Iris Limbus Pupil Lip'.split()
    if head:labels=np.where(np.isin(labels,skin_features),'Face',labels)
    for tag in np.unique(labels):
        ids=np.flatnonzero((labels==tag)[face])
        for batch in np.array_split(ids,1+len(ids)//350000):
            m=np.unravel_index(batch,face.shape)
            p=xyz[m]
            x,y,z=p.T
            src=raw[m].astype('f')
            local=fine[m]
            mask=np.zeros(len(x),bool)
            if revision and tag=='Hair':
                color,mask=revision.hair(p,src,local,fade[m])
            elif tag=='Hair':
                color=locks(src,x,y,z,local,fade[m])
                # Break the hard hairline with short, tapered roots confined to the hair shell.
                d=details()[5].query(p,distance_upper_bound=8)[0]
                wisp=sin(1.78*x+.41*z+sin(y*.57))+.58*cos(3.43*x+.94*y-.7*z)
                amount=smooth((d+.21*wisp+.12)/3.6)
                amount=np.where((y<0)&(z>1610),amount,1.)
                color=mix(np.array([180.,137,115]),color,amount**3)
                mask=amount
            elif tag in ('Ear','Face','Neck','Skin','Arm','Hand','Nail'):
                color=skin(tag,p,src,local)
                if tag=='Face':color=features(color,x,y,z)
                if revision:color=revision.pigment(tag,p,color,src,local,(fade if head else skin_fade)[m])
            else:
                color,border=garment(tag,p,src,local)
                if tag in ('Trousers','Seam'):mask=~border
            if tag in ('Vest','Skin'):
                # Continue the inner facing over the short step above the top eyelet.
                q=abs(x)
                h=smooth((z-1316)/9)*smooth((1437-z)/22)*smooth((-y-35)/31)
                border=np.interp(z,[1316,1337,1364,1382,1415,1437],[49,53,56,62,72.6,74])
                near=h*smooth((13-abs(q-border))/5)
                replace=near*((q>border) if tag=='Skin' else (q<border))
                if tag=='Skin': color=mix(color,garment('Vest',p,src,local)[0],replace)
                else:color=mix(color,skin('Skin',p,src,local),replace)
                binding=q-border
                stitch=gauss((binding-4.5)/.83)*smooth((sin(z*1.35)+.5)/.6)
                color*=1+near[:,None]*(.42*stitch-.36*gauss((binding-.7)/1.8))[:,None]
            if tag in ('Cord','Skin','Vest','Edge','Brass','Seam','Trousers'):
                # Rim and punched interior centred on the physical endpoints of the lacing.
                dist=details()[0].query(p,distance_upper_bound=10)[0]
                radius=np.where((y<0)&(z>1140),6.5,np.where(abs(x)<75,5.1,4.4))
                r=dist/radius
                gold=(.66+.48*gauss((r-.72)/.20)+.13*sin(z*.9))[:,None]*[203,135,53]
                centre=mix(np.array([49.,24,16]),gold,smooth((r-.36)/.15))
                color=mix(color,centre,smooth((1.06-r)/.14))
                mask&=r>=1.12
                code[m]=np.where((r>.43)&(r<1),9,code[m])
            assert np.isfinite(color).all(),tag
            rgb[m]=np.clip(color+.5,0,255)
            ramp[m]=np.rint(mask*255)
    base=Image.fromarray(rgb).resize((n,n),Image.Resampling.LANCZOS)
    # A mixed pixel right on the garment edge may contain brass or skin. Keep mask coverage conservative.
    region=np.array(Image.fromarray(ramp).resize((n,n),Image.Resampling.BOX))
    regions=np.zeros((n,n,4),'uint8')
    regions[:,:,int(head)]=region
    classmap=np.array(Image.fromarray(code).resize((n,n),Image.Resampling.NEAREST))
    return np.array(base),classmap,regions

def compose(part,revision=None):
    files=receipt(part)
    uv=validate(part,files)
    n=1024 if part=='head' else 2048
    base,code,mask=colour(part,files,revision)
    cov=gutter_fill.coverage(uv,n,n)
    def save(name,data):
        Image.fromarray(gutter_fill.pad(data,cov)).save(out/f'{part}_{name}.png')
    save('basecolor',base)
    save('region_mask',mask)
    Image.fromarray(code*cov).save(out/f'{part}_material_classes.png')
    rough=np.asarray(Image.open(files['roughness']).convert('L').resize((n,n),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    orm=np.stack((spec,classes.roughness_map(code,rough,1),np.zeros_like(rough)),axis=-1)
    if not revision:save('orm',np.asarray(img(255*orm)))
    normal=Image.open(files['normal']).convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    assert abs(correlation)>.15
    a=np.asarray(normal.resize((n,n),Image.Resampling.LANCZOS),'f')/127.5-1
    if correlation<0: a[:,:,1]*=-1
    gain=np.select([code==1,code==2,code==6,code==9],[.045,.26,0,.12],.29)
    # Suppress the normals of displaced raw cords and hardware.
    if part=='body':
        f,pt,_=sample(part,n)
        tag=np.load(w/'body_uv.npz')['tags']
        x,y,z=pt.transpose(2,0,1)
        gain[(z>930)&(abs(x)<106)&(z<1330)]=.025
        gain[(z<1100)&(z>155)&(abs(x)>100)&(abs(x)<240)]=.055
    if revision:
        revision.response(part,files,base,code,orm,gain,a)
        save('orm',np.asarray(img(255*orm)))
    a[:,:,:2]*=gain[:,:,None]
    a[:,:,2]=np.maximum(a[:,:,2],.2)
    result=np.array(img(127.5+127.5*a/np.linalg.norm(a,axis=2,keepdims=True)))
    save('normal',result)
    print(part,'normal correlation',correlation,'to',normal_map_convention.measure(result),flush=True)
if __name__=='__main__':
    for name in sys.argv[1:] or ['head','body']:compose(name)
