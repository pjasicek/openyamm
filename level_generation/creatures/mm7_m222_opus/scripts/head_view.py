"""The bare head with its strokes, eyeballs and round irises beside the master, same scale: head_view.py [out.png]. Quick look while the face is shaped."""
import sys
import numpy as np
from PIL import Image
import clay_paint, fast, headgear
from shapes import *
K = Skin(); m = (K.V[K.f][:, :, 2] > 1.30).all(1); f = K.f[m]; ev, ef = headgear.eyeballs(K); ef = tri(ef); v = np.vstack([K.V, ev]); F = np.vstack([f, ef + len(K.V)]); col = np.tile([.46, .40, .36], (len(F), 1)); e_ = np.arange(len(F)) >= len(f); v, F, col, N = clay_paint.painted(clay_paint.Paint(K), v, F, col, e_, times=1); H = 760; mm = .26; z = K.EZ; rows = [[], []]
for k, (pic, ex, ey, px, az) in enumerate((('00_front', 627, 622, 2965, 0), ('01_three_quarter', 700, 572, 2700, -46), ('02_profile', 800, 628, 3272, -90))):
    im = Image.open(P / 'references_head' / (pic + '.png')).convert('RGBA'); im = Image.alpha_composite(Image.new('RGBA', im.size, (90, 96, 104, 255)), im).convert('RGB'); h = mm * px; im = im.crop((int(ex - h / 2), int(ey - h * .42), int(ex + h / 2), int(ey + h * .58))).resize((H, H), 3); rows[0].append(np.asarray(im) / 255.); u = fast.view_axes(az, 0)[1]
    rows[1].append(fast.draw(v, F, col, az, 0, np.array([0, -.062 if k == 2 else -.075, z]) - u * mm * .08, mm, H, 2, N=N))
near = []
for (pic, ex, ey, px, az), at in ((('00_front', 627, 622, 2965, 0), [0, -.09, z - .033]), (('01_three_quarter', 700, 572, 2700, -46), [.0, -.09, z - .033])):
    im = Image.open(P / 'references_head' / (pic + '.png')).convert('RGB'); h = .13 * px; cy = ey + .033 * px; near.append(np.asarray(im.crop((int(ex - h / 2), int(cy - h / 2), int(ex + h / 2), int(cy + h / 2))).resize((1140, 1140), 3)) / 255.); near.append(fast.draw(v, F, col, az, 0, np.array(at), .13, 1140, 2, N=N))
fast.save([near], P / 'work/clay/head_near.png')
fast.save(rows, sys.argv[1] if len(sys.argv) > 1 else P / 'work/clay/head_view.png')
