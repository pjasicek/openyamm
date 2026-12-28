"""The palettes of the three tiers: which entries differ (the breeches) and their colours: pal.py"""
import numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[4]; A = [np.frombuffer((R / f'assets_dev/worlds/mm8/textures/Pal{p}.act').read_bytes()[:768], 'u1').reshape(256, 3).astype(int) for p in (629, 630, 631)]
d = np.flatnonzero((np.abs(A[0] - A[1]).max(1) > 6) | (np.abs(A[0] - A[2]).max(1) > 6)); print(len(d)); [print(i, *(a[i].tolist() for a in A)) for i in d]
