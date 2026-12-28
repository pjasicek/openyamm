"""Mine (game mesh) in Standing beside the native bitmap and the installed model, five views at equal height -> review/stopB/clay/1_body_five_views.png"""
from stand import *
from strip import *
from oldglb import Glb
R, root, t, d, g = standing(); G = Glb('/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm8/models/mm8_m612.glb'); X, F, _ = G.verts('Standing', 0.); print('installed height', np.ptp(X[:, 2])); X = X * 1.7041 / np.ptp(X[:, 2]); X[:, 2] -= X[:, 2].min(); X[:, :2] -= X[:, :2].mean(0)
rows = [[], [], []]; S = 256 * .007746
for v, az in enumerate((0, -45, -90, -135, 180)):
    rows[1] += cells(r, R, root, [0], az, 0, at=(0, 0, .86), size=S, res=700, wh=.95, floor=False, label='new '); rows[2].append(rast.view(X, F, np.full((len(F), 3), .62), az, 0, (0, 0, .86), S, 700, wh=.95, ss=2)[:, :, :3])
    im = Image.open(P / f'review/lead_native/raw/m612sa{v}_a.png').convert('RGBA'); al = np.asarray(im)[:, :, 3] > 0; fl = np.flatnonzero(al.any(1)).max() + 1; cx = int(np.flatnonzero(al.any(0))[[0, -1]].mean()); bg = Image.new('RGBA', (512, 512), (45, 48, 54, 255)); bg.alpha_composite(im, (256 - cx, 256 + 239 - fl - 110)); w = int(256 * .95); c0 = 256; top = 256 + 239 - 110 - 256 + 17 - 6; rows[0].append(np.asarray(bg.convert('RGB').crop((c0 - w // 2, top, c0 - w // 2 + w, top + 256)).resize(rows[1][0].shape[1::-1], 0)) / 255.)
rast.sheet([x[:rows[1][0].shape[0], :rows[1][0].shape[1]] for q in rows for x in q], 5, P / 'review/stopB/clay/1_body_five_views.png')
