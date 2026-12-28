"""The final skeleton: the joints of proxy.py (so that every clip carries over) plus five fingers of three joints a hand, a twist joint in each forearm, eight joints of the coat's skirt, the peak and the breast piece of the coif.
Finger, twist and cloth joints are listed after the proxy's; motion.py's proxy names Finger1/Finger11 are the mitten the fingers replace."""
from proxy import NAMES as PN_, PARENT as PP_, POS as PO_, AX as PA_, IX as PIX, NB, unit, H0, S0, HIP, SH, UA, FA, TH, CA, ANK, ORG
import numpy as np
p = lambda n: PO_[PIX[n]]; ax = lambda n: PA_[PIX[n]]
def handf(s):
    """(along, palm, thumb) metres -> world, for the hand s."""
    A, o, k = ax(f'B_{s}_Hand'), p(f'B_{s}_Hand'), 1 if s == 'L' else -1; return lambda q: o + np.asarray(q, float) @ np.stack([-A[:, 0], k * A[:, 1], A[:, 2]])
# left hand of bone: the middle hand passes behind the bow's grip (centre 78 mm along, radius 22), so it leans back; knuckle, then lengths of the three phalanges
DIG = {'L': {0: [(.022, -.004, .026), (.056, -.012, .050), .036, .029], 1: [(.0925, -.0350, .0290), .043, .027, .021], 2: [(.0960, -.0370, .0075), .047, .030, .022], 3: [(.0910, -.0350, -.0135), .043, .028, .021], 4: [(.0830, -.0310, -.0325), .034, .022, .019]},
       'R': {0: [(.026, .008, .030), (.062, .016, .050), .036, .031], 1: [(.0940, .000, .0315), .046, .028, .024], 2: [(.0975, -.002, .0105), .050, .031, .025], 3: [(.0940, -.001, -.0110), .046, .029, .024], 4: [(.0860, .002, -.0310), .037, .024, .021]}}
FJ, FT = {}, {}                                                       # joint positions and finger tips, world, straight and slightly fanned
for s in 'LR':
    f = handf(s)
    for d, q in DIG[s].items():
        if d == 0: a, b, l1, l2 = q; a, b = np.array(a), np.array(b); u = unit(b - a) * .85 + np.array([.45, .10, .10]); u = unit(u); P_ = [a, b, b + u * l1, b + u * (l1 + l2)]
        else:
            k, *L = q; k = np.array(k); u = unit([1, -.30 if s == 'L' else -.02, (.10, .03, -.05, -.13)[d - 1]]); u = unit(u); c = [u, unit(u + [0, .22, 0]), unit(u + [0, .40, 0])]; P_ = [k]
            for v, l in zip(c, L): P_.append(P_[-1] + v * l)
        W = [f(x) for x in P_]; FJ[s, d] = W[:3]; FT[s, d] = W[3]
if __name__ == '__main__': print({k: np.round(v, 3).tolist() for k, v in FJ.items()})
