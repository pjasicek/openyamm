"""Strip of Maestro's xm1075 frames for one group and view, on a grey card, for clip choice.
Args: <group folder: die|dead|stun|walk|attack|stand> <view digit 0-4> <out png under review/>"""
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAT = os.path.join(HERE, '..', 'rise_of_baa', 'native', 'xm1075')
group, view, out = sys.argv[1], sys.argv[2], sys.argv[3]
names = sorted(n for n in os.listdir(os.path.join(NAT, group)) if n.endswith(view + '.png'))
ims = [Image.open(os.path.join(NAT, group, n)).convert('RGBA') for n in names]
H = max(i.height for i in ims)
W = sum(i.width for i in ims) + 6 * (len(ims) - 1)
sheet = Image.new('RGB', (W, H), (190, 190, 190))
x = 0
for i in ims:
    card = Image.new('RGBA', i.size, (190, 190, 190, 255))
    card.alpha_composite(i)
    sheet.paste(card.convert('RGB'), (x, H - i.height))
    x += i.width + 6
sheet.save(os.path.join(HERE, 'review', out))
print(names, sheet.size)
