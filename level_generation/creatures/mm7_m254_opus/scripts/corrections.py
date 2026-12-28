"""review/stopB/0_corrections.png: the eleven points of the review, STOP A | now | sprite. Cells from cells.py (work/tmp/cb = STOP A, work/tmp/cn = now)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; T = P / 'work/tmp'; LN = P / 'review/lead_native'; H = 430; F = ImageFont.load_default(22); F2 = ImageFont.load_default(17)
def fit(i, b=None):
    if b: w, h = i.size; i = i.crop((round(b[0] * w), round(b[1] * h), round(b[2] * w), round(b[3] * h)))
    return i.resize((round(i.width * H / i.height), H), Image.LANCZOS)
def stand(k, b): a = Image.open(LN / f'raw/m254sa{k}_a.png').convert('RGBA'); a = a.crop(a.getbbox()); w, h = a.size; a = a.crop((round(b[0] * w), round(b[1] * h), round(b[2] * w), round(b[3] * h))); i = Image.new('RGB', a.size, (104, 104, 104)); i.paste(a, (0, 0), a); return i.resize((round(i.width * H / i.height), H), 0)
def act(f, b): i = Image.open(LN / f).convert('RGB').crop(b); return i.resize((round(i.width * H / i.height), H), 0)
def lab(i, t, c=(255, 255, 0)): d = ImageDraw.Draw(i); d.rectangle((0, 0, 9 * len(t) + 8, 22), fill=(0, 0, 0)); d.text((4, 1), t, fill=c, font=F2); return i
def pair(n, b=None): return [lab(fit(Image.open(T / d / f'{n}.png').convert('RGB'), b), t, c) for d, t, c in (('cb', 'STOP A', (255, 150, 120)), ('cn', 'now', (120, 255, 140)))]
S = lambda i: lab(i, 'sprite')
ROWS = [
    ('1  Joints: no discs, no rings; cap and limb one line and one gold', pair('legs_front', (.2, .3, .8, .9)) + pair('armL') + pair('armR_side') + [S(stand(0, (0, .5, 1, .93)))]),
    ('2  Thighs and shins: large smooth volumes', pair('legs_side', (.1, 0, .9, .95)) + pair('legs_back', (.1, .2, .9, .95)) + [S(stand(2, (0, .45, 1, .97))), S(stand(4, (0, .45, 1, .97)))]),
    ('3  Face longer and sterner: band to chin 11.2 % of the height (STOP A 10.7; raw sprite 11.3 to 11.7 in pixels)', pair('face') + pair('head_q', (.1, .05, .8, .75)) + [S(stand(0, (.28, 0, .72, .24))), S(stand(1, (0, 0, .75, .26)))]),
    ('4  Collar: blunt square corners, they lie on the shoulders in the deep bend', pair('head_front', (0, .3, 1, 1)) + pair('at30_side', (.45, .2, 1, .7)) + pair('at30_front', (.25, .35, .75, .75)) + [S(act('attack.png', (270, 807, 567, 1040))), S(act('attack_side.png', (396, 807, 690, 1060)))]),
    ('5  Fists closed and round, thumb over the fingers', pair('fistL1') + pair('fistL2') + pair('fistL3') + pair('fistR0')),
    ('6  Crown: rim and lid clean                                                          7  Elbow height: his left 64.6 %, right 65.2 %, sprite 64.7 %', pair('head_high') + pair('head_top') + pair('body_front') + [S(stand(0, (0, 0, 1, 1)))]),
    ('8  Wind-up: leaning back, elbows bent and wide, forearms upright (.50, .60 s), then the arms close over the head (.70 s)', pair('at15_side', (.2, 0, .85, 1)) + pair('at18_side', (.2, 0, .85, 1)) + pair('at18_front', (.2, 0, .8, 1)) + pair('at21_front', (.2, 0, .8, 1)) + [S(act('attack_side.png', (669, 0, 939, 663))), S(act('attack.png', (735, 0, 1050, 663))), S(act('attack.png', (1056, 80, 1341, 663)))]),
    ('9, 10  Bottom: the weight sinks on (.90 s, 1.00 s), rebounds (1.10 s); knees over the feet, apron between the knees', pair('at27_side', (.2, .3, 1, 1)) + pair('at30_side', (.2, .3, 1, 1)) + pair('at33_side', (.2, .3, 1, 1)) + pair('at30_front', (.2, .3, .8, 1)) + [S(act('attack.png', (270, 807, 567, 1284)))]),
    ('11  Shoulder caps out of the collar, head cloth out of the shoulders (.60 s, .80 s)', pair('at18_q', (.15, .1, .85, .55)) + pair('at18_back', (.2, .1, .8, .5)) + pair('at24_back', (.2, .3, .8, .7)) + [S(act('attack.png', (1056, 80, 1341, 320)))])]
W = max(sum(i.width + 6 for i in r) for _, r in ROWS); o = Image.new('RGB', (W, len(ROWS) * (H + 40)), (48, 48, 48)); d = ImageDraw.Draw(o)
for n, (t, r) in enumerate(ROWS):
    y = n * (H + 40); d.text((8, y + 5), t, fill=(255, 255, 255), font=F); x = 0
    for i in r: o.paste(i, (x, y + 34)); x += i.width + 6
o.save(P / 'review/stopB/0_corrections.png'); print(o.size)
