"""Sample actual skinned GLB surfaces for the front-distance test and motion strips."""
from studio import *
from sheets import Glb, Model, cape
from PIL import ImageOps
folder=out/'s4b'
job=w/'s4b'
gold='#f3d9ac'
def canvas(size,caption=None):
    im=Image.new('RGB',size,bg)
    if caption:
        ImageDraw.Draw(im).text((12,8),caption,font=ImageFont.truetype('DejaVuSans-Bold.ttf',16),fill=gold)
    return im

def read(path):
    g=Glb(path)
    model=Model(g)
    maps=[]
    for pr in g.json['meshes'][0]['primitives']:
        material=g.json['materials'][pr['material']]
        texture=material['pbrMetallicRoughness']['baseColorTexture']['index']
        colour=img(g,texture).convert('RGB')
        extra=material.get('extras',{})
        if 'openyamm_region_mask' in extra:
            mask=img(g,extra['openyamm_region_mask']['index']).convert('RGB').resize(colour.size,Image.Resampling.NEAREST)
            colour=np.rint(ramp(np.asarray(colour),np.asarray(mask),extra['openyamm_region_ramps'])).astype('uint8')
        maps.append((np.asarray(colour),g.accessor(pr['attributes']['NORMAL']),g.accessor(pr['attributes']['TEXCOORD_0'])))
    return model,maps

def pose(asset,clip='Standing',frame=0):
    model,maps=asset
    world=model.world(model.sample(clip,frame/30))
    skin=world[model.joints]@model.inverse_binds
    vs,ns,ts,uvs,colors=[],[],[],[],[]
    for i,(v,f) in enumerate(model.skinned_positions(world)):
        part=model.primitives[i]
        colour,n,coord=maps[i]
        no=np.einsum('vk,vkij,vj->vi',part['weights'],skin[part['joints']][:,:,:3,:3],n)
        ns.append(unit(no[:,[0,2,1]]*[1,-1,1])[f])
        ts.append(f+sum(map(len,vs)))
        vs.append(v[:,[0,2,1]]*[1,-1,1])
        uvs.append(coord[f]*colour.shape[1::-1]+[0,sum(map(len,colors))])
        colors.append(colour)
    width=max(im.shape[1] for im in colors)
    coords=np.concatenate(uvs)/[width,sum(map(len,colors))]
    texture=np.concatenate([np.pad(im,((0,0),(0,width-im.shape[1]),(0,0))) for im in colors])
    return texture,(np.vstack(vs),np.vstack(ts),np.vstack(ns),coords)

def shot(pose,angle,size,dist=None,span=1.89,center=(0,.06,.85)):
    tex,(v,t,n,uv)=pose
    if dist:
        q,b=camera(v,angle,center,dist=dist)
        v=q@b+center
    return render(tex,angle,center,span,size,(v,t,n,uv))

def distance():
    result=canvas((3*405,840))
    for j,(path,label) in enumerate([(w/'before_install/mm6_dru1.glb','Old cloak'),
                                     (P/'export/mm6_dru1_astra_v1.glb','Installed v1'),
                                     (job/'stage3_candidate.glb','Round 4b')]):
        mesh=pose(read(path))
        angle=(0,-5,.657)
        framed=canvas((403,840),f'{label}    /    5 m')
        framed.paste(shot(mesh,angle,(398,775),5),(2,40))
        result.paste(framed,(405*j,0))
    result.save(folder/'five_metres.png')
def evidence():
    data=np.load(job/'surface.npz')
    mesh=data['v']
    grey=np.full(len(T),.42)
    mosaic([view(a,(0,.06,.795),1.38,(610,1016),v=mesh,n=data['normals'],keep=cape,grey=grey)
            for a in (0,180)],2,'s4b/clay',['Lining    /    bind','Outside    /    bind'])
    lit=job/'lit'
    def matte(image):
        base=canvas(image.size)
        base.paste(image,mask=image.getchannel('A'))
        return base
    def load(stem):return matte(Image.open(lit/(stem+'.png')).convert('RGBA'))
    old=pose(read(w/'before_install/mm6_dru1.glb'))
    # Match the standing pose for both cloak silhouettes. Keep the two reference profiles.
    new=pose(read(job/'stage3_candidate.glb'))
    page=canvas((2100,1740))
    for j,(angle,ref) in enumerate([(0,1),(30,0),(90,3),(-90,4),(180,2)]):
        reference=matte(Image.open(next((P/'references_hd').glob(f'{ref:02}*'))).convert('RGBA'))
        row=canvas((420,1740))
        thumb=ImageOps.contain(reference,(420,515),Image.Resampling.LANCZOS)
        row.paste(thumb,((420-thumb.width)//2,38))
        row.paste(shot(old,angle,(358,557)),(31,603))
        row.paste(shot(new,angle,(358,557)),(31,1182))
        for y,title in [(6,f'{ref:02}   /   Master'),(568,f'Old   /   {angle}°'),(1154,f'4b   /   {angle}°')]:
            ImageDraw.Draw(row).text((22,y),title,font=ImageFont.truetype('DejaVuSans-Bold.ttf',18),fill=gold)
        page.paste(row,(j*420,0))
    page.save(folder/'cloak.png')
    mosaic([load(f'cloak{x}') for x in (0,30,90,180)],4,'s4b/studio')
    mosaic([load(f'bust{x}') for x in (0,25,80,180,-80,-25)],3,'s4b/busts')
    load('boots').save(folder/'boots.png')
    load('five').save(folder/'five_studio.png')
    mosaic([load(f'face{x}').crop((320,715,940,1144)) for x in (0,25)],2,'s4b/mouth')

def motion():
    asset=read(P/'export/mm6_dru1_astra.glb')
    for role,angles in dict(Walking=(22,145),Jog=(52,167),Attack=(-24,156),Cast=(25,163),
                            Hit=(12,147),Fidget=(-18,165),Death=(46,138),Dead=(35,122)).items():
        end=round(asset[0].clip_times(role)[-1]*30)
        cols=5 if role!='Dead' else 3
        frames=np.rint(np.linspace(0,end,cols,endpoint=role not in ('Walking','Jog'))).astype(int)
        width,height=(392,361) if role in ('Death','Dead') else (316,462)
        page=canvas((width*cols,2*(height+37)))
        for j,key in enumerate(frames):
            pair=pose(asset,role,key)
            for row,a in enumerate(angles):
                if role=='Dead':a+=(j-1)*47
                if role in ('Dead','Death'):a=(np.sin(np.radians(a)),-np.cos(np.radians(a)),.63)
                v=pair[1][0]
                q,basis=camera(v,a,(0,0,0))
                center=.5*(q.max(0)+q.min(0))@basis
                extent=max(np.ptp(q,axis=0)[:2]*[height/width,1])
                span=max(1.86,extent*1.10)
                frame=shot(pair,a,(width,height),span=span,center=center)
                x=j*width
                y=row*(height+37)
                page.paste(frame,(x,y+34))
                ImageDraw.Draw(page).text((x+14,y+8),f'{role}   /   {key:02d}   ·   {key/30:.2f} s',
                    font=ImageFont.truetype('DejaVuSans.ttf',16),fill=gold)
        page.save(folder/(role+'.png'))
        print(role,frames,flush=True)

if __name__=='__main__':
    if 'motion' in sys.argv:motion()
    else:
        distance()
        evidence()
