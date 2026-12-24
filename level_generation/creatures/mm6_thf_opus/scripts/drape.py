"""Step 1d: the cloak falls over the standing man. Writes work/drape.npz: particles, pattern coordinates, faces. Run with claude_shared/gltf_venv."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); import numpy as np
from clothlib import *
B = build(); E = edges(B); i, j = B['i'], B['j']; u, v = i / NU, j * DV; a = 2 * np.pi * u - np.pi / 2; per = W(v)
asp = np.interp(v, [0, .1, .3, .5, 1.5], [1, 1.15, 1.45, 1.5, 1.45]); rb = per / (2 * np.pi) / np.sqrt((asp ** 2 + 1) / 2); z = np.interp(v, [0, .16, .5, 1.5], [NZ + .01, NZ + .015, NZ - .16, NZ - 1.12]); x0 = np.stack([asp * rb * np.cos(a), rb * np.sin(a) + .015, z], 1)
pins = np.nonzero(j <= 1)[0]; w = np.ones(len(i)); w[pins] = 0; rg = ring(u); out = rg - [0, -.012, 0]; out[:, 2] = 0; out /= np.linalg.norm(out, axis=1)[:, None]; tg = np.where(j[:, None] == 0, rg, rg + out * .0095 + [0, 0, -.0125]); x0[pins] = tg[pins]
CN = cones(); cf = np.array([[*a_, ra, *b_, rb_] for _, a_, ra, _, b_, rb_, _ in CN]); F = int(sys.argv[1]) if len(sys.argv) > 1 else 240; cf = np.repeat(cf[None], F, 0); print('particles', len(i), 'edges', len(E[0]), flush=True)
ap, at, _ = anchors(B); n = len(i); E = with_anchors(E, n, ap); x0 = np.r_[x0, at]; w = np.r_[w, np.zeros(len(ap))]; pins = np.r_[pins, n + np.arange(len(ap))]; tg = np.r_[tg[pins[:-len(ap)]], at]; mask = np.zeros(len(x0), 'u4'); mask[n:] = 2 ** 32 - 1
X = solve(x0, w, E, B['tri'], pins, np.repeat(tg[None], F, 0), cf, damp=3., mask=mask, tag='drape', sub=20)
np.savez_compressed(P / 'work/drape.npz', x=X[-1][:n], u=u, v=v, i=i, j=j, tri=B['tri'], quads=B['quads'], ix=B['ix']); X = X[:, :n]; s = X[-1]; print('moved last 30 frames mm', np.linalg.norm(X[-1] - X[-30], axis=1).max() * 1000, 'width', s[:, 0].min(), s[:, 0].max(), 'depth', s[:, 1].min(), s[:, 1].max(), 'low', s[:, 2].min())
