from PIL import Image, ImageDraw, ImageOps, ImageChops

D = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/references_hd/head/'
W = D + 'reviews/work_r1/'


def load(n):
    return Image.open(D + n + '.png').convert('RGBA')


# 1) side by side front | 03 | 04 with guide lines at front feature heights
lines = {'ear tip': 497, 'eye': 545, 'nose base': 665, 'mouth': 728, 'chin': 870, 'skull top': 208}
views = ['01_front', '03_left', '04_right', '00_three_quarter']
s = 0.6
t = int(1254 * s)
img = Image.new('RGBA', (t * len(views), t), (120, 120, 120, 255))
for i, n in enumerate(views):
    img.alpha_composite(load(n).resize((t, t)), (i * t, 0))
dr = ImageDraw.Draw(img)
for name, y in lines.items():
    dr.line([(0, y * s), (img.width, y * s)], fill=(0, 255, 255, 255), width=1)
    dr.text((4, y * s - 12), name, fill=(255, 255, 0, 255))
img.convert('RGB').save(W + 'front_profile_lines.png')

# 2) 03 vs mirrored 04 difference overlay (red = 03, cyan = 04 mirrored)
a = load('03_left').split()[3]
b = ImageOps.mirror(load('04_right')).split()[3]
z = Image.new('L', a.size, 0)
Image.merge('RGB', (a, b, b)).resize((627, 627)).save(W + 'profiles_mask_overlay.png')
# blended
bl = Image.blend(load('03_left').convert('RGB'), ImageOps.mirror(load('04_right')).convert('RGB'), 0.5)
bl.resize((627, 627)).save(W + 'profiles_blend.png')
# 3) front vs mirrored back silhouette
a = load('01_front').split()[3]
b = ImageOps.mirror(load('02_back')).split()[3]
Image.merge('RGB', (a, b, b)).resize((627, 627)).save(W + 'front_back_mask_overlay.png')
