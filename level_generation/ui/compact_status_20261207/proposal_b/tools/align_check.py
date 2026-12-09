"""Checks that the mockup's rebuilt frame matches today's frame in the no-buff state: the mean difference per column
band between previews/b_none_2560.png and the backdrop, over the party frame."""
from PIL import Image, ImageChops, ImageStat
root = '/home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207/proposal_b/'
a = Image.open(root + 'previews/b_none_2560.png').convert('RGB')
b = Image.open(root + 'art/backdrop_5m_2560.png').convert('RGB')
box = (480, 1120, 2080, 1440)
d = ImageChops.difference(a.crop(box), b.crop(box))
print('mean diff over the frame box:', [round(v, 2) for v in ImageStat.Stat(d).mean])
for x0 in range(0, box[2] - box[0], 100):
    band = d.crop((x0, 0, x0 + 100, box[3] - box[1]))
    print(box[0] + x0, [round(v, 1) for v in ImageStat.Stat(band).mean])
amp = d.point(lambda v: min(255, v * 4))
amp.save('/tmp/claude-1000/s/220669977138/scratchpad/propb_align.png')
