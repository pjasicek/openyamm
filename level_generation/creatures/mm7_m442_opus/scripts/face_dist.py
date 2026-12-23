"""face_dist.py <run before> <run after>: review/face_before_after.png: the heads at the distance of stopB_looks.png, both runs from the same place and light; top row as seen, below enlarged."""
import sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; o = Image.new('RGB', (2080, 1220)); f = lambda n: Image.open(G / f'{n}_near/01-close.png').convert('RGB')
for j, n in enumerate(sys.argv[1:3]):
    a = f(n); o.paste(a.crop((150, 340, 1450, 900)).resize((1040, 448), Image.LANCZOS), (j * 1040, 0))
    for i, x in enumerate((320, 790, 1265)): o.paste(a.crop((x - 65, 390, x + 65, 530)).resize((345, 372), Image.LANCZOS), (j * 1040 + i * 347, 450))
    b = Image.open(G / f'{n}_near/02-near.png').convert('RGB'); o.paste(b.crop((620, 350, 980, 485)).resize((1040, 390), Image.LANCZOS), (j * 1040, 826))
o.save(P / 'review/face_before_after.png')
