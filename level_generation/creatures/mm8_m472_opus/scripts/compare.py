"""Review sheets for STOP A: native sprite, painted master and our clay side by side. compare.py <turn|attack|head> ; needs the pictures of shot.py / film.py named below."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/inputs'; M = P / 'references_hd'; T = P / 'work/tmp'; BG = (76, 82, 88)
def fit(im, h, w=None): im = im.convert('RGB'); s = h / im.height; im = im.resize((round(im.width * s), h), Image.LANCZOS); return im if w is None else im.crop(((im.width - w) // 2, 0, (im.width + w) // 2, h))
def row(L, h, gap=6):
    o = Image.new('RGB', (sum(x.width for x in L) + gap * (len(L) - 1), h), BG); x = 0
    for i in L: o.paste(i, (x, 0)); x += i.width + gap
    return o
def stack(R, names, out):
    w = max(r.width for r in R); o = Image.new('RGB', (w, sum(r.height + 26 for r in R)), (40, 44, 50)); D = ImageDraw.Draw(o); y = 0
    for r, n in zip(R, names): D.text((8, y + 7), n, fill=(255, 255, 255)); o.paste(r, (0, y + 26)); y += r.height + 26
    o.save(out); print('PICTURE', out, o.size)
if sys.argv[1] == 'turn':
    H = 720; nat = Image.open(I / 'stand.png').convert('RGB'); w = nat.width // 5; ours = Image.open(T / 'turn.png').convert('RGB'); k = ours.width // 5; ms = [fit(Image.open(M / f'{n}.png'), H) for n in ('01_front', '00_three_quarter', '04_right', '02_back')]
    stack([row([fit(nat.crop((i * w, 0, (i + 1) * w, nat.height)), H) for i in range(5)], H), row(ms, H), row([ours.crop((i * k, 0, (i + 1) * k, ours.height)) for i in range(5)], ours.height)], ['native sprite (tier C): front, three-quarter, his right side, three-quarter back, back', 'painted HD masters: front, three-quarter, right, back', 'our game mesh in the standing pose, clay colours, same order'], P / 'review/a_turnaround.png')
elif sys.argv[1] == 'attack':
    n = Image.open(I / 'act_A_2.png').convert('RGB'); o = Image.open(T / 'attack_side.png').convert('RGB'); stack([fit(n, round(n.height * o.width / n.width)), o], ['native attack, side view, 8 frames', 'our attack on the mesh, his right side; the release is at 0.67 s (frame 20)'], P / 'review/a_attack_native.png')
if sys.argv[1] == 'head':                                    # the lead's four sprite crops above, ours from the same sides below
    A = Image.open(P / 'review' / 'lead_face_native_vs_ours.png').convert('RGB'); w = A.width // 4; B = Image.open(P / 'work/tmp/head4.png').convert('RGB').resize((4 * w, w), Image.LANCZOS); o = Image.new('RGB', (4 * w, 2 * w)); o.paste(A.crop((0, 0, 4 * w, w)), (0, 0)); o.paste(B, (0, w)); o.save(P / 'review/a_head_native.png'); print('PICTURE', P / 'review/a_head_native.png')
