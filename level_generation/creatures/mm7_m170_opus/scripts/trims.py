"""The skirt's gold piping and hem as curves of the detailed cloth: trims.py -> work/trims.npz (hem (n,3), side0, side1 (n,3))."""
import bpy
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); o = bpy.data.objects['Skirt']; R, S = list(o['grid'])[:2]; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); T = [int(x) for x in o['trims']]
top = v[0, :, 2].mean() > v[-1, :, 2].mean(); v = v if top else v[::-1]; print('TRIMS', R, S, T, 'hem z', v[-1, :, 2].min().round(3), v[-1, :, 2].max().round(3), [v[-1, t].round(3).tolist() for t in T]); np.savez(P / 'work/trims.npz', hem=np.r_[v[-1], v[-1, :1]], **{f'side{i}': v[:, t] for i, t in enumerate(T)})
