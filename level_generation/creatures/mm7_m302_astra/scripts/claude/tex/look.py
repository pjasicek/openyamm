"""look.py [look]: four close-ups in one picture for judging while tuning -> work/tmp/look.jpg"""
from texren import *
from PIL import Image
T = P / 'work/tmp'; g = Tex(P / 'export/mm7_m302_p.glb', (sys.argv[1:] or ['m302_b1'])[0], [(P / 'export/mm7_m302_club_p.glb', 'Sword')]); im = Image.new('RGB', (2000, 1600))
for i, (a, e, t, h) in enumerate(((-60, 5, (-.12, .60, 0), .40), (-135, 5, (0, 1.17, -.05), .34), (-40, 20, (-.14, .98, .02), .34), (0, 0, (0, 1.04, .1), .34))): im.paste(Image.fromarray(np.asarray(g.shot('Standing', 0, cam(a, e, t, h, 1.), (1000, 800)))).convert('RGB'), ((i % 2) * 1000, i // 2 * 800))
im.save(T / 'look.jpg')
