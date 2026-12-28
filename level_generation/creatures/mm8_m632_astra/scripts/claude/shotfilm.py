"""Films from the exported GLB, no frame files: shotfilm.py <clip> <out dir> [res]
<clip>.mp4       six views at the clip's own speed, then at one fifth (front, victim's eye height, his right side, his left side, both three-quarters)
<clip>_<view>_<n>.png  every second key as a strip (only for Attack: every key); <clip>_path.png  muzzle and hands drawn as lines from front, right side, above and the victim's eye"""
import sys, subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from show import *
from PIL import Image, ImageDraw
CLIP, OUT = sys.argv[1], Path(sys.argv[2]); RES = int(sys.argv[3]) if len(sys.argv) > 3 else 420; OUT.mkdir(parents=True, exist_ok=True)
TS, WD = g.world(CLIP); dead = CLIP in ('Death', 'Dead'); low = [-60, 560, -330] if dead else [-30, 720, 90]; size = 2350 if dead else 1780
# name, azimuth, height angle, perspective distance (0 = parallel)
VIEWS = [('front', 0, 0, 0), ('victims eye', 0, -2, 2400), ('his right side', -90, 0, 0), ('his left side', 90, 0, 0), ('right three-quarter', -42, 8, 0), ('left three-quarter', 42, 8, 0)]
def cell(i, k, res):
    n, az, el, p = VIEWS[k]; im = Image.fromarray((np.clip(draw(sample(WD, i), az, el, low, size, res, 1, persp=p), 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); d.text((6, 4), f'{CLIP} {TS[i]:.3f} s  {n}' + ('   RELEASE' if CLIP == 'Attack' and abs(TS[i] - 1.05) < .004 else ''), fill=(255, 226, 60)); return np.asarray(im)
def page(i): c = [cell(i, k, RES) for k in range(6)]; return np.vstack([np.hstack(c[:3]), np.hstack(c[3:])])
def path():
    T = WD['Crossbow'] @ np.array([0, .03078, .42174, 1]); lines = [(T[:, :3] * 1000, '#ffc233')] + [(WD[f'B_{s}_Hand'][:, :3, 3] * 1000, c) for s, c in (('R', '#66ebff'), ('L', '#ff737a'))]; i0 = abs(TS - 1.05).argmin() if CLIP == 'Attack' else 0; cells = []; R = 900
    for n, az, el, p in (('front', 0, 0, 0), ('his right side', -90, 0, 0), ('above', 0, 89.9, 0), ('victims eye', 0, -2, 2400)):
        im = Image.fromarray((np.clip(draw(sample(WD, i0), az, el, low, 2100, R, 1, persp=p) * .55, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); A, E = np.radians([az, el]); rt = np.array([np.cos(A), np.sin(A), 0]); fw = np.array([-np.sin(A) * np.cos(E), np.cos(A) * np.cos(E), -np.sin(E)]); up = np.cross(rt, fw)
        for q, c in lines:
            v = xyz(q - np.array(low)); s = R / 2100 * (p / (p + v @ fw) if p else 1); pt = list(zip(R / 2 + v @ rt * s, R / 2 - v @ up * s)); d.line(pt, fill=c, width=2)
            for j, (x, y) in enumerate(pt): k = 7 if CLIP == 'Attack' and j == i0 else 2; d.ellipse((x - k, y - k, x + k, y + k), fill=c, outline='white' if k > 2 else None)
        d.text((8, 6), f'{CLIP}: {n}; yellow muzzle, blue right hand, red left hand; ring = release', fill='white'); cells.append(np.asarray(im))
    Image.fromarray(np.vstack([np.hstack(cells[:2]), np.hstack(cells[2:])])).save(OUT / f'{CLIP}_path.png')
if __name__ == '__main__':
    n = len(TS) - (CLIP in ('Walking', 'Walk2', 'Running', 'Sprint', 'Standing'))
    with ProcessPoolExecutor(8) as ex: pages = list(ex.map(page, range(n)))
    h, w = pages[0].shape[:2]; laps = 3 if n < len(TS) else 1; seq = [p for _ in range(laps) for p in pages] + [pages[-1]] * 20 + [p for p in pages for _ in range(5)]
    f = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p', str(OUT / f'{CLIP}.mp4')], stdin=subprocess.PIPE)
    for p in seq: f.stdin.write(p.tobytes())
    f.stdin.close(); f.wait(); path()
    if CLIP == 'Attack':
        for k in (0, 1, 2, 3):
            y, x = divmod(k, 3); fr = [p[y * RES:(y + 1) * RES, x * RES:(x + 1) * RES] for p in pages]
            for j in range(0, len(fr), 40): part = fr[j:j + 40]; part += [part[0] * 0] * (-len(part) % 10); Image.fromarray(np.vstack([np.hstack(part[r:r + 10]) for r in range(0, len(part), 10)])).resize((2600, 260 * (len(part) // 10))).save(OUT / f'Attack_{VIEWS[k][0].replace(" ", "_")}_{j // 40 + 1}.png')
    print(CLIP, n, 'keys done')
