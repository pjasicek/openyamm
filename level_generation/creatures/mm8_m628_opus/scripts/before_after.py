"""review/dark/before_after.png: installed / before / after in the viewer (same light, camera, time): whole figure, head close up, all colours. After dark_shots.sh old n x."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import dark_sheet as S; from PIL import Image
S.B.update(front=(745, 120, 1075, 750), quarter=(745, 120, 1075, 750), side=(745, 120, 1075, 750), back=(745, 120, 1075, 750), head=(740, 200, 1090, 640), headq=(740, 200, 1090, 640)); T = S.D.P / 'work/tmp'; R = []
for i, (r, h) in enumerate((('front,side', 700), ('head,headq', 720), ('front_b,front_c', 700))): S.sheet(T / f'ba{i}.png', r, h); R.append(Image.open(T / f'ba{i}.png'))
w = max(r.width for r in R); R = [r.resize((w, round(r.height * w / r.width)), Image.LANCZOS) for r in R]; o = Image.new('RGB', (w, sum(r.height for r in R))); y = 0
for r in R: o.paste(r, (0, y)); y += r.height
o.save(S.D.P / 'review/dark/before_after.png'); print(o.size)
