"""Previews of Terrify's and Whirlwind's looks without the game: a small software renderer for the generated effect
library (fixed sprites and sprite systems; no ribbons, models or sounds), drawn with the library's own sprite
textures from three cameras: from above (with the reach of the ability as a thin circle), from the Barbarian's eyes
(176 above his feet, 60 degree vertical field of view, +X ahead, sprites whose centre is behind the eye dropped as
the renderer does) and from a third-person camera behind him.

python3 -I level_generation/ui/advanced_classes_effects_20261211/scripts/preview_fury_solo.py \
    --library <projectile_library.yml> [--out <dir>]

Writes previews/terrify_*.png and previews/whirlwind_*.png (one strip per camera, times in the labels).
"""
import argparse
import math
import random
import re
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
TEXTURES = ROOT / "assets_dev/engine/effects/authored/textures"
SPRITES = ROOT / "assets_dev/engine/effects/authored/sprites"
WIDTH, HEIGHT = 480, 270
EYE = 176.0
_textures = {}


def texture(resource):
    name = resource.split("/")[-1]
    if name not in _textures:
        sprite = yaml.safe_load((SPRITES / f"{name}.yml").read_text())
        frame = sprite["frames"][0].split("/")[-1]
        image = Image.open(TEXTURES / f"{frame}.png").convert("RGBA")
        _textures[name] = (np.asarray(image, dtype=np.float32) / 255.0, sprite.get("logicalWidth", 128),
                           sprite.get("logicalHeight", 128))
    return _textures[name]


def lerp_keys(keys, phase, field):
    if not keys:
        return None
    if phase <= keys[0]["time"]:
        return keys[0][field]
    for left, right in zip(keys, keys[1:]):
        if phase < right["time"]:
            amount = (phase - left["time"]) / max(right["time"] - left["time"], 1e-6)
            a, b = left[field], right[field]
            if isinstance(a, list):
                return [x + (y - x) * amount for x, y in zip(a, b)]
            return a + (b - a) * amount
    return keys[-1][field]


def colour(keys, phase):
    rgb = lerp_keys(keys, phase, "rgb")
    transparency = lerp_keys(keys, phase, "transparency")
    return np.array(rgb, dtype=np.float32) / 255.0, 1.0 - transparency / 255.0


class Camera:
    def __init__(self, position=None, target=None, top=None):
        self.top = top
        if top:
            return
        self.position = np.array(position, dtype=np.float64)
        forward = np.array(target, dtype=np.float64) - self.position
        self.forward = forward / np.linalg.norm(forward)
        right = np.cross(self.forward, [0, 0, 1])
        self.right = right / np.linalg.norm(right)
        self.up = np.cross(self.right, self.forward)
        self.focal = (HEIGHT / 2) / math.tan(math.radians(30))

    def project(self, point):
        """Screen x, y and depth of a world point (None behind the eye)."""
        if self.top:
            return np.array([WIDTH / 2 + point[1] * -1 * (HEIGHT / 2) / self.top + 0.0,
                             HEIGHT / 2 - point[0] * (HEIGHT / 2) / self.top]), 1.0
        relative = np.asarray(point, dtype=np.float64) - self.position
        depth = relative @ self.forward
        if depth <= 1.0:
            return None, depth
        x = relative @ self.right * self.focal / depth
        y = relative @ self.up * self.focal / depth
        return np.array([WIDTH / 2 + x, HEIGHT / 2 - y]), depth

    def facing(self):
        if self.top:
            return np.array([0.0, -1.0, 0.0]), np.array([1.0, 0.0, 0.0])
        return self.right, self.up


def draw_quad(canvas, camera, centre, right, up, image, rgb, alpha, blend):
    """right and up: half extents of the quad in world units."""
    if alpha <= 0.003:
        return
    corners = [centre - right + up, centre + right + up, centre + right - up, centre - right - up]
    projected = []
    for corner in corners:
        point, _ = camera.project(corner)
        if point is None:
            return
        projected.append(point)
    projected = np.array(projected)
    low = np.floor(projected.min(axis=0)).astype(int)
    high = np.ceil(projected.max(axis=0)).astype(int)
    low = np.maximum(low, 0)
    high = np.minimum(high, [WIDTH - 1, HEIGHT - 1])
    if (high < low).any():
        return
    # Homography from the unit square (u, v) to the screen quad, inverted per pixel.
    source = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=np.float64)
    rows = []
    for (u, v), (x, y) in zip(source, projected):
        rows.append([u, v, 1, 0, 0, 0, -x * u, -x * v, -x])
        rows.append([0, 0, 0, u, v, 1, -y * u, -y * v, -y])
    _, _, vt = np.linalg.svd(np.array(rows))
    matrix = vt[-1].reshape(3, 3)
    try:
        inverse = np.linalg.inv(matrix)
    except np.linalg.LinAlgError:
        return
    ys, xs = np.mgrid[low[1]:high[1] + 1, low[0]:high[0] + 1]
    points = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5, np.ones(xs.size)])
    mapped = inverse @ points
    u = mapped[0] / mapped[2]
    v = mapped[1] / mapped[2]
    inside = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
    if not inside.any():
        return
    pixels, (tw, th) = image, image.shape[1::-1]
    tu = np.clip((u[inside] * tw).astype(int), 0, tw - 1)
    tv = np.clip((v[inside] * th).astype(int), 0, th - 1)
    texel = pixels[tv, tu]
    weight = texel[:, 3] * alpha
    tint = texel[:, :3] * rgb
    px = xs.ravel()[inside]
    py = ys.ravel()[inside]
    if blend == "additive":
        np.add.at(canvas, (py, px), tint * weight[:, None])
    else:
        canvas[py, px] = canvas[py, px] * (1 - weight[:, None]) + tint * weight[:, None]


def offset_of(component):
    return np.array(component.get("offset", [0, 0, 0]), dtype=np.float64)


def fixed_sprites(definition, time, scale):
    items = []
    for component in definition["components"]:
        if component["type"] != "sprite":
            continue
        start, end = component["start_seconds"], component["end_seconds"]
        if not start <= time < end:
            continue
        phase = (time - start) / (end - start)
        motion = lerp_keys(component.get("motion_keys"), phase, "value") or [0, 0, 0]
        centre = (offset_of(component) + np.array(motion)) * scale
        size = lerp_keys(component["scale_keys"], phase, "value") * scale
        rgb, alpha = colour(component["color_keys"], phase)
        items.append({"centre": centre, "size": size, "rgb": rgb, "alpha": alpha, "component": component})
    return items


def particles(definition, time, scale, seed=7):
    """Every live particle at time: emissions re-simulated from the start."""
    generator = random.Random(seed)
    items = []
    step = 1 / 120
    for component in definition["components"]:
        if component["type"] != "sprite_system":
            continue
        start, end = component["start_seconds"], component["end_seconds"]
        lifetime = component["particle_lifetime_seconds"]
        emissions = []
        offset = offset_of(component)

        def centre_at(moment):
            phase = (moment - start) / max(end - start, 1e-6)
            motion = lerp_keys(component.get("motion_keys"), min(max(phase, 0), 1), "value") or [0, 0, 0]
            return (offset + np.array(motion)) * scale

        if "emission_distance" in component:
            spacing = component["emission_distance"] * scale
            previous = centre_at(start)
            travelled = spacing
            moment = start
            while moment < min(end, time):
                current = centre_at(moment)
                segment = np.linalg.norm(current - previous)
                travelled += segment
                while travelled >= spacing:
                    travelled -= spacing
                    emissions.append((moment, current))
                previous = current
                moment += step
        else:
            interval = component["emission_interval_seconds"]
            moment = start
            while moment < end and moment <= time:
                emissions.append((moment, centre_at(moment)))
                moment += interval
        shape = component.get("emission_shape", "sphere")
        radius = component["radius"] * scale
        speed = component["velocity"] * scale
        wind = np.array(component.get("wind_direction", [0, 0, 0])) * component.get("wind_amount", 0) * scale
        for born, centre in emissions:
            for _ in range(component["sprites_per_emission"]):
                direction = np.array([generator.uniform(-1, 1) for _ in range(3)])
                if shape == "plane_out":
                    direction[2] = 0
                direction /= max(np.linalg.norm(direction), 1e-6)
                age = time - born
                if age < 0 or age >= lifetime:
                    continue
                velocity = direction * speed
                position = centre + direction * radius + (velocity + wind) * age
                phase = age / lifetime
                rgb, alpha = colour(component["color_keys"], phase)
                size = lerp_keys(component["scale_keys"], phase, "value") * scale
                items.append({"centre": position, "size": size, "rgb": rgb, "alpha": alpha, "velocity": velocity,
                              "component": component})
    return items


def render(definition, time, scale, camera, reach):
    canvas = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    if camera.top:
        canvas[:] = (0.16, 0.17, 0.14)
    else:
        horizon = camera.project(camera.position + camera.forward * 1e5 * np.array([1, 1, 0]))[0]
        row = int(horizon[1]) if horizon is not None else 0
        canvas[:] = (0.12, 0.13, 0.17)
        canvas[max(row, 0):] = (0.16, 0.17, 0.14)
    items = fixed_sprites(definition, time, scale) + particles(definition, time, scale)
    # Alpha sprites first, then the additive light over them.
    items.sort(key=lambda item: item["component"]["blend"] == "additive")
    camera_right, camera_up = camera.facing()
    for item in items:
        component = item["component"]
        image, logical_width, logical_height = texture(component["sprite_resource"])
        half_w = item["size"] * logical_width / 2 * component.get("stretch_u", 1)
        half_h = item["size"] * logical_height / 2 * component.get("stretch_v", 1)
        alignment = component.get("alignment", "camera_facing")
        if not camera.top and camera.project(item["centre"])[0] is None:
            continue
        if alignment == "world_plane":
            right = np.array(component["plane_right"], dtype=np.float64)
            up = np.array(component["plane_up"], dtype=np.float64)
        elif alignment == "velocity" and np.linalg.norm(item.get("velocity", [0, 0, 0])) > 1e-6:
            right = item["velocity"] / np.linalg.norm(item["velocity"])
            view = camera.position - item["centre"] if not camera.top else np.array([0, 0, 1.0])
            up = np.cross(view, right)
            up /= max(np.linalg.norm(up), 1e-6)
        else:
            right, up = camera_right, camera_up
        draw_quad(canvas, camera, item["centre"], right * half_w, up * half_h, image, item["rgb"], item["alpha"],
                  component["blend"])
    image = Image.fromarray((np.clip(canvas, 0, 1) * 255).astype(np.uint8))
    draw = ImageDraw.Draw(image)
    if camera.top:
        pixels = reach * (HEIGHT / 2) / camera.top
        draw.ellipse([WIDTH / 2 - pixels, HEIGHT / 2 - pixels, WIDTH / 2 + pixels, HEIGHT / 2 + pixels],
                     outline=(90, 140, 200))
        draw.polygon([(WIDTH / 2, HEIGHT / 2 - 10), (WIDTH / 2 - 5, HEIGHT / 2 + 4), (WIDTH / 2 + 5, HEIGHT / 2 + 4)],
                     fill=(220, 220, 220))
    return image


def strip(definition, times, scale, camera, reach, title):
    frames = [render(definition, time, scale, camera, reach) for time in times]
    sheet = Image.new("RGB", (WIDTH * 4 + 30, (HEIGHT + 20) * math.ceil(len(frames) / 4) + 24), (25, 25, 25))
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 6), title, fill=(230, 230, 230))
    for index, (time, frame) in enumerate(zip(times, frames)):
        x = 6 + (index % 4) * (WIDTH + 6)
        y = 24 + (index // 4) * (HEIGHT + 20)
        sheet.paste(frame, (x, y))
        draw.text((x + 4, y + HEIGHT + 3), f"t = {time:.2f} s", fill=(200, 200, 200))
    return sheet


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=STUDY / "previews")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    # Each effect is dumped on its own, so anchors (&id001) repeat from effect to effect: legal YAML that PyYAML
    # refuses. Number them per effect.
    lines = []
    effect_index = 0
    for line in args.library.read_text().split("\n"):
        if line.startswith("- id: "):
            effect_index += 1
        lines.append(re.sub(r"([&*])id(\d+)", lambda match: f"{match[1]}e{effect_index}_{match[2]}", line))
    library = {item["id"]: item for item in yaml.safe_load("\n".join(lines))["effects"]}
    terrify = library["openyamm:fx/impact/fury_terrify"]
    whirlwind = library["openyamm:fx/impact/fury_whirlwind_spin"]
    eye = Camera((0, 0, EYE), (100, 0, EYE - 18))
    behind = Camera((-520, -120, 380), (180, 0, 40))
    terrify_times = [0.04, 0.1, 0.18, 0.26, 0.36, 0.48, 0.62, 0.8]
    whirl_times = [0.03, 0.09, 0.15, 0.21, 0.28, 0.35, 0.42, 0.52]
    outputs = {
        "terrify_top_scale1.png": strip(terrify, terrify_times, 1.0, Camera(top=600), 512,
                                        "Terrify from above, scale 1 (blue circle: 512; arrow: +X, the view)"),
        "terrify_top_scale1_5.png": strip(terrify, terrify_times, 1.5, Camera(top=830), 768,
                                          "Terrify from above, scale 1.5 (Grandmaster; blue circle: 768)"),
        "terrify_eye.png": strip(terrify, terrify_times, 1.0, eye, 512, "Terrify from the Barbarian's eyes, scale 1"),
        "terrify_eye_scale1_5.png": strip(terrify, terrify_times, 1.5, eye, 768,
                                          "Terrify from the Barbarian's eyes, scale 1.5"),
        "terrify_behind.png": strip(terrify, terrify_times, 1.0, behind, 512, "Terrify, third-person camera"),
        "whirlwind_top.png": strip(whirlwind, whirl_times, 1.0, Camera(top=450), 407,
                                   "One Whirlwind spin from above (blue circle: 407, melee reach; arrow: +X)"),
        "whirlwind_eye.png": strip(whirlwind, whirl_times, 1.0, eye, 407, "One Whirlwind spin from the eyes"),
        "whirlwind_behind.png": strip(whirlwind, whirl_times, 1.0, behind, 407,
                                      "One Whirlwind spin, third-person camera"),
    }
    for name, sheet in outputs.items():
        sheet.save(args.out / name)
        print("wrote", (args.out / name).relative_to(ROOT) if (args.out / name).is_relative_to(ROOT) else name)


if __name__ == "__main__":
    main()
