"""game_colour.py: mean colours of large areas in the game pictures, candidate against original sprite (positions in game_<spot>.jpg / 1.1307)"""
import numpy as np
from pathlib import Path
from PIL import Image
O = Path(__file__).resolve().parents[2] / 'review/claude/stop_b'; k = 2604 / 2303
Q = {'trousers A': ((275, 560), (275, 1390)), 'trousers B': ((575, 560), (545, 1390)), 'trousers C': ((880, 560), (850, 1390)), 'vest B': ((520, 370), (585, 1160)), 'vest C': ((900, 370), (905, 1180)), 'belly B': ((553, 456), (540, 1236)), 'upper arm B': ((632, 372), (622, 1190)), 'shin B': ((607, 740), (600, 1525)), 'hair A': ((222, 222), (265, 1036)), 'hair B': ((548, 222), (562, 1042)), 'hair C': ((885, 220), (868, 1040)), 'trousers B back': ((1720, 520), (1735, 1330)), 'vest B back': ((1690, 330), (1735, 1130)), 'neck/arm B back': ((1665, 350), (1828, 1200))}
for s in ('day', 'dark'):
    a = np.asarray(Image.open(O / f'game_{s}.jpg')).astype(float)
    for n, pts in Q.items():
        c = [np.median(a[int(y * k) - 9:int(y * k) + 9, int(x * k) - 9:int(x * k) + 9].reshape(-1, 3), 0) for x, y in pts]; L = [x @ [.2126, .7152, .0722] for x in c]; print(f'{s:5s} {n:16s} candidate {c[0].astype(int).tolist()} sprite {c[1].astype(int).tolist()}  luma {L[0]:.0f} / {L[1]:.0f} = {L[0] / max(L[1], 1):.2f}  red/blue {c[0][0] / max(c[0][2], 1):.2f} / {c[1][0] / max(c[1][2], 1):.2f}')
