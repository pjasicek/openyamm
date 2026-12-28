"""review/stopA/1_body_five_views.png: sprite, installed model, detailed mesh, game mesh; five views at equal height. 1_small_150px.png: the two halves at 150 px beside the sprite."""
from native_sheets import *
from PIL import ImageFont
PX = 1.2 / 140.87076500163997; W, H, SZ = 720, 1000, 1.92; A = P / 'review/stopA'; FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26); C_ = {0: .12, 1: .085, 2: 0, 3: -.085, 4: -.12}
def spr(v, bg=(105, 107, 112), n='m628sa'):
    im = Image.fromarray(load(f'{n}{v}')); k = PX / SZ * H; im = im.resize((round(256 * k), round(256 * k)), 0); c = Image.new('RGB', (W, H), bg); foot = H / 2 + .92 / SZ * H; c.paste(im, (int(W / 2 - 128 * k - C_[v] / SZ * H), int(foot - 256 * k)), im); return c
R = [('sprite', Image.new('RGB', (5 * W, H)))]; [R[0][1].paste(spr(v), (v * W, 0)) for v in range(5)]
for n, f in (('installed model', 'b_o'), ('new, detailed mesh', 'b_h'), ('new, game mesh (11,807 triangles)', 'b_l')): R.append((n, Image.open(P / f'work/tmp/{f}.png').convert('RGB')))
S = Image.new('RGB', (5 * W, 4 * (H + 8)))
for i, (n, im) in enumerate(R): S.paste(im, (0, i * (H + 8))); ImageDraw.Draw(S).text((14, i * (H + 8) + 10), n, (255, 255, 0), font=FT)
S.save(A / '1_body_five_views.png'); print(S.size)
