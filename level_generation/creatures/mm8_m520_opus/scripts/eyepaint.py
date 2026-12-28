"""The eye as a picture in space: colour(p) for points on the ball at rest (m): warm white with fine veins at both sides, green iris with fibres and a dark ring, dark pupil, shade under the upper lid. No highlight: that comes from the material."""
from geo import *
EY = json.loads((P / 'work/frozen/eye.json').read_text()); EC, IR = np.array(EY['c']), EY['iris']
def colour(p):
    q = p - EC; x, z = q[:, 0], q[:, 2] + .001; r = np.hypot(x, z) / IR; a = np.arctan2(z, x); mix = lambda A, B, t: np.asarray(A, float) * (1 - t)[:, None] + np.asarray(B, float) * t[:, None]; rng = np.random.default_rng(7)
    c = mix((.80, .755, .66), (.70, .52, .42), ss(1.35, 2.45, np.abs(x) / IR)); v = np.zeros(len(p))      # reddish towards the corners
    for _ in range(16): s = rng.choice([-1, 1]); z0, m, w, f, h = rng.uniform(-.6, .6), rng.uniform(-.25, .25), rng.uniform(.012, .024), rng.uniform(4, 9), rng.uniform(0, 6); u = s * x / IR; v = np.maximum(v, np.exp(-((z / IR - z0 - m * (u - 1.2) - .05 * np.sin(f * u + h)) / w) ** 2) * ss(1.25 + rng.uniform(0, .4), 2.1, u))
    c = mix(c, (.60, .20, .15), .55 * v); fib = .5 + .5 * (.5 * np.sin(a * 41 + 2.2 * np.sin(a * 7)) + .5 * np.sin(a * 67 + 1.7 * np.sin(a * 5 + 1))); g = mix((.17, .33, .10), (.42, .52, .17), fib * ss(.35, .75, r)); g = mix(g, (.44, .40, .13), .7 * ss(.62, .40, r)); g = mix(g, (.035, .075, .025), ss(.78, 1., r)); g = mix(g, (.012, .012, .010), ss(.46, .40, r)); c = c * ss(.95, 1.05, r)[:, None] + g * (1 - ss(.95, 1.05, r))[:, None]
    up = EY['up'] * np.sqrt(np.clip(1 - (x / EY['half']) ** 2, 0, 1)); return c * (1 - .58 * ss(.010, -.001, up - q[:, 2]))[:, None]
