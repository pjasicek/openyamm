"""Finds the offset between a capture and the backdrop by trying small shifts over the top bar."""
import sys
from PIL import Image, ImageChops, ImageStat
root = '/home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207/proposal_b/'
a = Image.open(root + (sys.argv[1] if len(sys.argv) > 1 else 'previews/b_none_2560.png')).convert('L')
b = Image.open(root + 'art/backdrop_5m_2560.png').convert('L')
print('sizes', a.size, b.size)
box = (20, 5, 880, 70)
best = []
for dx in range(-3, 4):
    for dy in range(-3, 4):
        ca = a.crop((box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy))
        d = ImageStat.Stat(ImageChops.difference(ca, b.crop(box))).mean[0]
        best.append((d, dx, dy))
best.sort()
print(best[:4])
