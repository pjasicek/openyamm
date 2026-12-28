"""The rat head as one closed skin, mouth cavity included, as a distance field (symmetric; x >= 0 is sculpted). Coordinates: (x, forward, z) as read from the sprite's side view.
eyes, teeth, tongue and whiskers are parts of their own (mouth.py)."""
from sdf import *
from joints import f as W_
UP = (0, 0, 1)
SH = np.array([0., .008, -.006])                            # the whole head this much back and up from the sprite's place (user: more back and up)
def fr(p):
    """world -> (x >= 0, forward, z) in the sprite's side-view place"""
    return np.c_[np.abs(p[:, 0]), -p[:, 1], p[:, 2]] + SH * [0, 1, 1]
def to(q):                                                  # and back, for points of the right-hand side given as (x, forward, z)
    q = np.asarray(q, float) - SH * [0, 1, 1]
    return np.stack([q[..., 0], -q[..., 1], q[..., 2]], -1)
EYE = np.array([.0635, .462, 1.398]); ER = .0195            # eyeball, sprite: dark bead 4 cm wide
EOUT = unit([.86, .42, .27])
EAR = np.array([.083, .378, 1.460])                         # root of the ear
# (0, forward, z, half width, height above, height below, power)
SKULL = Tube([(0, .285, 1.392, .070, .078, .080, 2.1), (0, .335, 1.402, .086, .100, .095, 2.15), (0, .39, 1.402, .087, .103, .098, 2.15), (0, .44, 1.390, .078, .096, .088, 2.15), (0, .49, 1.368, .062, .076, .068, 2.2),
              (0, .535, 1.345, .048, .063, .052, 2.3), (0, .575, 1.327, .0375, .049, .040, 2.3), (0, .604, 1.3180, .0275, .0370, .0300, 2.25), (0, .624, 1.3150, .0185, .0235, .0210, 2.2)], UP)
JAW = Tube([(0, .33, 1.300, .050, .045, .040, 2.2), (0, .39, 1.283, .053, .034, .032, 2.3), (0, .44, 1.268, .044, .026, .026, 2.4), (0, .485, 1.252, .032, .020, .021, 2.4), (0, .522, 1.240, .021, .016, .017, 2.3), (0, .538, 1.236, .013, .012, .013, 2.2)], UP)
# the slit between the lips: seen from the side a wedge from the corner of the mouth to the front
CORNER = np.array([.418, 1.298]); UPL = np.array([[.418, 1.298], [.46, 1.301], [.50, 1.299], [.545, 1.292], [.585, 1.287], [.70, 1.282]]); LOL = np.array([[.418, 1.298], [.455, 1.285], [.50, 1.262], [.535, 1.250], [.56, 1.240], [.70, 1.19]])
def lips(p):
    """(height above the lower lip's line, height below the upper lip's line, distance ahead of the corner)"""
    y, z = p[:, 1], p[:, 2]
    return z - np.interp(y, LOL[:, 0], LOL[:, 1]), np.interp(y, UPL[:, 0], UPL[:, 1]) - z, y - CORNER[0]
def eye_frame():
    o = EOUT; a = unit(np.cross([0, 0, 1.], o)); a = unit(np.array([-.36, .90, -.26]) - (np.array([-.36, .90, -.26]) @ o) * o); return np.stack([a, np.cross(o, a), o])      # along the slit (forward and a little down), across, outwards
EF = eye_frame()
def slit_(x, y):
    """< 1 in the opening of the lids; x along the slit towards the nose, y up. The upper lid hangs lower in front: a wicked look"""
    a = np.sqrt((x / .0195) ** 2 + ((y - .0010 + 4.2 * x ** 2) / np.where(y > 0, .0152, .0138)) ** 2); b = 1 + (y - (.0078 - .42 * x)) / .011; return a + np.logaddexp(0, (b - a) / .06) * .06
def ear(p, grow=0.):
    """A thin round shell, cupped forwards and outwards."""
    q = p - EAR
    n = unit([.52, .80, .28]); u = unit(np.array([.30, -.18, 1.]) - np.array([.30, -.18, 1.]) @ n * n); s = np.cross(u, n)      # opening direction, up, sideways
    x, y, z = q @ s, q @ u, q @ n
    yy = y - .034
    r = np.sqrt((x / .0350) ** 2 + (yy / np.where(yy > 0, .0435, .050)) ** 2)      # round leaf, longer below
    cup = -.020 + .30 * (x ** 2 + yy ** 2) / .040 + .10 * np.abs(x)      # bowl
    t = .0034 + .0016 * ss(.55, .95, r) + .010 * ss(-.008, -.040, yy)
    d = np.maximum(np.abs(z - cup) - t, (r - 1) * .036)
    return smax(np.abs(z - cup) - t, (r - 1) * .036, .006) - .0006
def nosepad(q):
    """the bare nose, q as in fr()"""
    n = smin(cone(q, (0, .606, 1.3400), (0, .6260, 1.3290), .0085, .0098), egg(q, (.0088, .6230, 1.3225), (.0078, .0115, .0098)), .008); n = smin(n, cone(q, (0, .626, 1.324), (0, .6200, 1.3040), .0070, .0036), .008)      # a wedge that grows out of the bridge: broad above, narrow to the lip
    return n
def field(p, detail=True):
    q = fr(p); x, y, z = q.T
    d = SKULL(q)
    d = smin(d, egg(q, (.052, .388, 1.345), (.036, .060, .046)), .040)               # the chewing muscle
    d = smin(d, egg(q, (.056, .430, 1.352), (.024, .058, .015), [[1, .25, 0], [-.25, 1, -.18], [0, .18, 1]]), .024)      # cheek bone under the eye
    d = smin(d, cone(q, (.0440, .524, 1.3860), (.0670, .432, 1.4370), .0080, .0185), .022)      # brow: comes down towards the nose, an angry line over the eye
    d = smin(d, cone(q, (.0200, .556, 1.3125), (.0100, .6120, 1.3150), .0240, .0150), .016)               # whisker pad
    d = smin(d, cone(q, (0, .47, 1.446), (0, .622, 1.3345), .024, .0095), .022)          # bridge of the nose, slightly raised
    d = smin(d, cone(q, (0, .33, 1.500), (0, .42, 1.488), .012, .010), .035)           # crest of the skull
    nose = nosepad(q)
    d = smin(d, nose, .012)
    if detail:
        d = cut(d, cone(q, (.0120, .6370, 1.3195), (.0172, .6275, 1.3215), .0036, .0032), .003)                          # nostril, open to the side
        d = cut(d, cone(q, (.0172, .6275, 1.3215), (.0190, .6150, 1.3290), .0024, .0010), .003)                          # its comma
        d = cut(d, cone(q, (0, .644, 1.318), (0, .622, 1.286), .0014, .0018), .005)                                     # groove under the nose
    jaw = JAW(q)
    jaw = smin(jaw, egg(q, (.040, .375, 1.292), (.026, .055, .034)), .03)
    up, dn, ah = lips(q)
    # upper and lower half stay apart along the slit, they meet at the corner
    d = smin(d, jaw, .012 + .030 * ss(.02, -.05, ah))
    slit = np.maximum(np.maximum(-up, -dn), -(ah + .0))                              # open wedge
    d = cut(d, slit, .0065)
    # the hollow inside: palate and floor, walls about 7 mm thick
    wide = np.interp(y, [.36, .42, .46, .50, .545, .585, .60], [.018, .030, .030, .025, .0185, .013, .006])
    top = np.interp(y, [.36, .42, .50, .58, .61], [1.306, 1.317, 1.318, 1.303, 1.293]); bot = np.interp(y, [.36, .42, .48, .515, .535], [1.284, 1.273, 1.249, 1.2415, 1.243])
    roof = top - .010 * (x / np.maximum(wide, 1e-3)) ** 2
    hollow = smax(smax(x - wide, np.maximum(z - roof, bot - z), .008), np.maximum(.345 - y, y - .604), .008)
    front = y - np.interp(z, [1.23, 1.255, 1.27, 1.285, 1.30], [.523, .530, .56, .597, .600])
    d = cut(d, smax(hollow, front, .006), .004)
    # lids: a rim round the eyeball, the ball itself lies in it
    e = (q - EYE) @ EF.T; r = np.linalg.norm(e, axis=1)
    alm = slit_(e[:, 0], e[:, 1])                                                     # the opening
    lid = np.maximum(r - (ER + .0046), -(e[:, 2] + .012))
    d = smin(d, lid, .012)
    d = cut(d, np.maximum((alm - 1) * .0148, -(e[:, 2] - .002)), .0042)               # the slit of the lids
    d = cut(d, r - (ER + .0004), .0012)
    if detail:
        d = d + .0016 * np.exp(-((r - ER - .0095) / .0022) ** 2) * ss(.2, .9, e[:, 2] / np.maximum(r, 1e-6))             # crease round the lids
    # ears
    d = smin(d, ear(q), .012)
    return d
if __name__ == '__main__':
    import sys, shot
    from nb import normals
    from PIL import Image
    h = float(sys.argv[1]) if len(sys.argv) > 1 else .0025
    V, Fc = surface(field, [-.13, -.69, 1.17], [.13, -.22, 1.60], h, sym=True, verbose='head'); V = relax(V, Fc, 2)
    np.savez(shot.W / 'head_try.npz', v=V, f=Fc)
    ey = [(s * EYE[0], EYE[1], EYE[2]) for s in (1, -1)]
    from nb import W
    b = surface(lambda p: ball(np.c_[np.abs(p[:, 0]), p[:, 1:]], to(EYE), ER), [-.1, -.5, 1.36], [.1, -.4, 1.44], .003)
    shot.COL.update(fur=(.30, .24, .18), eyeb=(.02, .015, .012)); ms = [(V, Fc, 'fur'), (b[0], b[1], 'eyeb')]
    kw = dict(h=1300, center=(0, -.42, 1.37), wide=.44)
    ims = [shot.small(shot.view(ms, d, **kw)) for d in ((-1, 0, 0), (0, -1, 0), (-.7, -.72, .12), (.0, -.35, .94), (-.45, -.8, -.4), (-.6, .75, .25))]
    shot.save(shot.vcat([shot.hcat(ims[:3]), shot.hcat(ims[3:])]), W / 'tmp/head.png')
