"""The liquids tables the game composes (game/tables/LiquidTable.cpp loadMountedLiquidTable): engine/liquids/
liquids.yml and each world's own worlds/<id>/liquids/liquids.yml, whose entries apply to that world alone and are
matched before the engine's. Standard library only for liquid_files (the lighting bakes run it in Blender's Python)."""
from pathlib import Path


def liquid_files(assets_root):
    """[(path, world id or None)] of the liquids files under an asset root: the worlds' own first, then the engine's."""
    assets_root = Path(assets_root)
    worlds = assets_root / "worlds"
    found = [(path, path.parents[1].name) for path in sorted(worlds.glob("*/liquids/liquids.yml"))] \
        if worlds.is_dir() else []
    return found + [(assets_root / "engine/liquids/liquids.yml", None)]


def load_liquids(assets_root, only_world=None):
    """Every liquid entry in match order, a world file's entries scoped to its world (`worlds: [<id>]`); with
    only_world, of the world files only that world's (the engine file's entries all, as before)."""
    import yaml
    entries = []
    for path, world in liquid_files(assets_root):
        if not path.is_file() or (only_world is not None and world not in (None, only_world)):
            continue
        for entry in yaml.safe_load(path.read_text())["liquids"]:
            if world is not None:
                if entry.get("worlds", [world]) != [world]:
                    raise ValueError(f"{path}: liquid {entry.get('id')} may apply only to world {world}")
                entry = dict(entry, worlds=[world])
            entries.append(entry)
    return entries
