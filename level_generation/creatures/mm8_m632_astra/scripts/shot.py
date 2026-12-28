"""The shot on our clock: 1.90 s, the string goes at 1.05 s. shot(code, t) gives hips, trunk, head, feet, weapon and left hand.
code 'S' is the clip in the game: the raise, turn and lowering follow the library's rifle raise and lower (donor M), the recoil its standing rifle shot (donor R), both taken
up to the native frames (rise out of the crouch, 34 degrees in the hips, muzzle to 47 degrees) and finished by hand. 'R', 'M', 'L' are the bare donors on this body, for comparison."""
import numpy as np
from functools import lru_cache
from scipy.interpolate import PchipInterpolator, CubicSpline
REL = 1.05
def _k(*p): p = np.array(p, float); return p[:, 0], p[:, 1:]
def keys(*p):
    """Smooth curve through keys (one or more values each), at rest at both ends, with the tangents of a tight spline: no flat stops between keys."""
    x, y = _k(*p); d = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b = (y[i] - y[i - 1]) / (x[i] - x[i - 1]), (y[i + 1] - y[i]) / (x[i + 1] - x[i]); m = (a * (x[i + 1] - x[i]) + b * (x[i] - x[i - 1])) / (x[i + 1] - x[i - 1]); lim = 3 * np.minimum(abs(a), abs(b)); d[i] = np.where(a * b > 0, np.sign(m) * np.minimum(abs(m), lim), 0)
    def f(t):
        t = float(np.clip(t, x[0], x[-1])); i = min(int(np.searchsorted(x, t, 'right')) - 1, len(x) - 2); h = x[i + 1] - x[i]; u = (t - x[i]) / h
        r = (2 * u ** 3 - 3 * u * u + 1) * y[i] + (u ** 3 - 2 * u * u + u) * h * d[i] + (3 * u * u - 2 * u ** 3) * y[i + 1] + (u ** 3 - u * u) * h * d[i + 1]; return r if len(r) > 1 else float(r[0])
    return f
def ss(a, b, t): u = np.clip((t - a) / (b - a), 0, 1); return float(u * u * (3 - 2 * u))
# ---- the clip in the game
HIP = keys((0, 0, 0, 0), (.15, 24, 16, -24), (.30, 20, -14, -12), (.46, 4, -50, 8), (.62, -8, -64, 19), (.80, -4, -56, 22), (.96, 2, -46, 17), (1.05, 4, -42, 14), (1.10, -2, -72, 0), (1.17, -12, -104, -22), (1.24, -8, -100, -28), (1.37, 10, -52, -4), (1.50, 26, -20, -16), (1.64, 22, 12, -14), (1.78, 5, 6, 3), (1.90, 0, 0, 0))
TURN = keys((0, 0), (.13, -4), (.30, 8), (.48, 26), (.64, 34), (.84, 32), (1.05, 32), (1.15, 38), (1.26, 35), (1.42, 24), (1.58, 9), (1.74, -2), (1.90, 0))
YAW = keys((0, 0), (.13, -7), (.30, 14), (.47, 42), (.62, 50), (.80, 46), (1.0, 47), (1.05, 47), (1.11, 56), (1.18, 60), (1.29, 52), (1.44, 30), (1.60, 8), (1.75, -5), (1.90, 0))
LEAN = keys((0, 0), (.15, 8), (.34, 5), (.50, -1), (.64, 0), (.84, 3), (1.0, 6), (1.05, 6.5), (1.10, -4), (1.18, -13), (1.25, -11), (1.38, 1), (1.52, 9), (1.68, 5), (1.80, -1), (1.90, 0))
ROLL = keys((0, 0), (.16, 3), (.44, -2), (.64, -4), (.84, -3), (1.05, -3.5), (1.17, -8), (1.32, -3), (1.50, 4), (1.70, 2), (1.90, 0))
NOD = keys((0, 0), (.14, -7), (.36, -3), (.55, .2), (.68, 3), (.88, 1), (1.05, 2), (1.09, 3), (1.17, -9), (1.27, -7), (1.42, 3), (1.58, -4), (1.76, 1), (1.90, 0))
TILT = keys((0, 0), (.16, 1), (.42, -4), (.60, -13), (.72, -15), (.90, -14), (1.05, -14.5), (1.13, -10), (1.22, -4), (1.40, 1), (1.60, 3), (1.90, 0))
LOOK = keys((0, 0), (.13, 4), (.40, -6.4), (.60, -8), (1.05, -8), (1.20, -10), (1.40, -4), (1.60, 3), (1.90, 0))                  # head turn against the chest's share: he keeps his eyes on the victim
PITCH = keys((0, -63.4), (.12, -62), (.27, -46), (.42, -18), (.54, 3), (.62, 6), (.72, -2.2), (.82, 1.3), (.92, -.7), (1.0, .3), (1.05, 0), (1.085, 17), (1.14, 40), (1.20, 48), (1.27, 44), (1.38, 22), (1.50, -8), (1.62, -40), (1.73, -58), (1.81, -63), (1.90, -63.4))
HEAD = keys((0, 22.4), (.12, 25), (.34, 12), (.52, -3), (.63, -2), (.74, 1), (.85, -.7), (.96, .4), (1.05, 0), (1.12, 8), (1.20, 15), (1.32, 15), (1.50, 18), (1.70, 20), (1.90, 22.4))
LIFT = keys((0, 0), (.12, -.025), (.26, .16), (.40, .62), (.53, 1.0), (.61, 1.03), (.70, 1), (1.05, 1), (1.24, 1), (1.36, .84), (1.50, .46), (1.64, .10), (1.74, -.035), (1.90, 0))
BUTT = keys((0, 0, 0, 0), (1.05, 0, 0, 0), (1.10, -4, -14, 2), (1.19, -22, 6, -62), (1.28, -34, 26, -92), (1.42, -20, 20, -50), (1.60, 0, 0, 0), (1.90, 0, 0, 0))      # after the shot the butt slips off the shoulder down to the breast, as in the native frame
DRAW = keys((0, 0, 0, 0), (.13, -14, 10, -12), (.27, -34, 66, 6), (.42, -22, 60, 20), (.58, 0, 0, 0), (1.34, 0, 0, 0), (1.50, -52, 62, 16), (1.63, -34, 46, 0), (1.77, 7, 22, 8), (1.90, 0, 0, 0))      # the weapon swings outside and in front of him on the way up and down
OUT = keys((0, 0), (.33, 0), (.45, -42), (.58, 0), (1.12, 0), (1.24, -50), (1.33, -72), (1.41, -58), (1.56, 0), (1.90, 0))                    # and the butt passes outside the beard
CATCH = keys((0, 0), (.14, .04), (.28, .38), (.40, .86), (.48, 1), (1.05, 1), (1.12, 1), (1.22, 1), (1.90, 1))
FREE = keys((1.05, 0), (1.067, .10), (1.083, .50), (1.105, 1), (1.90, 1))                                               # the left hand lets go: up with the kicking stock, then in one arc outwards and down
PATH = keys((1.05, -286, 499, 1044), (1.083, -222, 446, 1090), (1.10, -156, 440, 1098), (1.133, 24, 452, 1072), (1.167, 178, 460, 1020), (1.20, 275, 454, 970), (1.25, 346, 434, 908), (1.32, 388, 404, 828), (1.42, 402, 366, 730), (1.54, 398, 292, 590), (1.69, 380, 206, 492), (1.79, 370, 198, 512), (1.90, 322, 190, 514))
FIST = keys((0, 1), (.10, 1), (.24, .05), (.36, -.30), (.42, -.15), (.46, .2), (.51, .62), (.90, .62), (1.051, .63), (1.06, .25), (1.068, -.05), (1.09, -.15), (1.17, -.22), (1.26, -.25), (1.38, .15), (1.54, .85), (1.70, 1), (1.90, 1))      # his left: 1 a fist, .62 round the stock, 0 loose, below open
TRIG = keys((0, 1), (.20, 1), (.50, .1), (.86, .1), (.98, .45), (1.045, 1), (1.20, 1), (1.90, 1))                                # finger along the wood, then round the trigger
STEP = ((.07, .43), (1.44, 1.80))
def stride(t):
    """Right foot: share of the step back, lift in mm, heel in degrees."""
    if t < 1.0: u = np.clip((t - STEP[0][0]) / (STEP[0][1] - STEP[0][0]), 0, 1); s = u * u * (3 - 2 * u); d = 1
    else: u = np.clip((t - STEP[1][0]) / (STEP[1][1] - STEP[1][0]), 0, 1); s = 1 - u * u * (3 - 2 * u); d = -1
    up = np.sin(np.pi * u) ** 1.3; return s, 58 * up, (-20 * np.sin(np.pi * min(1, u / .62)) if u < .62 else 11 * np.sin(np.pi * (u - .62) / .38)) if d < 0 else (12 * np.sin(np.pi * min(1, u / .5)) if u < .5 else -16 * np.sin(np.pi * (u - .5) / .5))
def shot(code, t):
    t = float(np.clip(t, 0, 1.9))
    if code == 'S':
        st, up, heel = stride(t); br = .5 - .5 * np.cos(2 * np.pi * (t - .60) / .62); br = br * ss(.55, .70, t) * ss(1.10, 1.04, t)                # one breath: in while he settles, half out, held
        return dict(hip=HIP(t), turn=TURN(t), yaw=YAW(t), lean=LEAN(t) - 1.2 * br, roll=ROLL(t), nod=NOD(t), tilt=TILT(t), look=LOOK(t), pitch=PITCH(t), heading=HEAD(t), lift=LIFT(t), butt=BUTT(t), draw=DRAW(t) + np.array([OUT(t), 0, 0]), catch=CATCH(t), free=FREE(t), path=PATH(t), fist=FIST(t), trig=TRIG(t), step=st, up=up, heel=heel, breath=br, aim=ss(.18, .58, t) * ss(1.72, 1.26, t))
    from donor_shot import channels
    c = channels(code, t); r = c['ref']; w0, w1 = dict(R=((.08, .62), (1.30, 1.9)), M=((.0, .40), (1.46, 1.9)), L=((.08, .62), (1.32, 1.9)))[code]; w = ss(*w0, t) * ss(w1[1], w1[0], t); st, up, heel = stride(t)
    lf = ss(.10, .60, t) * ss(1.80, 1.36, t) if code != 'M' else ss(.10, .46, t) * ss(1.84, 1.36, t)
    return dict(hip=(c['hip'] + [0, -46, 0]) * [1, .75, 1] * w, turn=c['turn'] * w, yaw=c['yaw'] * w, lean=c['lean'] * w, roll=c['side'] * w, nod=4 * w, tilt=-13 * w, look=0, pitch=-60 * (1 - lf) + c['pitch'] * w * lf - r['pitch'] * lf, heading=22 * (1 - lf) - c['heading'] * w * lf * .5, lift=lf, butt=c['hand'] * [1, 1, 1] * .8 * w * (t > REL), draw=np.zeros(3), catch=ss(.12, .56, t), free=ss(1.36, 1.6, t),
                path=np.array([322., 190, 514]), fist=1 - .4 * lf, trig=1, step=st, up=up, heel=heel, breath=0, aim=lf)
