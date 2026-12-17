from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r2/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
box = (420, 400, 820, 800)
for tag in ('A', 'C'):
    im = Image.open(W + f'edges_{tag}_01_front.png').crop(box).resize((800, 800), Image.NEAREST)
    im.save(W + f'crop_edges_{tag}.png')
b = Image.open(BASE + '01_front.png').convert('RGBA')
bg = Image.new('RGBA', b.size, (0, 0, 0, 255))
bg.alpha_composite(b)
bg = bg.convert('RGB')
for tag, d in (('A', A), ('C', C)):
    p = Image.open(d + '01_front.png').convert('RGB')
    Image.blend(bg, p, 0.5).crop(box).resize((800, 800), Image.LANCZOS).save(W + f'crop_blend_{tag}.png')
bg.crop(box).resize((800, 800), Image.LANCZOS).save(W + 'crop_base.png')
