"""trace_plot.py: path of the sword's tip, the sword hand and the free hand in Attack, seen from the front (victim), the side and above -> review/stopA/4_attack_paths.png"""
from motion import *
from PIL import Image, ImageDraw
c = np.load(P / 'work/clips.npz'); R, p = c['Attack|R'], c['Attack|p']; TIP = .056 + 61 * .00955; HIT = 23; tip = p[:, ix['Sword']] + R[:, ix['Sword']][:, :, 1] * TIP; pts = {'tip': (tip, (255, 90, 60)), 'sword hand': (p[:, ix['B_R_Hand']], (255, 210, 60)), 'free hand': (p[:, ix['B_L_Hand']], (90, 200, 255)), 'skull': (p[:, ix['B_Head']], (200, 200, 200))}
W = 760; im = Image.new('RGB', (3 * W, W), (32, 34, 38)); d = ImageDraw.Draw(im); k = 250
for i, (n, a, b, sa, sb, oy) in enumerate((('from the front (victim)', 0, 2, 1, 1, 0.), ('from his right side, victim to the right', 1, 2, -1, 1, 0.), ('from above, victim at the top', 0, 1, 1, -1, 1.1))):
    q = lambda v: (i * W + W / 2 + sa * v[a] * k - (120 if a == 1 else 0), W - 60 - (sb * v[b] + oy) * k); d.text((i * W + 10, 8), n, fill=(255, 255, 255)); z = q(np.zeros(3)); d.line([(i * W, z[1]), ((i + 1) * W - 4, z[1])], fill=(70, 74, 80))
    for m, (v, col) in pts.items():
        d.line([q(x) for x in v], fill=col, width=2)
        for f in range(0, len(v)): x, y = q(v[f]); r = 7 if f == HIT else 3; d.ellipse([x - r, y - r, x + r, y + r], fill=col if f != HIT else (255, 255, 255), outline=col)
        if m == 'tip': [d.text((q(v[f])[0] + 6, q(v[f])[1] - 6), str(f), fill=(230, 230, 230)) for f in (0, 5, 8, 10, 14, 17, 19, 20, 21, 22, 23, 24, 25, 27, 32)]
[d.text((14 + j * 110, 26), m, fill=col) for j, (m, (_, col)) in enumerate(pts.items())]; d.text((14, 44), 'white dots: frame 23, the hit', fill=(255, 255, 255)); (P / 'review/stopA').mkdir(exist_ok=True); im.save(P / 'review/stopA/4_attack_paths.png')
