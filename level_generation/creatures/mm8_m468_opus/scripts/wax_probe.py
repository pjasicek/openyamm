"""wax_probe.py [glb]: is the skin alive with detail or smooth like wax? For the skin texels of body and head: fine detail (luma against a 3 texel blur), spread, and the widest patch (mm) where an 11 x 11 window has less than 4 grey levels of spread (limit 70 mm). Faces inside the mouth (work/mouth_faces.json, painted dark on purpose) are no skin. Adapted from mm7_m470_astra."""
import io, json, struct, sys
from geo import *
from PIL import Image, ImageFilter
from scipy import ndimage
import raster, sets
f = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'export/mm8_m468.glb'; b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); off = 28 + n; bad = 0
for im in j['images']:
    v = j['bufferViews'][im['bufferView']]; k = im.get('name', ''); o = off + v.get('byteOffset', 0); a = np.asarray(Image.open(io.BytesIO(b[o:o + v['byteLength']])).convert('RGB')).astype('f4')
    if 'normal' in k: print(f'{k}: normal mean |xy-128| {np.abs(a[..., :2] - 128).mean():.1f}'); continue
    if 'orm' in k: print(f'{k}: rough mean {a[..., 1].mean():.0f} p10 {np.percentile(a[..., 1], 10):.0f}'); continue
    if 'base' not in k: continue
    w = 'Head' if 'head' in k else 'Body'; S = a.shape[0]; r = raster.load(w, 2048); z = np.load(P / f'work/{w}_mat.npz'); st = 2048 // S; m = ((r['part'] >= 0) & (z['mat'] == [str(x) for x in z['names']].index('skin')))[::st, ::st]; m &= ~np.isin(r['face'][::st, ::st], json.load(open(P / 'work/mouth_faces.json'))) if w == 'Head' else True; pitch = np.maximum(np.linalg.norm(r['dx'], axis=2), np.linalg.norm(r['dy'], axis=2))[::st, ::st] * st; part = np.array([x.split('.')[0] for x in sets.NAMES])[r['part'][::st, ::st]]
    luma = a @ np.array([.299, .587, .114], 'f4'); blur = np.asarray(Image.fromarray(luma.astype('u1')).filter(ImageFilter.GaussianBlur(3))).astype('f4'); u = lambda x: ndimage.uniform_filter(x, 11); d = np.sqrt(np.maximum(0, u(luma ** 2) - u(luma) ** 2)); flat = m & (d < 4); wide = 2000 * ndimage.distance_transform_edt(flat) * np.clip(pitch, 0, .003); bad |= wide.max() > 70
    print(f'{k} {S}: skin texels {m.sum()}, luma mean {luma[m].mean():.0f} sd {luma[m].std():.1f} p5-p95 {np.percentile(luma[m], 5):.0f}-{np.percentile(luma[m], 95):.0f}, fine detail {np.abs(luma - blur)[m].mean():.2f}, low contrast {100 * flat.sum() / m.sum():.1f} % of the skin, widest smooth patch {wide.max():.0f} mm')
    for n_ in np.unique(part[m]): e = m & (part == n_); print(f'    {n_:7s} fine {np.abs(luma - blur)[e].mean():.2f} sd {luma[e].std():.1f} smooth {100 * (flat & e).sum() / e.sum():.1f} % widest {(wide * e).max():.0f} mm')
print('WAX', 'FAIL' if bad else 'ok')
