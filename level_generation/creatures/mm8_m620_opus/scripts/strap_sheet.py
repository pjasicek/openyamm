"""strap_sheet.py <before tag> <after tag> <out.png> <frame:view:x0,y0,x1,y1> ...: the same game shots of froz.py, columns LOD0 / LOD2 before / LOD2 after / LOD3 before / LOD3 after. <before> may be a+b: first tag that has the frame."""
import glob, sys; from PIL import Image, ImageDraw
P = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/'; b, a, out = sys.argv[1:4]; rows = [x.split(':') for x in sys.argv[4:]]; W = 460; S = Image.new('RGB', (5 * W, len(rows) * W)); d = ImageDraw.Draw(S)
def get(tags, f, l, v): return next(x for t in tags.split('+') for x in glob.glob(f'{P}review/ingame/fz_{t}_{f}_L{l}/*-{v}.png'))
for r, (f, v, c) in enumerate(rows):
    for k, (t, l, n) in enumerate(((b, 0, 'LOD0'), (b, 2, 'LOD2 installed'), (a, 2, 'LOD2 candidate'), (b, 3, 'LOD3 installed'), (a, 3, 'LOD3 candidate'))):
        S.paste(Image.open(get(t, f, l, v)).convert('RGB').crop(tuple(int(q) for q in c.split(','))).resize((W, W), 3), (k * W, r * W)); d.text((k * W + 5, r * W + 4), f'{f} {v} {n}', fill='yellow', font_size=20, stroke_width=2, stroke_fill='black')
S.save(out)
