"""Burning-orb textures (our own procedural art): a tileable domain-warped fbm swirl in u and v, coloured through an
ember ramp. Writes textures/orb_core_<tier>.png (opaque core: deep red -> orange -> yellow-white streaks) and
textures/orb_shell.png (RGBA flame shell: alpha from the swirl, for the blended outer layer). Variant ramps for the
boss (white-gold) as orb_core_boss.png / orb_shell_boss.png. Args: none"""
import os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 512
rng = np.random.default_rng(7)


def tile_noise(freq):
    g = rng.standard_normal((freq, freq))
    G = np.fft.fft2(g)
    big = np.zeros((N, N), complex)
    h = freq // 2
    big[:h, :h] = G[:h, :h]; big[-h:, :h] = G[-h:, :h]; big[:h, -h:] = G[:h, -h:]; big[-h:, -h:] = G[-h:, -h:]
    r = np.real(np.fft.ifft2(big)); return (r - r.mean()) / (r.std() + 1e-9)


def fbm(octaves):
    return sum(tile_noise(4 * 2 ** k) * 0.55 ** k for k in range(octaves))


def warp(f, dx, dy):
    y, x = np.mgrid[0:N, 0:N]
    xi = (x + dx).astype(int) % N; yi = (y + dy).astype(int) % N
    return f[yi, xi]


base = fbm(6)
wx, wy = fbm(4) * 40, fbm(4) * 40
s = warp(base, wx, wy)
s = warp(s, fbm(3) * 18 + 25 * np.sin(np.linspace(0, 2 * np.pi, N))[None, :], fbm(3) * 18)   # swirl streaks
s = (s - s.min()) / (s.max() - s.min())


def ramp(t, stops):
    xs = np.array([p for p, _ in stops]); cs = np.array([c for _, c in stops], float)
    return np.stack([np.interp(t, xs, cs[:, k]) for k in range(3)], -1)


EMBER = [(0.0, (60, 6, 2)), (0.35, (170, 30, 4)), (0.55, (240, 95, 10)), (0.75, (255, 170, 40)), (0.9, (255, 225, 120)), (1.0, (255, 250, 220))]
YELLOW = [(0.0, (90, 20, 2)), (0.35, (210, 80, 8)), (0.55, (250, 160, 30)), (0.75, (255, 215, 80)), (0.9, (255, 240, 170)), (1.0, (255, 252, 235))]
WHITE = [(0.0, (70, 40, 10)), (0.35, (190, 120, 30)), (0.55, (245, 200, 90)), (0.75, (255, 235, 170)), (0.9, (255, 250, 225)), (1.0, (255, 255, 255))]
t = np.clip(s ** 1.15, 0, 1)
for tag, R in (('_a', EMBER), ('_b', YELLOW), ('_c', WHITE)):
    Image.fromarray(ramp(t, R).astype(np.uint8)).save(os.path.join(HERE, 'textures', f'orb_core{tag}.png'))
    a = np.clip((s - 0.42) / 0.45, 0, 1) ** 1.3
    rgb = ramp(np.clip(0.3 + 0.6 * s, 0, 1), R)
    Image.fromarray(np.dstack([rgb, a * 235]).astype(np.uint8), 'RGBA').save(os.path.join(HERE, 'textures', f'orb_shell{tag}.png'))
print('ORBTEX written')
