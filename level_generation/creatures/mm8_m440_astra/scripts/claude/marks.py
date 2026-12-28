"""The two places the user marked, measured alike on the old GLB, the new GLB and the side sprite (Standing 0, mm, equal height 1465).
back: how far the back lies under the top of the helmet, 20/50/90/130 mm behind the helmet. front: foremost point near the middle line by height (no spikes: they sit at x 130 and more)."""
from pathlib import Path
src = (Path(__file__).with_name('before_after.py')).read_text().split("O = P / 'review/claude/fixes'")[0]; __file__ = str(Path(__file__)); exec(src)
sp = np.asarray(sprite('m440sa2', 1465))[:, :, 3] > 128; top = np.where(sp.any(0), sp.argmax(0), 9999); hx = np.where(sp[60:110].any(0))[0].min(); print('sprite back under the helmet top:', [int(top[hx - d - 8:hx - d + 8].min()) for d in (20, 50, 90, 130)])
for k, g in G.items():
    v, f, n, bone = g.pose('Standing', 0); own = np.array([g.N[j]['name'] for j in g.J])[g.Jn[np.arange(len(g.V)), g.W.argmax(1)]]; b_ = np.array([(i, j, 12 - i - j) for i in range(13) for j in range(13 - i)]) / 12; v, own = np.einsum('kc,fcx->fkx', b_, v[f]).reshape(-1, 3), np.repeat(own[f[:, 0]], len(b_))
    H = v[:, 1].max(); q = v * 1465 / H; head = own == 'B_Head'; hz = q[head & (q[:, 1] > 1355) & (q[:, 1] < 1405)][:, 2].min(); r = [1465 - q[(abs(q[:, 2] - hz + d) < 8)][:, 1].max() for d in (20, 50, 90, 130)]; trunk = np.char.startswith(own, 'B_Spine') | (own == 'B_Pelvis')
    fr = [q[trunk & (abs(q[:, 0]) < 60) & (abs(q[:, 1] - y) < 20)][:, 2].max() for y in range(840, 1161, 40)]; print(k, 'height %.0f' % H, 'back under the helmet top:', [round(float(x)) for x in r], '| front z at y 840..1160 step 40:', [round(float(x)) for x in fr])
