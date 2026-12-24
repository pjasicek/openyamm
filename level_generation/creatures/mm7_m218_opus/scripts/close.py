"""Close-ups that follow a joint: python close.py <npz> <clip> <joint[,joint]> <frame,frame..> <azimuths> [size] [elevation] -> work/clay/close.png. One row per joint and azimuth."""
from film import *
from motion import IX
if __name__ == '__main__':
    a = sys.argv; c = dict(np.load(P / 'work' / a[1])); k = a[2]; fr = [int(x) for x in a[4].split(',')]; sz = float(a[6]) if len(a) > 6 else .30; el = float(a[7]) if len(a) > 7 else 8; X = [full(c, k, f) for f in fr]; px = min(520, 2720 // len(fr)); rows = []
    for j in a[3].split(','):
        for z in a[5].split(','): rows.append([fast.draw(*x, float(z), el, tuple(c[k + '|p'][f][IX['B_' + j]]), sz, px, 2) for f, x in zip(fr, X)])
    fast.save(rows, P / 'work/clay/close.png')
