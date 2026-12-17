from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
A = ROOT + 'rob_eye_claude/references_hd/'
W = A + 'reviews/work_r2/'


def flat(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


a = flat(A + '01_front.png')
c = flat(A + 'tier_c/01_front.png')
out = Image.new('RGB', (1600, 800), (128, 128, 128))
out.paste(a.crop((380, 800, 780, 1200)).resize((800, 800), Image.LANCZOS), (0, 0))
out.paste(c.crop((380, 800, 780, 1200)).resize((800, 800), Image.LANCZOS), (800, 0))
out.save(W + 'crop_tentacles_front_A_C.png')

out2 = Image.new('RGB', (1600, 900), (128, 128, 128))
out2.paste(a.crop((250, 200, 780, 730)).resize((800, 800), Image.LANCZOS), (0, 0))
out2.paste(c.crop((250, 200, 780, 730)).resize((800, 800), Image.LANCZOS), (800, 0))
out2.save(W + 'crop_head_front_A_C.png')

a0 = flat(A + '00_three_quarter.png')
a3 = flat(A + '03_left.png')
out3 = Image.new('RGB', (1600, 800), (128, 128, 128))
out3.paste(a0.crop((280, 180, 800, 700)).resize((800, 800), Image.LANCZOS), (0, 0))
out3.paste(a3.crop((250, 230, 770, 750)).resize((800, 800), Image.LANCZOS), (800, 0))
out3.save(W + 'crop_head_A_00_03.png')
