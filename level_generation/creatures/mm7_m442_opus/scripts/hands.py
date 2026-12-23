"""hands.py <out.png>: both hands large on the game mesh with the real sickle, Standing frame 0 and the blow (Attack 27)."""
import sys
from pathlib import Path
src = (Path(__file__).parent / 'film.py').read_text().split("if a[1] == 'traj':")[0]; out_ = sys.argv[-1]; sys.argv = sys.argv[:sys.argv.index('--') + 1] + [out_, 'hand', 'Standing']; exec(src); rows = []
for s, cl, f, vs in (('R', 'Standing', 0, ((0, 5), (-90, 5), (90, 5), (0, 65))), ('R', 'Attack', 27, ((0, 5), (-90, 5), (90, 5), (0, 65))), ('L', 'Standing', 0, ((0, 5), (90, 5), (-90, 5), (180, 5)))):
    R, p = c[cl + '|R'], c[cl + '|p']; pose(f); x = p[f, sw if s == 'R' else NM.index('B_L_F31')]; rows.append(np.concatenate([shot(x, az, el, .30, 800) for az, el in vs], 1))
img = np.concatenate(rows[::-1], 0); img[..., 3] = 1; im = bpy.data.images.new('o', img.shape[1], img.shape[0]); im.pixels.foreach_set(img.ravel()); im.filepath_raw = out_; im.file_format = 'PNG'; im.save(); print('HANDS', out_)
