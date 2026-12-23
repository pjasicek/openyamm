"""stack.py <out> <png...>: pictures of the same width under each other"""
import sys, numpy as np
from PIL import Image
a = [np.array(Image.open(x).convert('RGB')) for x in sys.argv[2:]]; w = max(x.shape[1] for x in a); Image.fromarray(np.concatenate([np.pad(x, ((0, 4), (0, w - x.shape[1]), (0, 0))) for x in a])).save(sys.argv[1]); print('STACK', sys.argv[1])
