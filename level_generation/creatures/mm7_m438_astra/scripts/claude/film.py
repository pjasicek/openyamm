"""film.py <clip> <out.mp4> <view,view> <glb>=<label> ...: every frame at 30 a second beside each other, once at normal speed and once at one fifth."""
from strip import *
import subprocess
clip, out, views, *gs = sys.argv[1:]; views = views.split(','); G_ = [g.split('=') for g in gs]; fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15); T = [mats(G('', g), clip) for g, _ in G_]; n = max(len(t) for t, _, _ in T); fr = []
for i in range(n):
    im = Image.new('RGB', (300 * len(views) * len(G_), 330)); d = ImageDraw.Draw(im); x = 0
    for (t, M, Sw), (_, lab) in zip(T, G_):
        j = min(i, len(t) - 1); p = posed(M[j], Sw[j])
        for v in views: im.paste(cell(p, v), (x, 0)); d.text((x + 6, 4), f'{lab} {v} f{j}', fill=(255, 210, 120), font=fo); x += 300
    fr.append(np.asarray(im))
h, w = fr[0].shape[:2]; q = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', out], stdin=subprocess.PIPE)
for f in fr + fr + [g for g in fr for _ in range(5)]: q.stdin.write(f.tobytes())
q.stdin.close(); print(out, q.wait(), len(fr), 'frames')
