"""Pose masks (white figure on black) of a layer dir, framed like poses.py compose's in_pose<P>.png.

usage: python girla_mm6/masks.py <row> <layer dir> <work dir>
"""
import sys
sys.path.insert(0, '.')
from PIL import Image
import poses

row, layers, work = int(sys.argv[1]), sys.argv[2], sys.argv[3]
names, points = poses.assets(row), poses.geometry(row)
for pose, keys in poses.POSES.items():
    canvas = poses.placed(poses.layer(names, 'bod', layers), points['bod'], (350, 756))
    for key in keys:
        canvas.alpha_composite(poses.placed(poses.layer(names, key, layers), points[key], (350, 756)))
    box = canvas.getbbox()
    size = Image.open(f'{work}/in_pose{pose}.png').size
    alpha = canvas.getchannel('A').crop(box)
    alpha = alpha.resize((alpha.width * poses.SCALE, alpha.height * poses.SCALE), Image.BICUBIC)
    out = Image.new('L', size, 0)
    out.paste(alpha, (0, 0))
    out.save(f'{work}/mask_{pose}.png')
