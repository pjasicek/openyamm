"""fixpics6.py: before and after pictures of F68 to F75, textured. Before = the version the reviewers saw (work/before_final1) or, for the grey ones, the shape before softplaces.py (work/tmp/bk27)."""
import sys
from tx_look import *
F_ = P / 'review/claude/fixes'; g = G('', GL / 'mm7_m438.glb'); fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
C_ = {'F68': ('Attack', 12, 'b', [('L_Forearm', 45, 0, (0, 0, 0), 280), ('L_Forearm', 0, -15, (0, 0, 0), 280), ('Neck', 0, 0, (0, 0, 20), 420), ('Neck', 180, 0, (0, 0, 20), 420)]),
      'F69': ('Standing', 0, 'a', [('R_Calf', 0, 0, (0, 0, -60), 460), ('R_Calf', 180, 0, (0, 0, -60), 460), ('R_Forearm', 0, 0, (0, 0, 0), 240), ('Spine1', -90, 0, (0, 0, 0), 420)]),
      'F70': ('Standing', 0, 'a', [('Neck', 0, 20, (0, 0, 0), 420), ('L_UpperArm', 180, 20, (-60, 0, 0), 320), ('R_UpperArm', 0, 30, (40, 0, 0), 320), ('Neck', 180, 10, (0, 0, 0), 420)]),
      'F71': ('Standing', 0, 'a', [('Sword', 0, 0, (0, -160, 30), 220), ('Sword', 20, 20, (0, -160, 30), 220), ('Sword', -20, -25, (0, -160, 30), 220), ('Pelvis', 30, 10, (110, -40, 60), 160)]),
      'F73': ('Standing', 0, 'a', [('Spine2', 0, 0, (0, 0, 0), 460), ('Spine2', 180, 0, (0, 0, 0), 460), ('Spine2', -40, 0, (0, 0, 0), 460), ('Head', 0, 0, (0, 0, 60), 330)])}
for tag, fold in (('before', W / 'before_final1/ready'), ('after', GL)):
    for n, (clip, fr, tier, V) in C_.items():
        if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
        g = G('', fold / 'mm7_m438.glb'); t, M, _ = mats(g, clip); j = int(np.abs(t - fr / 30).argmin()); m = Model(clip, j, tier, fold); im = Image.new('RGB', (1840, 460))
        for i, (jn, az, el, d, sp) in enumerate(V): im.paste(m.shot(az, el, (M[j][NAMES.index(jn)] @ np.r_[BIND['p'][NAMES.index(jn)] * 1000, 1])[:3] + d, sp, 460), (460 * i, 0))
        ImageDraw.Draw(im).text((8, 6), f'{n} {tag}', fill=(255, 220, 120), font=fo); im.save(F_ / f'{n}_{tag}.jpg', quality=88)
