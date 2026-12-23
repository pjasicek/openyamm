"""bob_film.py frames <tag> <glb> | sheet: the run from the front and the side at 16 points of the cycle, starting with the left foot foremost; the line stands at the head's mean place.
-> work/bob/f_<tag>.npy, then review/bob_front.png, bob_side.png, bob_film.gif (original | installed | candidate)."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; O = P / 'work/bob'; N = 16; TG = [('original', 'old'), ('installed', 'inst'), ('candidate', 'cand')]
if sys.argv[1] == 'frames':
    tag, f = sys.argv[2:4]; sys.path.insert(0, str(P.parent / 'opus_wave')); import sway; Q, T = sway.pose(f, 'Jog', 48); h = np.array([q['B_Head'] for q in Q])[:48]; ft = np.array([q['B_L_Foot'] for q in Q])[:48]; k0 = int(ft[:, 2].argmax()); H = h[:, 1].mean(); m = h.mean(0); src = (P / 'work/lodpic.py').read_text(); src = src[:src.index('SP = A_[4:]')]; sys.argv = ['x', f, '', 'x']; ns = {'__file__': 'x', '__name__': 'x'}; exec(src, ns)
    out = []
    for az, at, size in ((0, np.array([m[0], 0, H * .62]), H * 1.55), (90, np.array([0, -m[2], H * .62]), H * 1.75)):
        out.append([(ns['draw']('Jog', ((k0 + 3 * i) % 48) / 48 * T, az, 2, at, size, 400) * 255).astype('u1') for i in range(N)])
    np.save(O / f'f_{tag}.npy', np.array(out)); print(tag, 'T', T, 'head height', H); sys.exit()
A = [(n, np.load(O / f'f_{t}.npy')) for n, t in TG]; line = lambda im: ImageDraw.Draw(im).line([(200, 0), (200, 400)], fill=(255, 230, 0), width=1)
for v, name in enumerate(('front', 'side')):
    im = Image.new('RGB', (8 * 300, 3 * 400))
    for r, (n, a) in enumerate(A):
        for i in range(8): t = Image.fromarray(a[v, 2 * i]); line(t); im.paste(t.crop((50, 0, 350, 400)), (i * 300, r * 400))
        ImageDraw.Draw(im).text((8, r * 400 + 6), n, fill=(255, 255, 0), font_size=26)
    im.save(P / f'review/bob_{name}.png')
fr = []
for i in range(N):
    im = Image.new('RGB', (1200, 800))
    for c, (n, a) in enumerate(A):
        for v in (0, 1): t = Image.fromarray(a[v, i]); v or line(t); im.paste(t, (c * 400, v * 400))
        ImageDraw.Draw(im).text((c * 400 + 8, 6), n, fill=(255, 255, 0), font_size=24)
    fr.append(im)
fr[0].save(P / 'review/bob_film.gif', save_all=True, append_images=fr[1:], duration=40, loop=0); print('ok')
