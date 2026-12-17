"""Crop Ashen Dragon views 0 and 4 onto grey, 2x."""
from PIL import Image

src = Image.open("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1262/standing_views.png").convert("RGBA")
print(src.size)
bg = Image.new("RGBA", src.size, (128, 128, 128, 255))
bg.alpha_composite(src)
img = bg.convert("RGB")
out = Image.new("RGB", (1100, 460), (128, 128, 128))
out.paste(img.crop((0, 0, 520, 460)), (0, 0))
out.paste(img.crop((2020, 0, 2540, 460)), (560, 0))
out.save("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dragon_claude/references_hd/reviews/work_r1/ashen_0_4.png")
