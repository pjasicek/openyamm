"""cap_round.py: the cap from eight sides at one metre and from above -> review/claude/stop_b/cap_1m.jpg"""
from stop_b import *
g = cand(); s = (640, 520); r = [[label(g.shot('Standing', 0, cam(a, e, (0, 1.19, -.02), .36, 1.), s), f'cap {a}/{e}') for a, e in x] for x in (((0, 4), (45, 4), (90, 4), (135, 4)), ((180, 4), (-135, 4), (-90, 4), (-45, 4)), ((0, 40), (110, 40), (180, 40), (-110, 40)))]
sheet(r, OUT / 'cap_1m.jpg')
