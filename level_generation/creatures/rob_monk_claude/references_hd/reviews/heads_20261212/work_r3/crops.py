from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
WORK = ROOT + 'rob_monk_claude/references_hd/reviews/heads_20261212/work_r3/'


def crop(path, box, out, scale=1):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (60, 60, 60, 255))
    bg.alpha_composite(im)
    c = bg.crop(box).convert('RGB')
    if scale != 1:
        c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
    c.save(WORK + out)
    print(out, im.size)


crop(ROOT + 'rob_monk_claude/references_hd/head/tier_c/02_back.png', (520, 1020, 740, 1140), 'c_back_tips.png', 4)
for t, sub in (('A', ''), ('C', 'tier_c/')):
    for v in ('01_front', '03_left'):
        p = ROOT + 'rob_monk_claude/references_hd/' + sub + v + '.png'
        im = Image.open(p)
        print(t, v, im.size)
