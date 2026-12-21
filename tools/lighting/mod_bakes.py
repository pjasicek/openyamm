#!/usr/bin/env python3
"""Check a content mod's lighting bakes against its packed maps and copy the fresh ones into the mod.

A mod keeps each accepted bake as a source beside its Map Studio project (`studio/<project>/bake/`: `<map>.lighting`,
its recipe `<map>.bake.json`, and for an outdoor map its `<map>.lamps` and `<map>.landshade` when the bake made them).
A bake records the content hash of every file it was baked from. This tool reads those hashes back and compares them
with the files the mod ships and the game's assets:

- `worlds/<world>/maps/<file>`: the bake folder's own file (the recipe, the lighting under the lamps), else the mod's
  `maps/<file>` (the map and its scene as `oymap mod pack` wrote them);
- `engine/textures_x4/<name>.png`: the mod’s PNG master staged by bake.sh when present;
- anything else (textures, sprite tables, decoration models): the asset root, with source art in the `assets_source`
  beside it, as `stale_bakes.py` resolves a shipped map's bake.

A fresh bake is copied into the mod's `maps/` (each file only when its bytes differ, as a new file and a rename). A
stale or missing one is taken out of `maps/`, so the map plays unbaked rather than with lighting of other geometry (an
outdoor `.lighting` of other geometry fails the map's load), and every changed source is printed. Exit status 1 while
any bake given is stale or missing, as `stale_bakes.py` does for the shipped maps; 2 on an unreadable bake.

    tools/lighting/mod_bakes.py --mod <mod folder> [--assets assets_dev] <studio/<project>/bake/<map>.lighting>...
"""
import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from package_runtime_assets import lighting_dependencies  # noqa: E402
sys.path.insert(0, str(ROOT / 'tools' / 'lighting'))
from bake_assets import dependency_file  # noqa: E402
from bake_lamps import lamp_dependencies  # noqa: E402
from land_shade import read_land_shade  # noqa: E402
from stale_bakes import CACHE, source_hash  # noqa: E402


def resolve(name, bake_folder, mod_maps, assets):
    """The file a recorded dependency name stands for in a mod (see the module's description)."""
    parts = Path(name).parts
    if len(parts) == 4 and parts[0] == 'worlds' and parts[2] == 'maps':
        for folder in (bake_folder, mod_maps):
            if (folder / parts[3]).is_file():
                return folder / parts[3]
    if len(parts) == 3 and parts[:2] == ('engine', 'textures_x4') and name.endswith('.png'):
        master = mod_maps.parent / 'assets' / 'textures_x4' / parts[2]
        if master.is_file():
            return master
    return dependency_file(assets, name)


def changed_sources(dependencies, bake_folder, mod_maps, assets, cache):
    return [name for name, expected in dependencies
            if source_hash(resolve(name, bake_folder, mod_maps, assets), cache) != expected]


def install(source, target):
    """Copy source to target unless the bytes are already there: a new file, then a rename."""
    data = source.read_bytes()
    if target.is_file() and target.read_bytes() == data:
        return False
    temporary = target.with_name('.' + target.name + '.new')
    temporary.write_bytes(data)
    os.replace(temporary, target)
    return True


def check_bake(lighting, mod_maps, assets, cache):
    """Checks one bake and its companions; returns whether all of it is fresh and in the mod."""
    folder = lighting.parent
    stem = lighting.name[:-len('.lighting')]
    companions = [folder / (stem + suffix) for suffix in ('.lamps', '.landshade')]
    if not lighting.is_file():
        stale = {lighting.name: ['the bake is missing']}
    else:
        stale = {}
        changed = changed_sources(lighting_dependencies(lighting), folder, mod_maps, assets, cache)
        if changed:
            stale[lighting.name] = changed
        lamps, shade = companions
        if lamps.is_file():
            changed = changed_sources(lamp_dependencies(lamps), folder, mod_maps, assets, cache)
            if changed:
                stale[lamps.name] = changed
        if shade.is_file() and read_land_shade(shade.read_bytes())['lighting_hash'] != source_hash(lighting, cache):
            stale[shade.name] = [lighting.name]
    files = [lighting] + [path for path in companions if path.is_file()]
    if stale:
        # Lamps and land shade lie over their bake's exact pages: none of the set ships without the rest.
        for name in [lighting.name] + [path.name for path in companions]:
            if (mod_maps / name).is_file():
                (mod_maps / name).unlink()
                print(f'removed maps/{name}')
        for name, changed in stale.items():
            print(f'STALE {folder / name}: {", ".join(changed)}')
        return False
    for path in files:
        print(f'{path.name}: fresh, ' + ('copied into maps/' if install(path, mod_maps / path.name) else 'in maps/'))
    # A companion the bake no longer has goes from the mod too.
    for path in companions:
        if not path.is_file() and (mod_maps / path.name).is_file():
            (mod_maps / path.name).unlink()
            print(f'removed maps/{path.name} (not part of the bake)')
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--mod', required=True, type=Path, help='the mod folder (the one holding mod.yml)')
    parser.add_argument('--assets', type=Path, default=ROOT / 'assets_dev')
    parser.add_argument('bakes', nargs='+', type=Path, help='each bake: studio/<project>/bake/<map>.lighting')
    args = parser.parse_args()
    mod_maps = args.mod / 'maps'
    if not (args.mod / 'mod.yml').is_file() or not mod_maps.is_dir():
        parser.error(f'{args.mod} is not a mod folder with a maps/ folder')
    try:
        cache = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        cache = {}
    fresh = True
    try:
        for lighting in args.bakes:
            fresh = check_bake(lighting.resolve(), mod_maps, args.assets.resolve(), cache) and fresh
    except ValueError as error:
        print(f'mod_bakes.py: {error}', file=sys.stderr)
        return 2
    finally:
        CACHE.parent.mkdir(exist_ok=True)
        CACHE.write_text(json.dumps(cache))
    return 0 if fresh else 1


if __name__ == '__main__':
    sys.exit(main())
