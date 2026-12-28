"""Rounded grey plate shoe of the native bitmaps (23 cm long, broad, blunt), sculpted; hidden shaft up to 20 cm. -> work/s_shoes.npz"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sdf import *; import skel
P = Path(__file__).resolve().parents[1]; a = skel.J['ankle']; x = a[0]; H = .0016; F = Field((x - .085, -.20, -.01), (x + .085, .11, .23), H)
F.add(ell((x + .004, -.082, .030), (.0590, .0720, .0400))).add(ell((x, .030, .034), (.0440, .0480, .0450)), k=.03).add(ell((x + .002, -.030, .052), (.0430, .0640, .0400)), k=.03)
F.add(tube([(x, .024, .05), (x, .022, .10), (x, .018, .215)], [.0420, .0400, .0450]), k=.03); F.both(half((0, 0, -1), -.0005), k=.004)
for y, d in ((-.108, 1), (-.076, 1), (-.044, 1)): F.groove(tube([(x + .068 * s, y + .020 * abs(s) - .012, z) for s, z in ((-1.0, .010), (-.8, .046), (-.4, .072), (0, .080), (.4, .072), (.8, .046), (1.0, .010))], .0016, 40), .0024, .0040)          # laps of the foot plates
F.groove(tube([(x + .0665 * s, .0 - .149 * c, .0105) for s, c in ((-.7, -.35), (-.72, .3), (-.9, .55), (-.72, .88), (0, 1.04), (.76, .88), (.94, .55), (.76, .3), (.72, -.35))], .0022, 60), .0020, .0036); F.noise(.0009, .03, 3).noise(.0005, .010, 4)
v, f = F.mesh(); np.savez_compressed(P / 'work/s_shoes.npz', names=np.array(['Shoe.L']), **{'Shoe.L_v': v, 'Shoe.L_f': f}); print(len(f))
