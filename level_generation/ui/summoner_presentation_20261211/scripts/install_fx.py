"""Installs the Summoner effect textures and regenerates the effect library.

- The Codex masks (fx/masters/fx_*.png, white lines on black) become white sprites whose alpha is the line brightness
  plus a soft halo: assets_dev/engine/effects/authored/textures/summoning_*_00.png with a sprite resource each
  (sprites/summoning_*.yml), a resource binding and a provenance entry.
- tools/fx/generate_projectile_effects.py then rewrites projectile_library.yml (its summoner_effects()).

Every file in assets_dev is written to a temporary file and renamed into place: those files are hard-linked into review
mirrors (output/...), and writing in place would change the mirrors too. The mask conversion is the Arcane study's
(level_generation/ui/arcane_school_20261207/scripts/install_fx.py).

python3 -I install_fx.py [sprite ...]     (sprite names install only those; the library is always regenerated)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
AUTHORED = ROOT / "assets_dev/engine/effects/authored"
MASTERS = STUDY / "fx/masters"

# sprite name: (master mask, texture size, halo radius at 1024 px, halo strength)
SPRITES = {
    "summoning_circle": ("fx_summoning_circle.png", 512, 7, 0.45),
    "summoning_bond_sigil": ("fx_bond_sigil.png", 256, 10, 0.5),
}


def replace_file(path, data):
    temporary = path.with_name(path.name + ".tmp")
    if isinstance(data, bytes):
        temporary.write_bytes(data)
    else:
        temporary.write_text(data)
    temporary.chmod(0o644)
    temporary.replace(path)


def save_png(image, path):
    temporary = path.with_name(path.name + ".tmp.png")
    image.save(temporary)
    temporary.chmod(0o644)
    temporary.replace(path)


def mask_sprite(master, size, halo_radius, halo):
    lines = Image.open(MASTERS / master).convert("L")
    if lines.size != (1024, 1024):
        lines = lines.resize((1024, 1024), Image.LANCZOS)
    line = np.asarray(lines).astype(np.float64) / 255.0
    line = np.clip((line - 0.08) / 0.84, 0, 1)  # pure black and pure white, whatever the generator's levels
    glow = np.asarray(Image.fromarray((line * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(halo_radius))).astype(np.float64) / 255.0
    alpha = np.clip(line + glow * halo, 0, 1)
    rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = (alpha * 255).astype(np.uint8)
    return Image.fromarray(rgba).resize((size, size), Image.LANCZOS)


def sprite_yaml(name):
    return (f"schema: openyamm.effectSprite.v2\nid: openyamm:effect-sprite/{name}\nframesPerSecond: 1\n"
            f"logicalWidth: 128\nlogicalHeight: 128\nframes:\n- openyamm:texture/fx/{name}_00\n")


def append_entries(path, marker, block):
    text = path.read_text()
    if marker in text:
        return False
    replace_file(path, text.rstrip("\n") + "\n" + block)
    return True


def main():
    only = set(sys.argv[1:])
    unknown = only - set(SPRITES)
    if unknown:
        sys.exit(f"unknown sprites: {', '.join(sorted(unknown))}")
    for name, (master, size, halo_radius, halo) in SPRITES.items():
        if only and name not in only:
            continue
        if not (MASTERS / master).exists():
            sys.exit(f"missing master {master}")
        image = mask_sprite(master, size, halo_radius, halo)
        conversion = (f"Codex image generation (level_generation/ui/summoner_presentation_20261211/fx/masters/"
                      f"{master}), white lines on black; alpha = line brightness plus a soft halo, {size} px")
        save_png(image, AUTHORED / "textures" / f"{name}_00.png")
        replace_file(AUTHORED / "sprites" / f"{name}.yml", sprite_yaml(name))
        binding = (f"- resource: openyamm:texture/fx/{name}_00\n  asset: engine/effects/authored/textures/{name}_00.png\n"
                   f"  status: bound\n  kind: texture\n- resource: openyamm:effect-sprite/{name}\n"
                   f"  asset: engine/effects/authored/sprites/{name}.yml\n  status: bound\n  kind: sprite\n")
        append_entries(AUTHORED / "resource_bindings.yml", f"openyamm:effect-sprite/{name}\n", binding)
        provenance = f"- sprite: openyamm:effect-sprite/{name}\n  source: openyamm\n  conversion: {conversion}\n"
        append_entries(AUTHORED / "provenance.yml", f"sprite: openyamm:effect-sprite/{name}\n", provenance)
        print(f"installed {name} ({size} px)")

    library = AUTHORED / "projectile_library.yml"
    temporary = library.with_name(library.name + ".tmp")
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/fx/generate_projectile_effects.py"), "--output",
                    str(temporary)], check=True)
    temporary.chmod(0o644)
    temporary.replace(library)
    print(f"library: {library.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
