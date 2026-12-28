"""beside.py <out.png> x0,x1,y0,y1 az[,az...] [npz=] [k=px per mm] [role= frame= sprite=] : the native sprite, the model and the model with the sprite's outline in red, same scale, both standing on the same feet.
Every frame is drawn in the scale of the standing one; sx= moves the sprite sideways (mm).
Grid every 50 mm (thick every 100): height over the floor and distance across from the middle of the feet. `hide=ArmR,PalmR,...` leaves parts of the model away (sprite unchanged)."""
import sys
sys.argv, args = sys.argv[:1], sys.argv[1:]
from posed import *
from tint import colours
opt = dict(a.split('=', 1) for a in args if '=' in a); pos = [a for a in args if '=' not in a]; x0, x1, y0, y1 = (float(q) for q in pos[1].split(',')); azs = [int(q) for q in pos[2].split(',')]; k = float(opt.get('k', 1.3)); H = float(opt.get('H', 1465.)); role = opt.get('role', 'Standing'); fr = int(opt.get('frame', 0)); base = opt.get('sprite', 'm440sa')
d = dict(np.load(opt.get('npz', P / 'work/c/M440.npz'))); v = pose(d, role, fr); f = d['f']; f = np.vstack([f[:, :3], f[:, [2, 3, 0]]]) if f.shape[1] == 4 else f; hide = [q for q in opt.get('hide', '').split(',') if q]
nrm = fit.turned(d['n'], d['j'], d['w'], clip(role)[1][fr]) if 'n' in d else normals(v, f)[0]; col = colours(d['mat'], .3) if 'mat' in d else np.full((len(f), 3), .6)
if hide: keep = ~np.isin(d['parts'].astype(str)[f[:, 0]], hide); f, col = f[keep], (col[keep] if len(col) == len(keep) else col)
if opt.get('club', '1') == '1' and not hide: cv, cf = club(role, fr); f = np.vstack([f, cf + len(v)]); v = np.vstack([v, cv]); nrm = np.vstack([nrm, normals(cv, cf)[0]]); col = np.vstack([col, np.tile([.5, .46, .42], (len(cf), 1))])
W, T = int((x1 - x0) * k), int((y1 - y0) * k); rows = []; body = pose(d, role, fr)
def native(name, az):
    """views 0 to 4 are drawn; 5 to 7 are 3 to 1 mirrored, as in the game (club and spikes change sides)"""
    q = az // 45 % 8; im = Image.open(P.parent / f'mm8_m440/native_variants/{name}{min(q, 8 - q)}_441.png').convert('RGBA'); return im.transpose(Image.FLIP_LEFT_RIGHT) if q > 4 else im
def grid(im):
    g = ImageDraw.Draw(im)
    for x in range(int(np.ceil(x0 / 50)) * 50, int(x1) + 1, 50): g.line(((x - x0) * k, 0, (x - x0) * k, T), fill=(90, 90, 200) if x % 100 else (30, 30, 160)); g.text(((x - x0) * k + 2, 2), str(x), fill=(0, 0, 0))
    for y in range(int(np.ceil(y0 / 50)) * 50, int(y1) + 1, 50): g.line((0, T - (y - y0) * k, W, T - (y - y0) * k), fill=(90, 90, 200) if y % 100 else (30, 30, 160)); g.text((2, T - (y - y0) * k + 1), str(y), fill=(0, 0, 0))
    return im
for az in azs:
    sp = native(base, az); sp = sp.crop(sp.getbbox()); a = np.asarray(sp); al = a[..., 3] > 128; st_ = native('m440sa', az).getbbox(); s = H / (st_[3] - st_[1]); low = np.flatnonzero(al[int(a.shape[0] * .9):].any(0)); fx = (low.min() + low.max() + 1) / 2 + float(opt.get('sx', 0)) / s          # one sprite pixel is s mm
    X_, Y_ = np.meshgrid(x0 + (np.arange(W) + .5) / k, y1 - (np.arange(T) + .5) / k); ix_, iy = np.floor(X_ / s + fx).astype(int), np.floor(a.shape[0] - Y_ / s).astype(int); ok = (ix_ >= 0) & (ix_ < a.shape[1]) & (iy >= 0) & (iy < a.shape[0]); m = np.zeros((T, W), bool); m[ok] = al[iy[ok], ix_[ok]]; pic = np.full((T, W, 3), 175, 'u1'); pic[m] = a[iy[m], ix_[m], :3]
    r = np.radians(az); hx = A([np.cos(r), 0, np.sin(r)]); fb = body[body[:, 1] < 60] @ hx; c = hx * ((fb.max() + fb.min()) / 2 - float(opt.get('dx', 0)) + (x0 + x1) / 2); c[1] = (y0 + y1) / 2; im = draw(v, f, az, c, x1 - x0, (W, T), frgb=col, nrm=nrm); o = np.asarray(im).copy(); e = m & ~(np.roll(m, 2, 0) & np.roll(m, -2, 0) & np.roll(m, 2, 1) & np.roll(m, -2, 1)); o[e] = (255, 30, 30)
    rows.append(np.hstack([np.asarray(grid(Image.fromarray(np.clip(pic * 1.25, 0, 255).astype('u1')))), np.asarray(grid(im)), o]))
Image.fromarray(np.vstack(rows)).save(pos[0])
