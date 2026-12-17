from PIL import Image

src = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1202/standing_views.png'
work = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd/reviews/work_r2/'
im = Image.open(src).convert('RGBA')
print(im.size)
bg = Image.new('RGBA', im.size, (200, 200, 200, 255))
bg.alpha_composite(im)
w, h = im.size
bg = bg.convert('RGB')
bg.resize((w * 3, h * 3), Image.NEAREST).crop((0, 0, w * 3 // 2, h * 3)).save(work + 'maestro_x3_a.png')
bg.resize((w * 3, h * 3), Image.NEAREST).crop((w * 3 // 2, 0, w * 3, h * 3)).save(work + 'maestro_x3_b.png')
