from PIL import Image, ImageDraw
import numpy as np

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/'
W = R + 'head/reviews/work_r2/'

# body master head crops (find head by alpha top near centre)
crops = {
    '01_front': (690, 60, 850, 240),
    '00_three_quarter': None,
    '03_left': None,
    '04_right': None,
}
for name in ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']:
    im = Image.open(R + 'clean/' + name + '.png').convert('RGBA')
    a = np.array(im)[:, :, 3]
    # find the topmost opaque columns of the body (skip wings: use the narrow head region below halo)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    bg.convert('RGB').save(W + 'body_' + name + '_grey.jpg', quality=90)

# four head views side by side with horizontal guide lines
names = ['01_front', '03_left', '04_right', '02_back']
ims = []
for n in names:
    im = Image.open(R + 'head/' + n + '.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (90, 90, 90, 255))
    bg.alpha_composite(im)
    ims.append(bg.convert('RGB'))
w, h = ims[0].size
sheet = Image.new('RGB', (w * 4, h), (0, 0, 0))
for i, im in enumerate(ims):
    sheet.paste(im, (i * w, 0))
d = ImageDraw.Draw(sheet)
for y in range(0, h, 50):
    col = (0, 255, 255) if y % 100 == 0 else (0, 120, 120)
    d.line([(0, y), (w * 4, y)], fill=col, width=1)
    if y % 100 == 0:
        d.text((4, y + 2), str(y), fill=(255, 255, 0))
sheet.resize((w * 2, h // 2)).save(W + 'guides_sheet.jpg', quality=90)
sheet.crop((0, 250, w * 4, 800)).resize((w * 2, 275)).save(W + 'guides_face_band.jpg', quality=92)
for i, n in enumerate(names[:3]):
    sheet.crop((i * w + 150, 300, i * w + 1100, 760)).save(W + 'face_' + n + '.jpg', quality=92)
