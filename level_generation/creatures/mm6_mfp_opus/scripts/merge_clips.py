"""the clips made side by side, put together merge_clips.py body|cloth names"""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; W, pre = ('clips.npz', 'cloth_') if sys.argv[1] == 'cloth' else ('clips_body.npz', 'clip_'); o = P / 'work' / W; d = dict(np.load(o)) if o.exists() else {}
for n in sys.argv[2:]: d.update(np.load(P / f'work/{pre}{n}.npz'))
np.savez(o, **d); print('merged', sorted({k.split('|')[0] for k in d}))
