"""Outline of the game mesh over the sprite at equal height -> work/tmp/overlay.png. overlay.py [H]"""
import sys; sys.argv = sys.argv[:1] + ['none']
exec(open(__file__.replace('overlay.py', 'boards.py')).read().split("if go('shape')")[0])
H, W, S = 1250, 1150, 2.0; z = S / 2 - .05; out = []; bg = (0, 0, 0)
for i, (a, t) in enumerate(A5):
    im = native(i, H, W, S, .05).copy(); o = view(X0[0], X0[1], (1, 1, 1), a, 0, (0, -.14, z), S, H, wh=W / H, bg=bg, cull=False); m = o.sum(2) > .15; e = m & ~(np.roll(m, 2, 0) & np.roll(m, -2, 0) & np.roll(m, 2, 1) & np.roll(m, -2, 1)); g = lab(view(X0[0], X0[1], X0[2], a, 0, (0, -.14, z), S, H, wh=W / H, cull=True), t); im[e] = (255, 60, 40); out.append(np.concatenate([im, g]))
Image.fromarray(np.concatenate(out[:3], 1)).save(P / 'work/tmp/overlay_a.png'); Image.fromarray(np.concatenate(out[3:], 1)).save(P / 'work/tmp/overlay_b.png')
