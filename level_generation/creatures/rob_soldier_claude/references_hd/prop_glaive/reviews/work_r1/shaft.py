from pathlib import Path
from PIL import Image

NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')
OUT = Path(__file__).parent

# ac2 frame, shaft region (native px): butt near (4,260), collar near (206,82)
im = Image.open(NATIVE / 'xm1207/attack/xm1207ac2.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
c = bg.crop((0, 70, 215, 265))
c.resize((c.size[0] * 6, c.size[1] * 6), Image.NEAREST).save(OUT / 'shaft_ac2_x6.png')
im = Image.open(NATIVE / 'xm1207/stand/xm1207sa2.png').convert('RGBA')
print(im.size)
bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
c = bg.crop((60, 0, 180, 240))
c.resize((c.size[0] * 5, c.size[1] * 5), Image.NEAREST).save(OUT / 'shaft_sa2_x5.png')
