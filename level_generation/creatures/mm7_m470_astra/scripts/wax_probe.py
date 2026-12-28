"""Lead wax probe. Use the actual skin triangles since a living skin hue test rejects ash white."""
from shape import *
import io,struct,json,raster
from PIL import Image
from scipy import ndimage
def images(path):
    b = path.read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    off = 20 + n
    blen = struct.unpack('<I', b[off:off + 4])[0]
    binc = b[off + 8:off + 8 + blen]
    out = {}
    for k, im in enumerate(j.get('images', [])):
        v = j['bufferViews'][im['bufferView']]
        data = binc[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        out[im.get('name') or f'img{k}'] = Image.open(io.BytesIO(data))
    return out



def stats(name, imgs):
    keys = list(imgs)
    print(f'== {name}: {len(keys)} images; first: {keys[:6]}')
    for key in keys[:6]:
        im = imgs[key]
        a = np.asarray(im.convert('RGB')).astype(np.float32)
        low = 'normal' in key.lower()
        rough = any(t in key.lower() for t in ('orm', 'metal_rough', '_mr', 'roughness'))
        if low:
            dev = np.abs(a[..., :2] - 128).mean()
            print(f'  {key:28s} {im.size} normal mean |xy-128| = {dev:.1f}')
        elif rough:
            print(f'  {key:28s} {im.size} R {a[...,0].mean():.0f} G(rough) {a[...,1].mean():.0f} '
                  f'p10 {np.percentile(a[...,1],10):.0f} B(metal) {a[...,2].mean():.0f}')
        elif 'mask' in key.lower():
            continue
        else:
            stem=key.split('_')[0]
            r=raster.load(stem,im.width)
            mask=r['part']>=0
            m=mask&np.isin(A(materials)[r['part']],['Bone','Ear'])
            if m.sum() < 1000:
                print(f'  {key:28s} {im.size} skin px {m.sum()}')
                continue
            luma = a @ np.array([0.299, 0.587, 0.114], np.float32)
            from PIL import ImageFilter
            blur = np.asarray(Image.fromarray(luma.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(
                np.float32)
            dev=np.sqrt(np.maximum(0,ndimage.uniform_filter(luma**2,11)-ndimage.uniform_filter(luma,11)**2))
            flat=m&(dev<4)
            radius=ndimage.distance_transform_edt(flat)
            pitch=np.maximum(np.linalg.norm(r['dx'],axis=2),np.linalg.norm(r['dy'],axis=2))
            width=2000*radius*np.clip(pitch,0,.002)
            print('  low contrast area (<4 SD, 11x11)',round(100*flat.sum()/m.sum(),2),'% of skin, largest inscribed diameter mm',round(float(width.max()),2))
            assert width.max()<70
            fine = np.abs(luma - blur)[m].mean()
            print(f'  {key:28s} {im.size} skin px {m.sum()}, luma mean {luma[m].mean():.0f}, sd {luma[m].std():.1f}, '
                  f'p5-p95 {np.percentile(luma[m],5):.0f}-{np.percentile(luma[m],95):.0f}, fine detail {fine:.2f}')



stats('mm7_m470',images(MODEL))
