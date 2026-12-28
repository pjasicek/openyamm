"""Sample the embedded STOP B and B2 body maps at identical atlas coordinates."""
from view import G, P, OUT, io, np
from PIL import Image, ImageDraw, ImageFont

def texture(g,name):
    pic = next(im for im in g.j['images'] if im['name']=='m440_'+name)
    buf = g.j['bufferViews'][pic['bufferView']]
    a = buf['byteOffset']
    return np.asarray(Image.open(io.BytesIO(g.b[a:a+buf['byteLength']])))

models = [G('',P/folder/'mm8_m440.glb') for folder in ('work/b','ready')]
a = np.load(P/'work/body_samples.npz')
face, px = a['face'],a['pixel']
level,y = a['level'][face],a['rest'][:,1]
arm = np.isin(a['part'],['ArmR','ArmL','PalmR','PalmL'])[face]
leg = np.isin(a['part'],['LegR','LegL'])[face] & (y>475)&(y<645)
for g in models:
    materials = g.j['materials'][:3]
    assert len({m['extras']['openyamm_region_mask']['index'] for m in materials})==1
    assert len({m['pbrMetallicRoughness']['baseColorTexture']['index'] for m in materials})==1
    mask = texture(g,'body_mask')[:,:,0].ravel()[px]
    print('STOP B' if g==models[0] else 'STOP B2', [m['name'] for m in materials])
    for lod in (0,1):
        sel = (level==lod)&arm&(y<=782)
        n = np.count_nonzero(mask[sel])
        print('LOD',lod,'arm and palm at or below 782 mm, dye',n,'of',sel.sum())
        if g==models[1]:assert n==0 and sel.any()
    for lod in (2,3):
        x,_,z = a['rest'].T
        edge = 725+7*np.sin(8*np.arctan2(np.abs(x)-267,z-119))
        sel = (level==lod)&arm&(y<=edge)
        n = np.count_nonzero(mask[sel])
        print('LOD',lod,'arm and palm below painted cloth edge, dye',n,'of',sel.sum())
        if g==models[1]:assert n==0 and sel.any()
    tex = texture(g,'body_color').reshape(-1,3)
    for lod in (2,3):
        sel = (level==lod)&leg
        # Horizontal pairs belonging to the very same triangle, excluding gutters and boundaries.
        grid = np.full(len(tex),-1,dtype=int)
        grid[px[sel]]=face[sel]
        i = px[sel]
        i = i[((i+1)%int(a['size'])!=0)]
        i = i[grid[i]==grid[i+1]]
        step = abs((tex[i].astype(float)-tex[i+1])@[.2126,.7152,.0722])
        print('LOD',lod,'thigh pairs',len(i),'absolute luma step mean / p95',round(step.mean(),3),np.percentile(step,95).round(3))
        if g==models[1]:assert len(i)>500 and step.mean()<2
    if g==models[1]:
        normal = texture(g,'body_normal').reshape(-1,3)
        assert np.all(normal[px[level>=2]]==[127,127,255])

# Keep the enlarged pixels at the same scale on either side.
page = Image.new('RGB',(1740,980),'#202733')
draw = ImageDraw.Draw(page)
font = ImageFont.truetype('DejaVuSans.ttf',22)
for j,(stage,title) in enumerate([('stopB','STOP B'),('stopB2','STOP B2')]):
    draw.text((j*870+12,14),f'{title}    /    LOD2 above, LOD3 below    ·    3×', '#ffce87',font)
    for lod,top in [(2,56),(3,696)]:
        sheet = Image.open(P/f'review/{stage}/level_{lod}_3x.jpg')
        w,h = sheet.width//6,(sheet.height-216)//8
        for k,r in enumerate([0,2]):
            x = w*3//2
            y0 = 216+h*r
            page.paste(sheet.crop((x-210,y0,x+210,y0+h)),(j*870+430*k+8,top))
page.save(OUT/'far.jpg',quality=96)
