"""Original x4 masters for Bloodmoon Isle. Run pack.sh afterwards to cook both platform sizes."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = Path(__file__).resolve().parents[1] / "mods/bloodmoon_isle/assets/textures_x4"


def grain(side, seed):
    """Periodic mineral flecks and larger cloudy variations."""
    rng = np.random.default_rng(seed)
    field = np.zeros((side, side))
    for scale, weight in ((0, 5), (1, 4), (4, 4), (12, 3)):
        noise = gaussian_filter(rng.standard_normal(field.shape), scale, mode="wrap")
        field += noise * (weight / noise.std())
    return field


def save(name, rgb):
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(OUT / f"bloo_{name}.png")


def roof():
    # Eight courses of interlocking fish-scale tiles, four hand-fired tiles per course.
    y, x = np.indices((512, 512))
    flecks = grain(512, 17)
    x = x + flecks * 0.075
    y = y + np.roll(flecks, 32, axis=1) * 0.08
    row = np.floor(y / 64)
    u = x / 128 + row * 0.5
    rim = 62 - 108 * (u % 1 - 0.5) ** 2
    distance = rim - y % 64
    row += distance < 0
    u = x / 128 + row * 0.5
    seam = 128 * np.minimum(u % 1, 1 - u % 1)
    kiln = np.random.default_rng(42).uniform(-13, 12, (8, 4))
    variation = kiln[row.astype(int) % 8, np.floor(u).astype(int) % 4]
    tone = 1 + (variation + flecks) / 112
    tone += np.where((distance > 2) & (distance < 5), 0.22, 0)
    tone *= np.where(distance < -2, 0.72, 1)
    tone *= np.where((abs(distance) <= 2) | (seam < 1.5), 0.38, 1)
    save("tile", tone[..., None] * [137, 52, 45])


def lens(ash):
    # A bronze bezel, radial stained glass and an enamel flame or raindrop. Each fits one 64-unit panel.
    y, x = (np.indices((512, 512)) - 255.5) / 256
    r, a = np.hypot(x, y), np.arctan2(y, x)
    noise = grain(512, 29 if ash else 31)
    brass = np.array([184, 130, 65])
    glass = np.array([184, 54, 25] if ash else [26, 114, 152])
    rgb = np.full((*r.shape, 3), [45., 39., 44.])
    rgb[r < .93] = brass * .58
    rgb[r < .86] = [34, 24, 28]
    ray = np.sin(12 * a)
    panes = (r < .81) & (abs(ray) > .085)
    rgb[panes] = glass * (1.05 + .25 * np.sign(ray[panes])[:, None])
    rgb[r < .59] = [37, 24, 32]
    rgb[r < .54] = glass * .42
    for radius in (.95, .88, .82, .58, .54):
        rgb[abs(r - radius) < .012] = brass
    studs = np.hypot(r - .71, np.sin(12 * a + np.pi / 2) / 14)
    rgb[studs < .037] = [64, 40, 30]
    rgb[studs < .025] = [242, 206, 132]
    # The tear has a rounded base and a pointed crown. The flame curls towards its tip.
    v = np.clip((y + .44) / .81, 0, 1)
    width = .69 * v * np.sqrt(1 - v)
    u = x + (.13 * np.sin(7 * v) * (1 - v) if ash else 0)
    rgb[abs(u) < width] = [255, 213, 122] if ash else [177, 235, 230]
    rgb[(abs(u) < width * .54) & (v > .35) & (v < .91)] = glass
    rgb += noise[..., None]
    save("ash" if ash else "rain", rgb.reshape(256, 2, 256, 2, 3).mean(axis=(1, 3)))


if __name__ == "__main__":
    roof()
    lens(False)
    lens(True)
