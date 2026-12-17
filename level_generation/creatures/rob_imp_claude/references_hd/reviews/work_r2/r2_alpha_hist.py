from PIL import Image
import numpy as np

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/'
for f in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(ROOT + f + '.png').convert('RGBA'))[:, :, 3].astype(int)
    bins = [0, 1, 16, 64, 128, 200, 240, 250, 254, 255, 256]
    h, _ = np.histogram(a, bins=bins)
    print(f, dict(zip([str(b) for b in bins[:-1]], h.tolist())))
    # stray components outside main bbox region: max alpha in rows < 48 or > 976
    print('   max alpha outside y48..976:', int(max(a[:48].max(), a[977:].max())),
          ' cols <200 or >1336:', int(max(a[:, :200].max(), a[:, 1337:].max())))
