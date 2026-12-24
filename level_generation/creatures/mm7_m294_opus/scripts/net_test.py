"""net_test.py: does the net of the stockings flicker or make moire in motion? The same frames of Walking and Jog (1/60 s apart) are filmed in the game three times: with the net, with a flat stocking of the same tone, with the net area magenta (mask).
    net_test.py make <full glb>            the three files and mounts (work/outfit/net/{net,flat,mask})
    net_test.py film <net|flat|mask> <lod> review/ingame/net_<kind>_<lod>/
    net_test.py measure <lod>              slow part (blur of 3 pixels) of net minus flat on the leg: its size, and its change from frame to frame, in levels of 255
"""
import math, os, subprocess, sys
from pathlib import Path
import numpy as np, yaml
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; W = P / 'work/outfit/net'; DIST, VIEWS, N = (230, 380, 550, 800), (0, 90), 24
def sh(*a, **e): subprocess.run([str(x) for x in a], check=True, env={**os.environ, **e})
def make(full):
    W.mkdir(parents=True, exist_ok=True); z = np.load(P / 'work/outfit/final/painted/m294_part.npz'); names = np.array([str(x) for x in z['names']]); area = (names == 'Leggings')[z['part']] & (z['pos'][..., 2] < .716); a = np.asarray(Image.open(P / 'work/outfit/final/maps/m294_basecolor.png').convert('RGB'))
    lin = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4); inv = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055); g = lambda x: ndimage.gaussian_filter(np.where(area, x, 0), 7) / np.maximum(ndimage.gaussian_filter(area.astype(float), 7), 1e-3)
    flat = a.copy(); flat[area] = (inv(np.stack([g(lin(a[..., c] / 255.)) for c in range(3)], -1))[area] * 255 + .5).astype('u1'); mask = a.copy(); mask[area] = (255, 0, 255)
    sys.path[:0] = [str(P / 'work/reduce/scripts')]; from glblib import Glb; import io
    for k, im in (('net', a), ('flat', flat), ('mask', mask)):
        q = Glb(full); i = next(x for x in q.d['images'] if x['name'] == 'm294_basecolor'); b = io.BytesIO(); Image.fromarray(im).save(b, 'PNG'); b = b.getvalue(); q.B.extend(bytes(-len(q.B) % 4)); q.d['bufferViews'].append(dict(buffer=0, byteOffset=len(q.B), byteLength=len(b))); q.B.extend(b); i['bufferView'] = len(q.d['bufferViews']) - 1
        if k != 'net':      # the net's relief goes too
            j = next(x for x in q.d['images'] if x['name'] == 'm294_normal'); v = q.d['bufferViews'][j['bufferView']]; n = np.asarray(Image.open(io.BytesIO(bytes(q.B[v['byteOffset']:v['byteOffset'] + v['byteLength']]))).convert('RGB'), float); s = np.stack([ndimage.gaussian_filter(np.where(area, n[..., c], 0), 7) / np.maximum(ndimage.gaussian_filter(area.astype(float), 7), 1e-3) for c in range(3)], -1); n[area] = s[area]; b = io.BytesIO(); Image.fromarray((n + .5).clip(0, 255).astype('u1')).save(b, 'PNG'); b = b.getvalue(); q.B.extend(bytes(-len(q.B) % 4)); q.d['bufferViews'].append(dict(buffer=0, byteOffset=len(q.B), byteLength=len(b))); q.B.extend(b); j['bufferView'] = len(q.d['bufferViews']) - 1
        q.write(W / f'{k}.glb'); sh('bash', P / 'scripts/outfit_cook.sh', W / f'{k}.glb', W / k)
def film(kind, lod):
    out = P / f'review/ingame/net_{kind}_{lod}'; out.mkdir(parents=True, exist_ok=True); x, y, z, s, eye = 12552., 2000., 60., 120., 186.; steps = [{'wait': 5}, {'console': 'render hud off'}]
    for clip, t0 in (('Walking', .20), ('Jog', .10)):
        for v in VIEWS:
            for d in DIST:
                a = math.radians(270 + v); ex, ey = x + math.cos(a) * d, y + math.sin(a) * d; steps += [{'console': 'model stop all'}, {'console': f'model spawn worlds/mm7/models/mm7_m294.glb {x} {y} {eye - .75 * s:.1f} {s} {math.pi:.4f}'}, {'console': f'model play 0 {clip}'}, {'console': 'model pause 0'}, {'console': f'tp {ex:.1f} {ey:.1f} {z} {(a + math.pi) % (2 * math.pi):.4f} 0'}, {'wait': 1.}]
                for i in range(N): steps += [{'console': f'model scrub 0 {t0 + i / 60:.5f}'}, {'wait': .05}, {'capture': f'{clip}_{v}_{d}_{i:02d}'}]
    t = out / 'tour.yml'; t.write_text(yaml.safe_dump(dict(output_dir=str(out), exit=True, steps=steps), sort_keys=False))
    c = [R / 'tools/heavy.sh', '6', R / 'tools/run_game.sh', '--isolated', f'm294-net-{kind}-{lod}', '--world', 'mm7', '--map', '7out01.odm', '--position', x, y - 300, z, '--yaw-radians', math.radians(90), '--pitch-degrees', 0, '--set', 'debug.immortal=true', '--set', f'debug.menu_input_tour_path={t}', '--warmup', 2, '--seconds', 500, '--extra-mount', W / kind, '--set', 'video.vsync=true', '--set', f'debug.model_lod={lod}']
    with (out / 'render.log').open('w') as l: r = subprocess.run([str(q) for q in c], cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=l, stderr=l).returncode
    print(kind, lod, 'exit', r, len(list(out.glob('*.png'))))
def measure(lod):
    G = P / 'review/ingame'; rd = lambda k, n: np.asarray(Image.open(G / f'net_{k}_{lod}/{n}.png').convert('RGB'), float); lum = lambda a: a @ [.2126, .7152, .0722]; g = lambda x, m, s: ndimage.gaussian_filter(np.where(m, x, 0), s) / np.maximum(ndimage.gaussian_filter(m.astype(float), s), 1e-3)
    for clip in ('Walking', 'Jog'):
        for v in VIEWS:
            for d in DIST:
                S, M, F, T = [], [], [], []
                for i in range(N):
                    n = f'{clip}_{v}_{d}_{i:02d}'; q = rd('mask', n); m = (q[..., 0] > 60) & (q[..., 2] > 60) & (q[..., 1] < .45 * np.minimum(q[..., 0], q[..., 2])); m = ndimage.binary_erosion(m, iterations=1); m[:, :550] = m[:, 1050:] = False; e = lum(rd('net', n)) - lum(rd('flat', n)); lo = g(e, m, 3)
                    if m.sum() < 20: continue
                    M.append(m.sum()); S.append((lo[m] - lo[m].mean()).std()); F.append(e[m].std()); T.append(e[m].mean())
                print(f'LOD{lod} {clip:8s} view {v:3d} distance {d}: net pixels {np.mean(M):6.0f}, pattern sd {np.mean(F):5.2f}, slow part (moire) sd {np.mean(S):4.2f} worst {np.max(S):4.2f}, mean tone shift {np.mean(T):5.2f}, change of tone from frame to frame {np.abs(np.diff(T)).max():4.2f}')
if __name__ == '__main__': k, *a = sys.argv[1:]; dict(make=make, film=film, measure=measure)[k](*a)
