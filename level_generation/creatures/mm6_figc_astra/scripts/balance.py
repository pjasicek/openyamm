"""Filter ring detail by material and preserve linear-light region averages on independent far charts."""
import io, json, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import transfer_textures as tt
from paint import P, sample, paint_tags, steel
from tier_textures import apply, srgb_to_linear as linear, linear_to_srgb as srgb, LUMA

materials = dict(steel=steel, sleeve=['Sleeve'], collar=['Collar'], hose=['Mail'], horn=['Horn'],
                 face=['Face','Lip'], hand=['Hand','Nail'], sash=['Sash'], leather=['Belt','Strap','Grip','Scabbard'],
                 sole=['Sole'], eyes=['Eye','Iris','Pupil'], brass=['Brass'])
regions = ['right','left','trim','serpent']

def classify(part):
    face, _, inside = sample(part,1024,P/'work/s6')
    tags = paint_tags(np.load(P/f'work/s6/{part}_uv.npz'),P/'work/s6')
    codes = np.zeros(len(tags),np.uint8)
    for i, labels in enumerate(materials.values(),1):
        codes[np.isin(tags,labels)] = i
    return codes[face], inside

def project(doc, binary, pr, far, index, data, codes):
    # Reuse the production UV correspondence. Only request the central sample of the 4x4 bake.
    corners, uv = tt.unwrapped_uvs(doc,binary,far,index,data)
    param = tt.floats(doc,binary,far['attributes']['TEXCOORD_0'])[corners]
    size = int(data[f'p{index}_size'])
    _,x,y,_ = tt.rasterize(uv,size)
    inside = np.zeros((size,size),bool)
    inside[y,x] = True
    buf = io.BytesIO()
    Image.fromarray(codes).save(buf,format='PNG')
    blob = buf.getvalue()
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(blob)))
    doc['images'].append(dict(bufferView=len(doc['bufferViews'])-1))
    doc['textures'].append(dict(source=len(doc['images'])-1))
    doc['materials'].append(dict(extras=dict(openyamm_region_mask=dict(index=len(doc['textures'])-1))))
    ss = tt.SUPERSAMPLE
    try:
        tt.SUPERSAMPLE = 1
        pics,_ = tt.transfer(doc,binary+blob,pr,far,corners,uv-.5/(ss*size),size,
                             material_index=len(doc['materials'])-1,param_uv=param)
    finally:
        tt.SUPERSAMPLE = ss
    return np.asarray(pics['mask'])[:,:,0], inside

def fields(codes, inside, mask):
    for i, label in enumerate(materials,1):
        selected = inside & (codes==i) & (mask.max(2)==0)
        if selected.any():
            yield label,selected
    for i, label in enumerate(regions):
        selected = inside & (mask[:,:,i]==255)
        if i<3:
            selected &= mask[:,:,i+1:].max(2)==0
        if selected.any():
            yield label,selected

def mean(colours):
    return srgb(colours.mean(0))*255

def tint(rgb, stops, i):
    mask = np.zeros((len(rgb),4))
    mask[:,i] = 1
    return np.stack([mean(linear(apply(rgb,mask,r))) for r in stops.values()])

def balance(folder, step):
    source = folder/f'bake_{step}'
    dest = folder/f'filtered_{step}'
    shutil.copytree(source,dest,dirs_exist_ok=True)
    doc,binary = tt.read_glb(folder/(step+'.built.glb'))
    mesh = doc['meshes'][next(n['mesh'] for n in doc['nodes'] if n.get('name')=='FighterChain')]
    sets = json.loads((P/'textures/figc_ramps.json').read_text())['materials']
    stats = {}
    for i,part in enumerate(('body','head')):
        info = sets[i]
        stem = info['mask'].removesuffix('_region_mask.png')
        codes,inside = classify(part)
        mask = np.asarray(Image.open(P/'textures'/info['mask']))
        rgb = linear(np.asarray(Image.open(P/f'textures/{stem}_basecolor.png'),dtype='f')/255)
        if len(rgb)==2048:
            rgb = rgb.reshape(1024,2,1024,2,3).mean((1,3))
        near = {k:rgb[m] for k,m in fields(codes,inside,mask)}
        stats[part] = {}
        for level in (2,3):
            prefix = f'lod{level}_p{i}'
            far = doc['meshes'][mesh['extras']['openyamm_lods'][level-1]]['primitives'][i]
            code,cover = project(doc,binary,mesh['primitives'][i],far,i,np.load(source/f'lod{level}.npz'),codes)
            def get(k):
                return np.array(Image.open(source/f'{prefix}_{k}.png'))
            base,mask,normal,orm = map(get,['basecolor','mask','normal','mr'])
            assert base.shape[:2]==cover.shape
            record = stats[part][level] = {}
            groups = dict(fields(code,cover,mask))
            for k,ref in near.items():
                assert k in groups,(level,part,k)
                m = groups[k]
                row = record[k] = dict(texels=int(m.sum()))
                pixels = linear(base[m]/255.)
                if k in ['sleeve','collar','hose','steel']:
                    # Normalize on the material alone so steel never averages in the visor lining.
                    sigma = 2 if k!='steel' or level==2 else 1.35
                    w = m[:,:,None].astype(float)
                    def smooth(a):
                        return nd.gaussian_filter(a,(sigma,sigma,0))
                    denom = smooth(w)[m]
                    def average(a):
                        return smooth(w*a)[m]/denom
                    pixels = average(linear(base/255.))
                    if k=='steel':
                        # Flatten tiny isolated islands too. Only broad plate tones survive the switch.
                        blend = np.minimum(denom*2,1)
                        pixels = blend*pixels+(1-blend)*pixels.mean(0)
                        vec = average(normal)/127.5-1
                        orm[m] = np.rint(average(orm))
                    else:
                        pixels = .64*pixels+.36*pixels.mean(0)
                        vec = normal[m]/127.5-1
                        vec[:,:2] *= .35
                        orm[m,1] = np.maximum(orm[m,1],176)
                    normal[m] = np.rint(127.5*(1+tt.normalize(vec)))
                if k in regions:
                    channel = regions.index(k)
                    target = tint(srgb(ref), info['ramps'],channel)
                    for _ in range(5):
                        actual = tint(srgb(pixels),info['ramps'],channel)
                        factor = np.median((target@LUMA)/(actual@LUMA))
                        pixels = np.clip(pixels*factor**1.65,0,1)
                else:
                    target = mean(ref)
                    pixels = pixels*ref.mean(0)/pixels.mean(0)
                base[m] = np.round(srgb(pixels)*255).clip(0,255)
                actual = tint(base[m]/255.,info['ramps'],channel) if k in regions else mean(linear(base[m]/255.))
                err = float(np.max(abs(actual@LUMA/(target@LUMA)-1)))
                row.update(near=target.round(3).tolist(),far=actual.round(3).tolist(),luma_error=err,
                           max_rgb_error=float(np.max(abs(actual/target-1))))
                if k in ['sleeve','collar','hose','steel']:
                    yy = linear(base[m]/255.)@LUMA
                    row.update(mean_linear=float(yy.mean()),near_linear=float((ref@LUMA).mean()),
                               sd=float(yy.std()),near_sd=float((ref@LUMA).std()))
                    assert abs(row['mean_linear']/row['near_linear']-1)<.05 and row['sd']<row['near_sd']
                if k=='steel':
                    # Use adjacent steel texels to measure stippling independently of mean colour.
                    def contrast(im):
                        y = im@LUMA
                        pairs = [abs(y[1:]-y[:-1])[m[1:]&m[:-1]],abs(y[:,1:]-y[:,:-1])[m[:,1:]&m[:,:-1]]]
                        return float(np.mean(np.concatenate(pairs)))
                    row.update(raw_delta=contrast(get('basecolor')),filtered_delta=contrast(base))
                    assert row['filtered_delta'] < row['raw_delta']
                print(prefix,k,row['texels'],round(err*100,2),round(row['max_rgb_error']*100,2),flush=True)
            iy,ix = nd.distance_transform_edt(~cover,return_indices=True,return_distances=False)
            for k,im in [('basecolor',base),('normal',normal),('mr',orm)]:
                Image.fromarray(im[iy,ix]).save(dest/f'{prefix}_{k}.png')
            assert np.array_equal(mask,np.asarray(Image.open(dest/f'{prefix}_mask.png')))
    (P/'review/lods/means.json').write_text(json.dumps(stats,indent=2)+'\n')
    assert all(v['max_rgb_error']<.05 for sets in stats.values() for lod in sets.values() for v in lod.values())
    return dest
