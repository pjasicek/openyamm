"""STOP A, second round: the views the lead asked for. stopa2.py -> review/stop_a/{head_three,head_game_tinted,armhole,frill}.png"""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
D = Path(__file__).resolve().parent; O = D.parent / 'review/stop_a'; T = D.parent / 'work/tmp'; run = lambda *a: subprocess.Popen([sys.executable, str(D / a[0]), *map(str, a[1:])])
q = [run('facelook.py', T / 'h_hi.png', 'hi'), run('facelook.py', T / 'h_lo.png', 'lo'), run('facelook.py', T / 'h_tint.png', 'lo', 'tint'),
     run('zoom.py', O / 'armhole.png', 'Standing/0/-35/5/-.12/1.22/.5', 'Attack/9/-20/8/-.05/1.15/.6', 'Attack/19/-20/5/-.08/1.22/.6', 'Attack/29/-10/5/-.02/1.18/.6', 'Standing/0/-150/5/-.12/1.22/.5', 'Attack/9/-90/5/0/1.15/.7', 'Attack/19/-90/5/0/1.25/.7', 'Attack/29/-150/8/0/1.15/.7'),
     run('zoom.py', O / 'frill.png', 'Standing/0/0/8/0/1.24/.36', 'Standing/0/-45/20/0/1.26/.40', 'Standing/0/180/15/0/1.30/.36', 'Standing/0/-60/0/-.36/.90/.24')]
assert not any(p.wait() for p in q)
a, b, c = (Image.open(T / f'h_{k}.png') for k in ('hi', 'lo', 'tint')); w, h = a.width, a.height // 2; o = Image.new('RGB', (w, h * 4))
for i, (im, y) in enumerate(((a, 0), (a, h), (b, h), (c, h))): o.paste(im.crop((0, y, w, y + h)), (0, i * h))
o.save(O / 'head_three.png')
