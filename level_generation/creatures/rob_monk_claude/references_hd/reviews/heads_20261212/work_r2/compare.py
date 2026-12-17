from PIL import Image

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
WORK = R + 'reviews/heads_20261212/work_r2/'
tiles = []
for tier, bdir, hdir in (('A', R, R + 'head/'), ('C', R + 'tier_c/', R + 'head/tier_c/')):
    body = Image.open(bdir + '01_front.png').convert('RGBA')
    bg = Image.new('RGBA', body.size, (60, 60, 60, 255))
    bf = Image.alpha_composite(bg, body).convert('RGB').crop((352, 0, 672, 420)).resize((480, 630))
    head = Image.open(hdir + '01_front.png').convert('RGBA')
    bg2 = Image.new('RGBA', head.size, (60, 60, 60, 255))
    hf = Image.alpha_composite(bg2, head).convert('RGB').crop((300, 100, 954, 1150)).resize((392, 630))
    tiles += [bf, hf]
sheet = Image.new('RGB', (sum(t.width for t in tiles), 630))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width
sheet.save(WORK + 'body_vs_head.png')
