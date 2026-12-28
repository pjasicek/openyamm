"""5_paths.png: traced path of sword tip (red), right hand (yellow), left hand (blue) up to frame 36, from the victim, his right side and above, from work/tmp/path_*.png"""
from geo import *
from PIL import Image
I = [Image.open(P / f'work/tmp/path_{v}.png').convert('RGB') for v in ('victim', '-90_0', '0_89')]; o = Image.new('RGB', (sum(i.width for i in I), max(i.height for i in I))); x = 0
for i in I: o.paste(i, (x, 0)); x += i.width
o.save(P / 'review/stopA/5_paths.png'); print(o.size)
