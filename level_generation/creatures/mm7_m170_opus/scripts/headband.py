"""Gold ribs of the collar from the material bake: headband.py -> work/Head_band.png (2048, 255 = gold on the collar)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; M = json.loads((P / 'work/Head_id.json').read_text()); i = np.rint(np.asarray(Image.open(P / 'work/Head_id.png').convert('RGB'), 'f4')[..., 0] / 8).astype(int) - 1; N = len(i); part = raster.load('Head', N)['part']; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; print('materials', {m: int((i == k).sum()) for k, m in enumerate(M)}); c = part == names.index('Collar'); gold = np.isin(i, [k for k, m in enumerate(M) if 'gold' in m]) & c; print('gold share of the collar', round(float(gold.sum() / c.sum()), 3)); Image.fromarray((ndimage.gaussian_filter(gold.astype('f4'), .5) * 255).astype('u1')).save(P / 'work/Head_band.png')
