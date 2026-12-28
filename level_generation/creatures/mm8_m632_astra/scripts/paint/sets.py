"""The paint sets: which pieces stand in one picture, each item apart from the others so that nothing hides anything. Shared by views.py and project.py. 'Bark<' = only the triangles on his right (x < 0), 'Bark>' on his left."""
import math
import numpy as np
def both(*n): return [[x + s for x in n] for s in '<>']   # his right side stands on the left in the front picture
F4 = ('front', 'left', 'back', 'right')
SETS = dict(
    face=dict(which='Head', items=[['Skin', 'Eye', 'Iris', 'Pupil', 'BrowL', 'BrowR']], views=F4 + ('half_l', 'half_r'), tol=.003),
    beard=dict(which='Head', items=[['Beard', 'MoustacheL', 'MoustacheR']], views=F4, tol=.005),
    locks=dict(which='Head', items=[['Strand', 'Tip']], views=('front', 'back'), tol=.003),
    hair=dict(which='Head', items=[['HairCap'], ['Plait', 'Tie', 'Tail']], views=F4, tol=.004),
    helmet=dict(which='Head', items=[['Helm', 'Rim', 'Comb', 'Guard', 'Boss']], views=F4 + ('top',), tol=.004),
    horns=dict(which='Head', items=both('Socket', 'Horn'), views=F4, tol=.004),
    hides=dict(which='Body', items=both('Bark'), views=F4 + ('top',), tol=.006),
    yoke=dict(which='Body', items=[['Yoke']], views=('front', 'left', 'back', 'right', 'top'), tol=.005),
    thorns=dict(which='Body', items=both('Spike'), views=('front', 'left', 'back', 'right'), tol=.003),
    mail=dict(which='Body', items=[['Hauberk']], views=F4, tol=.005),
    skirt=dict(which='Body', items=[['Scales']], views=F4, tol=.005),
    linen=dict(which='Body', items=[['Apron']], views=F4, tol=.004),
    violet=dict(which='Body', items=[['Mantle']], views=F4, tol=.004),
    sleeves=dict(which='Body', items=both('Sleeve'), views=F4, tol=.004),
    linings=dict(which='Body', items=both('LiningR', 'LiningL'), views=('below', 'low_l', 'low_r'), tol=.003),
    belt=dict(which='Body', items=[['Belt', 'Buckle', 'Ring', 'Pin', 'BeltStud']], views=F4, tol=.004),
    arms=dict(which='Body', items=both('ArmR', 'ArmL'), views=F4, tol=.004),
    hands=dict(which='Body', items=both('PalmR', 'PalmL'), views=F4, tol=.003),
    legs=dict(which='Body', items=both('LegR', 'LegL'), views=F4, tol=.004),
    bracers=dict(which='Body', items=both('BracerR', 'BracerL', 'RimR', 'RimL', 'StudR', 'StudL'), views=F4, tol=.004),
    boots=dict(which='Body', items=both('BootR', 'BootL'), views=F4 + ('top',), tol=.005),
    cuffs=dict(which='Body', items=both('MailCuff'), views=('front', 'left', 'back', 'right'), tol=.005),
    bow=dict(which='Bow', items=[['Stock', 'Butt', 'Limb', 'Nock', 'Rail', 'Ferrule']], views=('top', 'left', 'right', 'below'), tol=.003),
    bolt=dict(which='Body', items=[['Quarrel', 'Point', 'Flight'], ['String']], views=('top', 'left'), tol=.003))
VIEW = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0), half_l=(45, 5), half_r=(-45, 5), top=(0, 89.9), below=(0, -89.9), low_l=(90, -40), low_r=(-90, -40))
def pick(q, item):
    x = q['v'][q['f']].mean(1)[:, 0]; k = np.zeros(len(q['f']), bool)
    for n in item: s = n[-1]; m = q['part'] == n.rstrip('<>'); k |= m & (x < 0 if s == '<' else x > 0 if s == '>' else True)
    return k
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; it = [q['v'][np.unique(q['f'][pick(q, i)])] for i in S['items']]; out = {}; need = 0; assert all(map(len, it)), s
    for v in S['views']:
        d, r, u = axes(*VIEW[v]); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; gap = .10 * w[:, 0].mean(); tot = w[:, 0].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, 0] = p + w[i, 0] / 2; p += w[i, 0] + gap
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1].max())
    return out, need * 1.06
if __name__ == '__main__': print('pictures', sum(len(s['views']) for s in SETS.values()), 'sets', len(SETS))
