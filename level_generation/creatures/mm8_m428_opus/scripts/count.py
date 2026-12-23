"""How the triangles of the low skin are spread."""
import bpy, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); me = bpy.data.objects['Skin'].data; q = np.array([p.center[:] for p in me.polygons]); z = 1.666; r = np.zeros(len(q), int); N = ['neck and shoulders', 'ears', 'scalp and forehead over the brows', 'face front', 'face side/back', 'eyes', 'nose', 'mouth', 'inside mouth']
r[:] = 4; r[(q[:, 1] < -.09)] = 3; r[(np.abs(np.abs(q[:, 0]) - .031) < .02) & (abs(q[:, 2] - z) < .014) & (q[:, 1] < -.1)] = 5; r[(np.abs(q[:, 0]) < .018) & (q[:, 2] < z - .005) & (q[:, 2] > z - .052) & (q[:, 1] < -.1)] = 6; r[(np.abs(q[:, 0]) < .028) & (q[:, 2] < z - .052) & (q[:, 2] > z - .080) & (q[:, 1] < -.1)] = 7; r[q[:, 2] > z + .022] = 2; r[np.abs(q[:, 0]) > .070] = 1; r[q[:, 2] < z - .11] = 0; r[(q[:, 1] > -.11) & (np.abs(q[:, 0]) < .03) & (q[:, 2] > z - .1) & (q[:, 2] < z - .03)] = 8
print('COUNT', {n: int((r == i).sum()) for i, n in enumerate(N)})
