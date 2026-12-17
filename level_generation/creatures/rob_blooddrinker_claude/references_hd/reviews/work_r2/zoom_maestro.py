from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude/references_hd/reviews/work_r2/'
im = Image.open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1217/standing_views.png')
bg = Image.new('RGBA', im.size, (90, 110, 130, 255))
bg.alpha_composite(im)
w = im.width // 5
for i in (0, 2, 4):
    c = bg.crop((i * w, 0, (i + 1) * w, im.height))
    c = c.resize((c.width * 3, c.height * 3), Image.NEAREST)
    c.save(W + f'maestro_view{i}.png')
