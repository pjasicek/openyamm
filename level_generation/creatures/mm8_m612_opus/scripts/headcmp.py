"""Head of the standing pose beside the native bitmaps at one scale (7.746 mm per native pixel): headcmp.py -> work/tmp/headcmp.png"""
from stand import *
from strip import *
R, root, t, d, g = standing(); p = r.fk(R, root); S = 12; px = .007746; n = 72; c = []; N = []; hz = 1.50
for v, az in enumerate((0, 45, 90, 135, 180)):
    a = math.radians(az); h = p[0, ix['B_Head']] + R[0, ix['B_Head']] @ BR[ix['B_Head']].T @ A(0, -.02, .07)
    c += cells(r, R, root, [0], az, 0, at=(h[0], h[1], hz), size=n * px, res=n * S // 2, wh=1., floor=False)
    im = Image.open(P / f'review/lead_native/raw/m612sa{v}_a.png').convert('RGBA'); al = np.asarray(im)[:, :, 3] > 0; ys = np.flatnonzero(al.any(1)); fl = ys.max() + 1; top = ys.min(); xs = np.flatnonzero(al[top + 14:top + 45].any(0)); cx = int((xs.min() + xs.max()) / 2); cy = int(fl - hz / px); bg = Image.new('RGBA', im.size, (45, 48, 54, 255)); bg.alpha_composite(im); N.append(np.asarray(bg.convert('RGB').crop((cx - n // 2, cy - n // 2, cx + n // 2, cy + n // 2)).resize(c[0].shape[1::-1], 0)) / 255.)
for q in c + N: q[::S // 2 * 10] = q[::S // 2 * 10] * .6 + .25; q[:, ::S // 2 * 10] = q[:, ::S // 2 * 10] * .6 + .25
rast.sheet(c + N, 5, P / 'work/tmp/headcmp.png')
