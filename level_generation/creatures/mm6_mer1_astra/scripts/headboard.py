"""Head beside the native sprite at one scale from four sides (cap tops level), and the outline row by row in mm. headboard.py <out.png> [low] [state=<folder with parts>]
review/lead_native/head.png: 5 panels of 840 px, .8154 mm per pixel."""
from shot import *
MM = .8154; PAN = {'front': 0, 'qr': 1, 'right': 2, 'back': 4}; K = 1.4; WID = 430; LOW = 'low' in sys.argv; st = next((a[6:] for a in sys.argv if a.startswith('state=')), None)
import nb, shot
COL.update({'cap': (.30, .30, .29), 'band': (.36, .36, .35), 'hair': (.22, .12, .07), 'brow': (.20, .12, .07), 'collar': (.10, .15, .42), 'shirt': (.10, .15, .42), 'tunic': (.07, .20, .09), 'cloth': (.07, .20, .09), 'trim': (.32, .16, .05)})
def parts_(low):
    r = []
    for f in sorted((Path(st) if st else W / 'parts').glob('*.npz')):
        if f.stem in ('Club',) or (low and f.stem in ('Locks',)): continue
        d = np.load(f); r.append((d['lv'], d['lf'], d['lm']) if low and 'lv' in d else (d['v'], d['f'], d['m']))
    return r
ms = parts_(LOW); top = load('Cap').v[:, 2].max(); im = np.asarray(Image.open(P / 'review/lead_native/head.png').convert('RGB')).astype(float); bg = np.median(im[:40, :100].reshape(-1, 3), 0); rows, tab = [], []
def outline(mask, cx):                                     # left and right edge of the run that holds the middle, mm from it
    o = np.full((len(mask), 2), np.nan)
    for i, r in enumerate(mask):
        x = np.flatnonzero(r)
        if len(x): o[i] = x[0], x[-1]
    return o
for v, k in PAN.items():
    a = im[:, k * 840:(k + 1) * 840]; m = np.abs(a - bg).sum(2) > 45; y0 = int(np.argmax(m.sum(1) > 20)); m = m[y0:]; o = outline(m, 0); c = np.nanmean(o[15:60]); L = int(np.clip(c - WID / 2, 0, 840 - WID)); pic = a[y0:y0 + 330, L:L + WID]; pic = np.pad(pic, ((0, 330 - len(pic)), (0, 0), (0, 0)), mode='edge')
    H = 330; wm, hm = WID * MM / 1000, H * MM / 1000; d = np.array(DIR[v], float) * [1, 1, 0]; ctr = np.array([0, -.03, 0]); g = view(ms, d, box=None if 0 else (lambda r: (ctr @ r - wm / 2, ctr @ r + wm / 2, top - hm, top))(unit(np.cross(-unit(d), (0, 0, 1)))), h=int(H * K * 2), ao=10); g = small(g)
    sm = view([(q[0], q[1], 'eye') for q in ms], d, box=(lambda r: (ctr @ r - wm / 2, ctr @ r + wm / 2, top - hm, top))(unit(np.cross(-unit(d), (0, 0, 1)))), h=H, ao=0, bg=(0, 0, 0), plain=True).sum(2) > 3
    p2 = np.asarray(Image.fromarray(pic.astype('u1')).resize((g.shape[1], g.shape[0]), 0)); rows.append((p2, g)); q = outline(sm, 0); s = outline(m[:H, L:L + WID], 0); cs, cq = np.nanmean(s[15:60]), np.nanmean(q[15:60])
    tab.append((v, (s - cs) * MM, (q - cq) * MM))
save(vcat([hcat([r[0] for r in rows]), hcat([r[1] for r in rows])]), sys.argv[1])
print('mm below the cap top | per view: sprite left right | model left right | width sprite model'); 
for i in range(20, 300, 12): print(f'{i * MM:5.0f} ' + '  '.join(f'{v}: {s[i, 0]:5.0f}{s[i, 1]:5.0f} |{q[i, 0]:5.0f}{q[i, 1]:5.0f} |{s[i, 1] - s[i, 0]:4.0f}{q[i, 1] - q[i, 0]:4.0f}' for v, s, q in tab))
