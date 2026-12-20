"""Package the sky, hull lights and terrain of Starport Reach in the expedition asset root."""

import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import yaml


def read(path):
    return yaml.safe_load(path.read_text())


def private_folder(source, dest, owned):
    # Only detach links to this build's stock directory. Its contents belong to the shared game.
    if dest.is_symlink():
        if dest.resolve() != source.resolve():
            raise ValueError(f"Unexpected package link at {dest}")
        dest.unlink()
    dest.mkdir(exist_ok=True)
    for entry in source.iterdir():
        link = dest / entry.name
        if entry.name in owned:
            continue
        if link.is_symlink() and link.resolve() == entry.resolve():
            link.unlink()
        # PhysFS rejects links inside a mounted directory. Mirror stock files as hard links.
        if entry.is_dir():
            private_folder(entry, link, ())
        elif not link.exists() or not entry.samefile(link):
            link.unlink(missing_ok=True)
            os.link(entry, link)


def prepare_environment(repo, root, archive):
    stock = repo / "assets_dev/engine"
    engine = root / "engine"
    private_folder(stock, engine, {"rendering", "terrain_materials"})
    private_folder(stock / "rendering", engine / "rendering", {"sky"})
    sky = engine / "rendering/sky"
    textures = [f"hesper_{name}.oytex" for name in ["moon", "ashveil", "night", "horizon"]]
    private_folder(stock / "rendering/sky", sky, {"sky.yml", *textures})
    base = read(stock / "rendering/sky/sky.yml")
    extra = read(repo / "design/kreegan_world/zone1/sky_preset.yml")
    for section in ["themes", "presets"]:
        base[section].update(extra[section])
    # Studio leaves registry rows to worlds which own their map IDs.
    project = repo / "level_generation/projects/hesper/starport_reach"
    base["maps"][read(project / "project.yml")["id"] + ".odm"] = read(project / "atmosphere.yml")[
        "sky_theme"
    ]
    (sky / "sky.yml").write_text(yaml.safe_dump(base, sort_keys=False))
    old_engine = archive.parents[1] / "engine"
    for name in textures:
        shutil.copy2(old_engine / "rendering/sky" / name, sky)

    materials = engine / "terrain_materials"
    custom_materials = ["glass_obsidian", "ceramic_plating", "creep_resin"]
    private_folder(stock / "terrain_materials", materials, {"library.yml", *custom_materials})
    library = read(stock / "terrain_materials/library.yml")
    extra = read(repo / "level_generation/projects/hesper_stage/terrain_library.yml")
    for name in custom_materials:
        library["materials"][name] = extra["materials"][name]
        shutil.copytree(old_engine / "terrain_materials" / name, materials / name, dirs_exist_ok=True)
    (materials / "library.yml").write_text(yaml.safe_dump(library, sort_keys=False))
    plants = root / "worlds/hesper/terrain_decorations"
    plants.mkdir(exist_ok=True)
    for name in ["families.yml", "hesper_plants_v1.png"]:
        shutil.copy2(archive / "terrain_decorations" / name, plants)
    plant_rules = read(archive / "terrain_decorations/hes_out1.yml")
    plant_rules["density_mask"] = "hex_reach_cover.png"
    (plants / "hex_reach.yml").write_text(yaml.safe_dump(plant_rules, sort_keys=False))


def cook_hull_lights(repo, root):
    world = root / "worlds/hesper"
    sources = root.parent / "hull_surfaces"
    folder = sources / "worlds/hesper/surface_materials"
    colors = folder.parent / "textures_x4"
    folder.mkdir(parents=True, exist_ok=True)
    colors.mkdir(exist_ok=True)
    # Work from the green glass and strips in the Lincoln's own MM7 paint.
    for stem in ["sfw2", "sfw6b", "sfw7b"]:
        original = repo / f"assets_source/worlds/mm7/textures_x4/{stem}.png"
        color = colors / original.name
        if not color.exists():
            color.symlink_to(original)
        shutil.copy2(repo / f"assets_dev/worlds/mm7/textures_x4/{stem}.oytex", world / "textures_x4")
        image = Image.open(color).convert("RGB")
        red, green, blue = np.asarray(image, dtype=np.int16).transpose(2, 0, 1)
        lit = (green > red * 1.3 + 3) & (green > blue * 1.12 + 2) & (green > 20)
        assert lit.any(), f"No luminous panels in {stem}"
        classes = np.full((*lit.shape, 3), [0, 60, 255], dtype=np.uint8)
        classes[lit] = [255, 255, 0]
        Image.fromarray(classes).save(folder / f"{stem}_m.png")
        Image.fromarray(np.asarray(image.convert("L"), dtype=np.uint16) * 128 + 20000).save(
            folder / f"{stem}_h.png"
        )
    subprocess.run(
        [
            sys.executable,
            repo / "tools/surface_materials.py",
            "cook",
            "--world",
            "hesper",
            "--sources",
            sources,
            "--output",
            root,
        ],
        check=True,
    )


def reach_ground(repo, archive, world, sketch):
    # Keep the source region's glass, scree and dune boundaries. Replace the former settlement paving
    # with ash, then stamp the expedition's actual runway, landing pad and nests into both weight images.
    config = read(archive / "terrain_materials/hes_out1.yml")
    layers = [
        Image.open(archive / "terrain_materials" / name).convert("RGBA") for name in config["weights"]
    ]
    size = layers[0].width
    px = size / 128
    a = np.array(layers[0])
    a[:, :, 0] = np.minimum(255, a[:, :, 0].astype(np.uint16) + a[:, :, 3])
    a[:, :, 3] = 0
    layers[0] = Image.fromarray(a)

    def paint(mask, channel, blur):
        mask = mask.filter(ImageFilter.GaussianBlur(blur * px))
        for i, layer in enumerate(layers):
            color = tuple(255 if i * 4 + j == channel else 0 for j in range(4))
            layer.paste(color, (0, 0, size, size), mask)

    pad = Image.new("L", (size, size))
    draw = ImageDraw.Draw(pad)
    ship = next(s for s in sketch["structures"] if s["id"] == "thing:landed_ship")
    x, y = ship["at"]
    draw.rounded_rectangle(
        ((x - 7.6) * px, (y - 4.1) * px, (x + 7.6) * px, (y + 4.1) * px), radius=px, fill=255
    )
    draw.line([(54 * px, 76 * px), (54 * px, 72 * px)], fill=245, width=int(1.2 * px))
    for road in sketch["roads"]:
        draw.line([(x * px, y * px) for x, y in road["line"]], fill=240, width=int(1.2 * px), joint="curve")
    # The cover renderer uses the native 128-cell grid. Give the paved lanes a clear shoulder.
    clearance = pad.filter(ImageFilter.MaxFilter(int(px) * 2 + 1))
    ImageOps.invert(clearance).resize((128, 128), Image.Resampling.BOX).save(
        world / "terrain_decorations/hex_reach_cover.png"
    )
    paint(pad, 3, 0.12)
    for deco, channel, radius in [
        ("hes_hatchery_tower", 6, 5),
        ("hes_kreegan_outpost", 6, 3),
        ("hes_salvage_crane", 2, 2),
    ]:
        mask = Image.new("L", (size, size))
        draw = ImageDraw.Draw(mask)
        for obj in sketch["structures"]:
            if obj.get("decoration") == deco:
                x, y = obj["at"]
                draw.ellipse(
                    ((x - radius) * px, (y - radius) * px, (x + radius) * px, (y + radius) * px), fill=230
                )
        paint(mask, channel, 0.85)
    dest = world / "terrain_materials"
    dest.mkdir(exist_ok=True)
    config["weights"] = [f"hex_reach_weights{i}.png" for i in range(2)]
    for layer, name in zip(layers, config["weights"]):
        layer.save(dest / name)
    (dest / "hex_reach.yml").write_text(yaml.safe_dump(config, sort_keys=False))

    palette = np.array(
        [
            [139, 121, 154],
            [158, 135, 170],
            [78, 67, 99],
            [156, 154, 157],
            [138, 92, 80],
            [99, 90, 102],
            [88, 54, 94],
            [0, 0, 0],
        ]
    )
    # Alpha is a fourth material weight. RGBA resizing would discard ash wherever plating is zero.
    weights = np.stack(
        [np.asarray(band.resize((1024, 1024), Image.Resampling.BILINEAR))
         for layer in layers for band in layer.split()],
        axis=2,
    )
    assert np.median(weights.sum(axis=2)) >= 250, "The relief map lost its ground material weights"
    sys.path.insert(0, str(repo / "tools/mm_export"))
    from map_export import parse_odm_file

    heights = parse_odm_file(world / "maps/hex_reach.odm")["payload"]["height_map"]
    relief = Image.fromarray(np.asarray(heights, dtype=np.float32).reshape(128, 128)).resize(
        (1024, 1024), Image.Resampling.BILINEAR
    )
    dy, dx = np.gradient(np.asarray(relief))
    shade = np.clip(1 + 0.13 * (dx + dy), 0.6, 1.32)
    return Image.fromarray(np.clip((weights @ palette) / 255 * shade[:, :, None], 0, 255).astype(np.uint8))
