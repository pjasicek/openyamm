"""STOP pictures with the raw sprite above and the model below, same views: b_turn (five views), b_head (four), b_attack, b_hit, b_death. python3 pair.py, after c_pair.sh's renders (one row each in work/tmp)."""
from native_sheet import *
R, T = P / 'review', P / 'work/tmp'; BG = (105, 105, 115)
def cells(f, n): i = Image.open(T / f).convert('RGB'); w = i.width / n; return [i.crop((round(k * w), 0, round((k + 1) * w), i.height)) for k in range(n)]
def fit(i, w, h, bg, up=1.): k = min(w / i.width, h / i.height); i = i.resize((max(1, round(i.width * k)), max(1, round(i.height * k))), Image.LANCZOS); o = Image.new('RGB', (w, h), bg); o.paste(i, ((w - i.width) // 2, h - i.height)); return o
def pair(out, names, ours, w, h, boxes=None, lab=None, H0=None):
    o = Image.new('RGB', (w * len(names), h * 2), BG); d = ImageDraw.Draw(o)
    bx = [boxes[k] if boxes else bb('dwa1' + n) for k, n in enumerate(names)]; hh = H0 or max(b[3] - b[1] for b in bx)
    for k, n in enumerate(names):
        s = im('dwa1' + n, bx[k], 4); z = h * .94 / (hh * 4); s = s.resize((round(s.width * z), round(s.height * z)), Image.LANCZOS)
        if s.width > w: s = s.crop(((s.width - w) // 2, 0, (s.width + w) // 2, s.height))
        o.paste(s, (k * w + (w - s.width) // 2, h - s.height)); o.paste(fit(ours[k], w, h, (72, 78, 86)), (k * w, h)); d.text((k * w + 6, 4), n, fill='white')
        if lab: d.text((k * w + 6, h + 4), lab[k], fill='white')
    o.save(R / out)
if __name__ == '__main__':
    V5 = [f'sta{k}' for k in range(5)]; pair('b_turn.png', V5, [Image.open(T / f'p_turn_{v}.png') for v in ('front', 'tqr', 'right', 'backr', 'back')], 520, 780)
    hb = []
    for k in (0, 1, 2, 4): b = bb(f'dwa1sta{k}'); a = np.asarray(Image.open(N / f'dwa1sta{k}.png').convert('RGBA'))[b[1]:b[1] + 45, :, 3] > 0; x = np.nonzero(a.any(0))[0]; c = int(x.mean()); hb.append((c - 38, b[1], c + 38, b[1] + 88))
    pair('b_head.png', ['sta0', 'sta1', 'sta2', 'sta4'], [Image.open(T / f'p_head_{v}.png') for v in ('front', 'tqr', 'right', 'back')], 560, 640, hb)
    for n, k in (('attack', 'at'), ('hit', 'wi'), ('death', 'dy')):
        t = (T / f'p_{n}.txt').read_text().split(); pair(f'b_{n}.png', [k + x + '0' for x in 'abcdef'], cells(f'p_{n}.png', 6), 400, 460, None, [x + ' s' for x in t])
