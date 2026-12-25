"""The accepted head in its own texture for the picture model: work/repaint/accepted_front.png, accepted_threequarter.png"""
from geo import *
from rast import portrait
from PIL import Image
import oldtex; oldtex.GAIN = 1.
for n, a in (('front', 0), ('threequarter', 35)): Image.fromarray((portrait(oldtex.OV, oldtex.OF, np.ones((len(oldtex.OF), 3)) * .6, a, 0, (0, 0, 1.56), .27, 1254, paint=oldtex.paint, bg=(.13, .2, .35)) * 255).astype('u1')).save(P / f'work/repaint/accepted_{n}.png')
