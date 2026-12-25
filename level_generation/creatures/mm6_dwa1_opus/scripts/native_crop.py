"""One region of native frames, enlarged: native_crop.py <out> <scale> <frame:x0,y0,x1,y1> ..."""
import sys
from native_sheet import *
o, s, it = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
row([(x.split(':')[0], im('dwa1' + x.split(':')[0], tuple(map(int, x.split(':')[1].split(','))), s)) for x in it]).save(P / 'review' / o)
