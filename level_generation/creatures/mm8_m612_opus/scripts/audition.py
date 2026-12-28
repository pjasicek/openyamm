"""Donor clips as they are on our body: audition.py <out> <view az> <key:clip[:m]> ... one row per clip, 10 cells"""
import sys
from strip import *
r = Rig(); c = []; az = float(sys.argv[2])
for a in sys.argv[3:]:
    k, clip, *m = a.split(':'); R, root, t = donor(r, k).get(clip, mirror=bool(m)); root = root - [root[0, 0], root[0, 1], 0]; fr = np.unique(np.linspace(0, len(t) - 1, 10).round().astype(int)); q = cells(r, R, root, list(fr), az, 5, res=300, label=a + ' '); c += q + [np.zeros_like(q[0])] * (10 - len(q))
rast.sheet(c, 10, sys.argv[1])
