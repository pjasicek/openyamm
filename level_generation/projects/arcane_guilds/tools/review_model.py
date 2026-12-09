"""Builds a world's guild model, checks its faces (outward normals, texel range, texture names) and writes an OBJ
with the x4 textures for review renders (render_obj.py in Blender).

python3 -I review_model.py <world> [--stand-in]    (world: mm6, mm7, mm8)

Writes review/models/<world>[_<variant>]/..._guild.obj (+ .mtl) and prints face counts and problems.
--variant=<name> picks a model variant (mm7: harmondale, bracada).
"""
import importlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[2]
sys.path.insert(0, str(PROJECT / "tools"))
sys.path.insert(0, str(PROJECT / "models"))
import kit  # noqa: E402


def texture_files(world, names):
    """Logical size and x4 file per texture: the project's new textures first, else the world's own."""
    sizes, files = {}, {}
    for name in names:
        new_x4 = PROJECT / "textures" / world / "x4" / f"{name}.png"
        new_x1 = PROJECT / "textures" / world / "x1" / f"{name}.bmp"
        if new_x4.exists() and new_x1.exists():
            sizes[name], files[name] = Image.open(new_x1).size, new_x4
            continue
        source = ROOT / "assets_source/worlds" / world
        native = source / "textures" / f"{name}.bmp"
        if not native.exists():
            raise SystemExit(f"no texture {name} in {world}")
        sizes[name], files[name] = Image.open(native).size, source / "textures_x4" / f"{name}.png"
    return sizes, files


def check(models):
    problems = []
    for model in models:
        low, high = model.bounds()
        centre = (low + high) / 2
        for index, face in enumerate(model.faces):
            p = np.asarray(face["points"])
            n = kit.normal_of(p)
            mid = p.mean(axis=0)
            horizontal = np.hypot(n[0], n[1])
            if horizontal > 0.9 and np.dot(n[:2], mid[:2] - centre[:2]) < -1:
                problems.append(f"{model.name} face {index} ({face['texture']}) faces inwards")
            if horizontal < 0.9 and n[2] < 0 and mid[2] > 1:
                problems.append(f"{model.name} face {index} ({face['texture']}) faces down")
            if np.abs(np.asarray(face["texels"])).max() > 32767:
                problems.append(f"{model.name} face {index} texels out of range")
    return problems


def main():
    world = sys.argv[1]
    stand_in = "--stand-in" in sys.argv
    variant = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--variant=")), None)
    module = importlib.import_module(f"{world}_guild")
    options = {"variant": variant} if variant else {}
    models = module.build(door_event=1, sign_event=2, stand_in=stand_in, **options)
    names = sorted({f["texture"] for m in models for f in m.faces})
    sizes, files = texture_files(world, names)
    label = f"{world}_{variant}" if variant else world
    out = PROJECT / "review/models" / label
    out.mkdir(parents=True, exist_ok=True)
    kit.write_obj(models, out / f"{label}_guild.obj", sizes, files)
    for model in models:
        low, high = model.bounds()
        print(f"{model.name}: {len(model.faces)} faces, bounds {low.round()} .. {high.round()}")
    print("textures:", ", ".join(names))
    for problem in check(models):
        print("PROBLEM", problem)


if __name__ == "__main__":
    main()
