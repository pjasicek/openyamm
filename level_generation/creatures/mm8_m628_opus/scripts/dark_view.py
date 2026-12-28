"""dark_view.py setup | parts | sheet [out.png]: the viewer of lead G with own files: old (installed), n (before the dark paint), x (export/ now), p (every part in one flat colour, same light: which pixel shows which part).
Run dark_shots.sh for the pictures; `sheet` prints what one sees: share below 16 and 32 in the figure and the brightness of each hole."""
import json, re, subprocess, sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; W = P.parent / 'opus_wave/viewer'; D = P / 'work/dark'; V = D / 'viewer'; O = D / 'shots'
CLS = dict(hood=(255, 0, 0), mouth=(0, 255, 0), skull=(255, 255, 255), coat=(255, 255, 0), chest=(255, 0, 255), ribs=(0, 255, 255), glove=(0, 0, 255), boot=(255, 110, 0), other=(90, 90, 90), teeth=(120, 255, 190))
FRAMES = ['front', 'quarter', 'back', 'side', 'head', 'headq', 'heads', 'feet']
def setup():
    s = (W / 'index.html').read_text().replace('"../../mm6_goblin', '"../../../../mm6_goblin'); (V / 'index.html').write_text(s); s = (W / 'viewer.js').read_text(); a = "await import(gaits ? './data_gaits.js' : other ? `./data_${other}.js` : './data.js')"; assert a in s; (V / 'viewer.js').write_text(s.replace(a, "await import(`./data_${new URLSearchParams(location.search).get('set')}.js`)"))
    s = (W / 'shots.mjs').read_text(); a = 'creatures/opus_wave/viewer/index.html'; assert a in s; (V / 'shots.mjs').write_text(s.replace(a, 'creatures/mm8_m628_opus/work/dark/viewer/index.html'))
    t = (W / 'data_leadg.js').read_text(); head, body = t.split('export const DATA = '); d = [x for x in json.loads(body.rstrip().rstrip(';')) if x['id'] == 'mm8_m628']; up = '../../../../../../level_generation/creatures/mm8_m628_opus/'; d[0]['pictures'] = []
    if not d[0]['old']['url'].startswith('../../../../../../'): d[0]['old']['url'] = re.sub(r'^(\.\./)+', '../../../../../../', d[0]['old']['url'])
    for k, f in dict(n='work/before_reduce/mm8_m628.glb', x='export/mm8_m628.glb', p='work/dark/parts.glb').items(): d[0]['new']['url'] = up + f; (V / f'data_{k}.js').write_text(head + 'export const DATA = ' + json.dumps(d) + ';\n')
def parts():
    sys.path.insert(0, str(P / 'scripts')); import sets; F = D / 'flat'; F.mkdir(exist_ok=True); names = np.array(sets.names())
    for which, stem, S in (('Body', 'm628', 2048), ('Head', 'm628_head', 1024), ('Bow', 'm628_bow', 1024)):
        R = np.load(P / f'work/raster_{which}_2048.npz'); part = R['part']; from scipy import ndimage; i = ndimage.distance_transform_edt(part < 0, return_distances=False, return_indices=True); n = names[part[tuple(i)]]; a = np.zeros((2048, 2048, 3), 'u1') + 90
        for c, pre in (('hood', 'Lining.coif'), ('mouth', 'Dark.mouth'), ('skull', ('Skull', 'Jaw')), ('teeth', 'Teeth'), ('coat', 'Lining.coat'), ('chest', 'Dark.chest'), ('ribs', ('Bone.ribs', 'Bone.breast', 'Bone.spine', 'Bone.blade')), ('glove', 'Glove'), ('boot', ('Boot', 'Shoe'))):
            for q in ([pre] if isinstance(pre, str) else pre): a[np.char.startswith(n, q)] = CLS[c]
        a = Image.fromarray(a).resize((S, S), Image.NEAREST); a.save(F / f'{stem}_basecolor.png'); a = np.asarray(a)
        for m, v in (('orm', (0, 255, 0)), ('normal', (128, 128, 255))): Image.new('RGB', (64, 64), v).save(F / f'{stem}_{m}.png')
    Image.new('RGBA', (64, 64), (0, 0, 0, 0)).save(F / 'm628_region_mask.png'); shutil.copy(P / 'work/maps/ramps.json', F / 'ramps.json'); subprocess.run([sys.executable, str(P.parent / 'mm7_m398_opus/scripts/swap_maps.py'), str(P / 'export/mm8_m628.glb' if not (D / 'lod0.glb').exists() else D / 'lod0.glb'), str(F), str(D / 'parts.glb')], check=True)
im = lambda v, s: Image.open(O / v / f'mm8_m628_{s}.png').convert('RGB')
AREA = (516, 97, 1314, 765)
def label(s):
    a = np.asarray(im('p', s).crop(AREA)).astype('f4'); l = a / np.maximum(a.max(2, keepdims=True), 1); K = list(CLS); ref = np.array([np.array(CLS[k]) / max(CLS[k]) for k in K]); d = ((l[:, :, None] - ref) ** 2).sum(-1); c = d.argmin(-1); bg = (abs(a - np.array([91, 95, 99])).max(2) < 9); return K, np.where(bg, -1, c), d.min(-1)
def sheet(out=None):
    for s in FRAMES:
        K, c, e = label(s); r = []
        for v in ('n', 'x'):
            m = np.asarray(im(v, s).crop(AREA)).astype(int).max(2); fig = c >= 0; r.append(f"{v} <16 {100 * (m[fig] < 16).mean():.2f} <32 {100 * (m[fig] < 32).mean():.2f} | " + ' '.join(f"{k} {'/'.join(str(int(x)) for x in np.percentile(m[q], [5, 50, 95]))}" for i, k in enumerate(K) if k != 'other' and (q := (c == i) & (e < .12)).sum() > 60))
        print(f'{s:8s}', '\n         '.join(r))
if __name__ == '__main__': {'setup': setup, 'parts': parts, 'sheet': sheet}[sys.argv[1]](*sys.argv[2:])
