"""Installs the Arcane effect textures and regenerates the effect library.

- The Codex masks (masters/fx_*.png, white lines on black) become white sprites whose alpha is the line brightness plus
  a soft halo; the shard sprite and the comet trail texture are drawn here. They go to
  assets_dev/engine/effects/authored/textures/arcane_*_00.png with a sprite resource each (sprites/arcane_*.yml), a
  resource binding and a provenance entry.
- tools/fx/generate_projectile_effects.py then rewrites projectile_library.yml (its arcane_school_effects()).

Every file in assets_dev is written to a temporary file and renamed into place: those files are hard-linked into review
mirrors (output/...), and writing in place would change the mirrors too.

python3 -I install_fx.py [sprite ...]     (sprite names install only those; the library is always regenerated)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
AUTHORED = ROOT / "assets_dev/engine/effects/authored"
MASTERS = STUDY / "masters"

# sprite name: (master mask or None for procedural, texture size, halo radius at 1024 px, halo strength)
SPRITES = {
    "arcane_rune_circle": ("fx_rune_circle.png", 512, 7, 0.45),
    "arcane_clock_ring": ("fx_clock_ring.png", 512, 7, 0.45),
    "arcane_mark_sigil": ("fx_mark_sigil.png", 256, 10, 0.5),
    "arcane_silence_sigil": ("fx_silence_sigil.png", 256, 10, 0.5),
    "arcane_shard": (None, 128, 0, 0),
    "arcane_comet_trail": (None, (256, 64), 0, 0),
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


def shard_sprite(size):
    """An elongated faceted crystal shard lying along U (velocity-aligned sprites lay U along the flight)."""
    scale = 4
    big = size * scale
    image = Image.new("RGBA", (big, big), (255, 255, 255, 0))
    draw = ImageDraw.Draw(image)
    cy = big / 2
    tip_l, tip_r = big * 0.06, big * 0.94
    shoulder_l, shoulder_r = big * 0.3, big * 0.62
    half = big * 0.17
    outline = [(tip_l, cy), (shoulder_l, cy - half), (shoulder_r, cy - half * 0.8), (tip_r, cy),
               (shoulder_r, cy + half * 0.8), (shoulder_l, cy + half)]
    draw.polygon(outline, fill=(255, 255, 255, 150))
    # Facets: an upper and a lower face of different brightness and a bright ridge along the middle.
    draw.polygon([(tip_l, cy), (shoulder_l, cy - half), (shoulder_r, cy - half * 0.8), (tip_r, cy)],
                 fill=(255, 255, 255, 215))
    draw.line([(tip_l, cy), (tip_r, cy)], fill=(255, 255, 255, 255), width=scale * 2)
    draw.line(outline + [outline[0]], fill=(255, 255, 255, 255), width=scale * 2)
    soft = image.filter(ImageFilter.GaussianBlur(scale * 2.5))
    halo = Image.new("RGBA", image.size, (255, 255, 255, 0))
    halo.putalpha(soft.getchannel("A").point(lambda value: int(value * 0.5)))
    halo.alpha_composite(image)
    return halo.resize((size, size), Image.LANCZOS)


def comet_trail_sprite(size):
    """A ribbon texture for a smooth comet tail (Arcane Missiles): the ribbon shader reads its red channel as noise, U
    along the trail (tiled, so the pattern repeats seamlessly) and V across it. Mostly bright, so the trail stays one
    continuous silky body, with a few soft strands that wave gently along U and a slow brightness swell; scrolled, they
    flow down the tail without breaking it up."""
    width, height = size
    u = np.arange(width)[None, :] / width
    v = (np.arange(height)[:, None] + 0.5) / height
    rng = np.random.default_rng(138)
    strands = np.zeros((height, width))
    for _ in range(7):
        centre = 0.5 + rng.uniform(-0.28, 0.28)
        wave = rng.uniform(0.03, 0.09)
        cycles = int(rng.integers(1, 4))
        phase = rng.uniform(0, 1)
        thickness = rng.uniform(0.05, 0.11)
        path = centre + wave * np.sin(2 * np.pi * (cycles * u + phase))
        strands += rng.uniform(0.5, 1.0) * np.exp(-((v - path) / thickness) ** 2)
    strands /= strands.max()
    swell = 0.88 + 0.12 * np.sin(2 * np.pi * (2 * u + 0.15))
    value = np.clip((0.55 + 0.45 * strands) * swell, 0, 1)
    grey = (value * 255).round().astype(np.uint8)
    rgba = np.dstack([grey, grey, grey, grey])
    return Image.fromarray(rgba, "RGBA")


PROCEDURAL = {
    "arcane_shard": (shard_sprite, "procedural faceted shard"),
    "arcane_comet_trail": (comet_trail_sprite, "procedural silky comet-tail strands, tileable along U"),
}


def sprite_yaml(name, size):
    width, height = (size, size) if isinstance(size, int) else size
    logical = (128, 128) if width == height else (width, height)
    return (f"schema: openyamm.effectSprite.v2\nid: openyamm:effect-sprite/{name}\nframesPerSecond: 1\n"
            f"logicalWidth: {logical[0]}\nlogicalHeight: {logical[1]}\nframes:\n- openyamm:texture/fx/{name}_00\n")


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
        if master is None:
            draw, what = PROCEDURAL[name]
            image = draw(size)
            conversion = f"level_generation/ui/arcane_school_20261207/scripts/install_fx.py; {what}"
        else:
            if not (MASTERS / master).exists():
                sys.exit(f"missing master {master}")
            image = mask_sprite(master, size, halo_radius, halo)
            conversion = (f"Codex image generation (level_generation/ui/arcane_school_20261207/masters/{master}), "
                          f"white lines on black; alpha = line brightness plus a soft halo, {size} px")
        save_png(image, AUTHORED / "textures" / f"{name}_00.png")
        sprite_path = AUTHORED / "sprites" / f"{name}.yml"
        replace_file(sprite_path, sprite_yaml(name, size))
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
    temporary.replace(library)
    print(f"library: {library.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
