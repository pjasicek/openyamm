"""fixpics2.py: before/after pictures of F17 to F19 and F21 (found by numbers in the first round). Before = the clips of work/approved.npz on the present body."""
from importlib import util; from pathlib import Path
src = Path(__file__).with_name('films_claude.py').read_text().split('V6 =')[0]; exec(compile(src, str(Path(__file__).with_name('films_claude.py')), 'exec'))
X = P_ / 'review/claude/fixes'; W_ = ns['world']
def duo(n, a, b): a.save(X / f'F{n}_before.jpg', quality=86); b.save(X / f'F{n}_after.jpg', quality=86); print('F', n, a.size)
def floor(m):                                              # corpse from the side, the floor as a line
    w = scene(m); im = pic(draw(w, -90, res=900, at=(0, -.1, .25), size=1.9)); y = int(450 + .25 / 1.9 * 900); d = ImageDraw.Draw(im); d.line((0, y, 900, y), fill='red', width=2); return im.crop((0, 250, 900, 700))
duo(17, floor(W_('Dead')[0]), floor(matrices('Dead')[0]))
def over(M, idx):                                          # stand: the outlines of several moments in one picture
    o = Image.new('RGB', (700, 900), BG); px = np.zeros((900, 700, 3)); 
    for k, i in enumerate(idx): _, h, _, _ = draw(scene(M[i]), 0, res=900, buffers=True, at=(0, 0, 1.05), size=1.5); b = (h >= 0)[:, 100:800]; e = b & ~(np.roll(b, 2, 0) & np.roll(b, -2, 0) & np.roll(b, 2, 1) & np.roll(b, -2, 1)); px[e] = [(255, 220, 90), (120, 220, 255), (255, 130, 130), (150, 255, 150)][k]
    return Image.fromarray(np.where(px.any(2)[..., None], px, np.array(BG if isinstance(BG, tuple) else (24, 26, 34))).astype('u1'))
A = W_('Standing'); B_ = matrices('Standing'); duo(18, over(A, [0, len(A) // 4, len(A) // 2, 3 * len(A) // 4]), over(B_, [0, 15, 30, 90]))
def steps(M, k):                                           # millimetres per frame of one joint
    p = M[:, ids.index('B_' + k), :3, 3]; return np.linalg.norm(np.diff(p, axis=0), axis=1)
def graph(s, title):
    im = Image.new('RGB', (900, 420), BG); d = ImageDraw.Draw(im); n = len(s); y = lambda q: 380 - q / 200 * 330; [d.line((60, y(g), 880, y(g)), fill=(70, 74, 82)) for g in (0, 50, 100, 150, 200)]; [d.text((10, y(g) - 9), str(g), font=font(15), fill='wheat') for g in (0, 50, 100, 150, 200)]; p = [(60 + 820 * i / (n - 1), y(min(q, 200))) for i, q in enumerate(s)]; d.line(p, fill=(255, 220, 90), width=3); d.text((60, 8), f'{title}: right hand, mm per frame; last step {s[-1]:.1f}', font=font(17), fill='white'); return im
duo(19, graph(steps(W_('Hit'), 'R_Hand'), 'Hit before'), graph(steps(matrices('Hit'), 'R_Hand'), 'Hit now'))
import shot, os; from nb import load, tris, unit
c = load('Cap'); f = np.array(c.lf); v_ = c.lv; cnt = np.bincount(f[f >= 0], minlength=len(v_)); tips = np.flatnonzero(cnt >= 20); lid = tips[v_[tips, 2].argmin()]; inside = (f == lid).any(1); print('closing triangles', inside.sum())
hd = [(load(k).lv, load(k).lf, k2) for k, k2 in (('Skin', 'skin'), ('Hair', 'hair'))]; shot.CULL = True
def cap(fc): return Image.fromarray(shot.small(shot.view([(v_, fc, 'collar')], (-.5, -.7, -.9), center=(0, -.02, 1.70), wide=.26, h=1000)))
duo(21, cap(f[~inside]), cap(f))
