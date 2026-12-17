from pathlib import Path
from PIL import Image

N = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')
M = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd/prop_glaive')
P = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/props')


def avg(path, box, composite=False):
    im = Image.open(path).convert('RGBA')
    c = im.crop(box)
    px = [p for p in c.getdata() if p[3] > 200]
    if not px:
        return None
    n = len(px)
    return tuple(round(sum(p[i] for p in px) / n) for i in range(3))


# native ac2 (native px): blade body, upper dark shaft, pale shaft, butt cap, collar
ac2 = N / 'xm1207/attack/xm1207ac2.png'
print('native blade', avg(ac2, (235, 50, 250, 60)))
print('native upper shaft', avg(ac2, (170, 120, 175, 125)))
print('native pale shaft', avg(ac2, (60, 220, 66, 226)))
print('native butt cap', avg(ac2, (6, 252, 12, 258)))
# master 02 (2048x1024)
m02 = M / '02_head_profile.png'
print('master blade', avg(m02, (400, 300, 500, 400)))
print('master fluke', avg(m02, (420, 560, 480, 640)))
print('master socket', avg(m02, (400, 462, 500, 480)))
print('master pale shaft', avg(m02, (50, 460, 200, 480)))
print('master collar', avg(m02, (262, 450, 285, 495)))
m01 = M / '01_profile_full.png'
print('master butt cap', avg(m01, (700, 460, 860, 480)))
tex = P / 'rob_soldier_glaive_v1_basecolor.png'
im = Image.open(tex)
print('tex size', im.size, im.mode)
cols = im.convert('RGB').getcolors(1 << 20)
cols.sort(reverse=True)
print('top tex colours', cols[:12])
