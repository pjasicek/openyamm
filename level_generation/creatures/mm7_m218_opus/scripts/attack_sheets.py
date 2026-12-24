"""Before and after of the attack, textured, from the two GLBs: attack_sheets.py <new.glb> [front,side,quarter,back | all=<view> | close=<joint>] -> review/attack_fix/. Front is seen by the victim (perspective, 3.2 m in front of him)."""
import inspect, sys, textwrap
import gv
from gv import *
NEW = Path(sys.argv[1]); OLD = P.parents[2] / 'assets_source/worlds/mm7/models/mm7_m218.glb'; what = sys.argv[2] if len(sys.argv) > 2 else 'front,side,quarter'; OUT_ = P / 'review/attack_fix'; OUT_.mkdir(parents=True, exist_ok=True)
src = textwrap.dedent(inspect.getsource(View.draw)); a_ = "s.T.trace(o, np.tile(-d, (len(o), 1)), 8., 1)"; assert a_ in src
exec(src.replace('def draw(s,', 'def pdraw(s, dist,').replace(a_, "s.T.trace(np.repeat((np.asarray(at, float) + dist * d)[None], len(o), 0), nrm(o - 4 * d - (np.asarray(at) + dist * d)), 8., 1)"), vars(gv)); pdraw = gv.pdraw
def view(path): gv.G = path; gv.S_ = P / 'export/mm7_m218_spear_opus.glb'; return View(0)
VIEW = dict(back=(180, 5, (0, -.2, .95), 2.2, 430, 500), front=(0, 4, (.10, 0, .82), 2.6, 430, 560), side=(90, 3, (0, -.45, .95), 2.2, 640, 460), quarter=(320, 5, (0, -.42, .98), 2.2, 520, 500))
def shot(v, name, t, k=1.):
    az, el, at, size, w, h = VIEW[name]; w, h = int(w * k), int(h * k)
    im = pdraw(v, 3.2, 'Attack', t, az, el, at, size, h, w) if name == 'front' else v.draw('Attack', t, az, el, at, size, h, w); im = Image.fromarray(im); ImageDraw.Draw(im).text((6, 4), f'{t:.2f} s', fill=(255, 255, 0)); return im
def grid(rows, f):
    w, h = rows[0][0].size; s = Image.new('RGB', (w * max(map(len, rows)), h * len(rows)))
    for y, r in enumerate(rows): [s.paste(im, (x * w, y * h)) for x, im in enumerate(r)]
    s.save(OUT_ / f, optimize=True); print(OUT_ / f, s.size)
if __name__ == '__main__':
    new = view(NEW)
    if what.startswith('all='):
        n = what[4:]; T = np.arange(47) / 30
        for q in range(0, 47, 16): t = T[q:q + 16]; r = [shot(new, n, min(x, 46 / 30)) for x in t]; grid([r[:8], r[8:]], f'all_{n}_{q // 16 + 1}.png')
    elif what.startswith('close='):
        sys.path.insert(0, str(P / 'scripts')); c = np.load(P / 'work/clips.npz'); r_ = np.load(P / 'work/frozen/rig.npz'); j = [str(x) for x in r_['joints']].index('B_' + what[6:]); rows = []
        for az in (0, 60, 150): rows.append([Image.fromarray(new.draw('Attack', f / 30, az, 5, tuple(c['attack|p'][f, j]), .75, 480, 480)) for f in (8, 13, 18, 22, 24, 26, 29, 33, 37)])
        grid(rows, f'close_{what[6:]}.png')
    else:
        old = view(OLD); T = [f / 30 for f in (6, 10, 15, 21, 23, 24, 26, 29)]      # .77 s is the installed blow, .87 s the new one
        for n in what.split(','): grid([[shot(old, n, min(t, 1.4)) for t in T], [shot(new, n, t) for t in T]], f'before_after_{n}.png')
