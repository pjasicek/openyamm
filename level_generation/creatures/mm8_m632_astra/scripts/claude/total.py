"""Triangles of the body mesh by part"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pose import *
from collections import Counter
c = Counter(N[F[:, 0]].tolist()); print('body', len(F), 'crossbow', len(bf), 'vertices', len(V), dict(c.most_common()))
