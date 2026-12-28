"""Coat depth and fist width, sprite against model, along the height: the sprite's 232 mm were read at height 131, the model's at 142."""
from model_table import *
from native_sheets import load
a = load('m628sa2'); m = a[..., 3] > 0
for h in (150, 146, 142, 138, 134, 131, 128): r = np.flatnonzero(m[256 - h]); r = r[(r > 128 - 34) & (r < 128 + 22)]; print('height', h, 'sprite px', r.min() - 128, r.max() - 128, 'mm', round((r.max() - r.min() + 1) * PX * 1000), 'model coat mm', round(flat('sa2', 'Coat', h) * PX * 1000), 'with collar, arm, glove', round(flat('sa2', 'Coat Mail Glove Bone.humerus.R', h) * PX * 1000))
for v in range(5): x = view(PO['sa'][0], v)[np.unique(tri('Glove.hand Glove.finger'))]; print('fist view', v, 'model px', x.min(0).round(1), x.max(0).round(1), 'mm', (np.ptp(x, axis=0) * PX * 1000).round())
