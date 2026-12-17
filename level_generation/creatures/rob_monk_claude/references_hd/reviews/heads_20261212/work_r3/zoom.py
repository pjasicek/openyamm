from PIL import Image

WORK = ('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/'
        'heads_20261212/work_r3/')
ims = []
for s in ('A', 'C'):
    im = Image.open(WORK + 'edges_%s_01_front.png' % s)
    ims.append(im.crop((470, 420, 790, 780)).resize((640, 720), Image.NEAREST))
sheet = Image.new('RGB', (1280, 720))
sheet.paste(ims[0], (0, 0))
sheet.paste(ims[1], (640, 0))
sheet.save(WORK + 'face_edges_zoom.png')
