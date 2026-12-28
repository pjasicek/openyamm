"""Native colours of each material (first look, standing sprites): dark, middle, light = 12th, 50th, 88th percentile by brightness, hex. native_colours.py"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
import native, numpy as np
B = dict(face=[(0, 88, 110, 33, 38), (1, 84, 94, 31, 37)], arm=[(0, 126, 148, 62, 76), (3, 42, 55, 62, 80), (4, 78, 90, 66, 82)], leg=[(0, 65, 80, 106, 128), (1, 60, 75, 104, 126), (2, 38, 50, 104, 125)], fist=[(0, 130, 145, 97, 109), (1, 128, 138, 97, 108)], beard=[(0, 88, 107, 45, 80), (1, 92, 108, 50, 78)], braid=[(4, 54, 59, 45, 84)],
         helmet=[(0, 88, 112, 10, 20), (1, 78, 100, 10, 20), (4, 45, 68, 10, 20)], band=[(0, 82, 116, 23, 27)], horn=[(0, 73, 88, 6, 16), (0, 112, 124, 4, 16), (4, 76, 88, 3, 16)], hide=[(0, 116, 140, 44, 58), (4, 74, 98, 44, 58), (2, 14, 52, 44, 50)], spikes=[(0, 56, 63, 33, 44), (0, 128, 139, 34, 45)],
         mail_body=[(0, 108, 120, 68, 88), (2, 34, 48, 70, 88), (4, 62, 72, 58, 80)], mail_skirt=[(0, 92, 112, 102, 118), (4, 50, 72, 108, 128)], mail_boot=[(0, 62, 80, 130, 139), (0, 112, 132, 140, 146)], belt=[(0, 103, 120, 90, 98), (2, 28, 45, 90, 98)], ring=[(0, 80, 98, 85, 100)], bracer=[(0, 141, 150, 82, 93), (1, 118, 130, 80, 92), (2, 4, 16, 86, 100)], violet=[(0, 82, 105, 124, 131), (1, 52, 66, 54, 62)], lining=[(0, 76, 86, 104, 116), (1, 106, 116, 113, 122)], boot=[(0, 64, 74, 145, 162), (0, 114, 130, 148, 162), (1, 90, 110, 145, 162)], stock=[(0, 28, 42, 108, 150), (2, 22, 40, 92, 135)], limb=[(0, 5, 24, 133, 146), (0, 40, 58, 135, 147)])
for k, L in B.items():
    c = []
    for s, x0, x1, y0, y1 in L: a = np.asarray(native.sprite(f'sa{s}', 0))[y0:y1, x0:x1].reshape(-1, 4); c.append(a[a[:, 3] > 0, :3].astype(float))
    c = np.vstack(c); l = c @ [.2126, .7152, .0722]; o = c[np.argsort(l)]; n = len(o); q = lambda p: np.median(o[max(0, int(p * n) - n // 14):int(p * n) + n // 14 + 1], 0).astype(int); print(f'{k:11s}', *('#%02X%02X%02X' % tuple(q(p)) for p in (.12, .5, .88)), 'mean #%02X%02X%02X' % tuple(c.mean(0).astype(int)), 'n', n)
