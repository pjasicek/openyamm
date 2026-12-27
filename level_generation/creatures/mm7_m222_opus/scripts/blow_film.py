"""The attack at game speed (30 fps, one pause of half a second) from the player's eye height: blow_film.py -> review/a_blow_film.gif"""
from trace import *
from PIL import Image
c = dict(np.load(P / 'work/clips.npz')); im = []
for f in range(len(c['attack|t'])):
    v, F_, col_ = full(c, 'attack', f); im.append(Image.fromarray((255 * fast.draw(seen(v), F_, col_, 0, 0, (0, 1.9, 0), 2.5, 480, 2)).astype('u1')))
d = [30 if i % 3 else 40 for i in range(len(im))]; d[-1] = 500; im[0].save(P / 'review/a_blow_film.gif', save_all=True, append_images=im[1:], duration=d, loop=0); print(len(im), 'frames', sum(d[:-1]), 'ms')
