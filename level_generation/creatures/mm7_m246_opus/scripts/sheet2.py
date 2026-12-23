"""Second look: one sheet, the head in three views under the master, the sword hand, plume and hair, arm, scabbard."""
import sys; sys.argv = ['x']
from pathlib import Path
src = Path(__file__).with_name('sheets.py').read_text().split("f, tq, l = cells")[0]; exec(src)
hd = cells('look2_head.png', 3); hh = cells('look2_headhigh.png', 3); ha = cells('look2_hand.png', 2); k = cells('look2_grip.png', 4); pl = cells('look2_plume.png', 3); ar = cells('look2_arm.png', 3); sc = cells('look2_scab.png', 3)
sheet('look2.png', [('HD master: front, three-quarter, profile', M('references_head', '00', '01', '02')), ('game mesh, no texture', hd), ('detailed surface (will be baked)', hh), ('sword hand, game mesh: back, thumb side; with the sword in Attack f0', [ha[0], ha[1], k[1]]), ('plume, hair, goatee: side, back quarter, back', pl), ('bare arm: front, outside, back', ar), ('scabbard: outside, back, three-quarter', sc)], 760, 600)
