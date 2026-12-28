"""Bow at full draw and at rest beside the sprite at the same scale (af2 side, af0 front) -> review/stop0/bow_vs_sprite.png."""
import numpy as np
from native_sheets import *
PX = 1.2 / 140.87076500163997; g = Image.open(O / 'bow_colour.png').convert('RGB'); k = 1300 / 1.62 * PX; S = Image.new('RGB', (2600, 1300), (105, 105, 105)); X = 0
def sprite(n, x0, x1): a = load(n); im = Image.fromarray(a).crop((x0, 0, x1, 256)); c = Image.new('RGB', im.size, (105, 105, 105)); c.paste(im, (0, 0), im); return c.resize((int(c.width * k), int(c.height * k)), 0)
f = sprite('m628af2', 70, 180).transpose(Image.FLIP_LEFT_RIGHT); y = int(650 - 103 * k); S.paste(f, (0, y)); X = f.width + 10
for x0, w in ((560 + 760, 900), (0, 560)): S.paste(g.crop((x0, 0, x0 + w, 1300)), (X, 0)); X += w + 10
f = sprite('m628af0', 104, 132); S.paste(f, (X, y)); X += f.width + 10; S.paste(g.crop((2220, 0, 2520, 1300)), (X, 0)); S.save(O / 'bow_vs_sprite.png'); print(S.size)
