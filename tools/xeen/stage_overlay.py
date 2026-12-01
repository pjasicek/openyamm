#!/usr/bin/env python3
"""A root that shows a staged Xeen map in place of the installed one, for tools that read a map by its asset root.

    python3 tools/xeen/stage_overlay.py <stage> [--assets assets_dev] [--out DIR]      prints the root's path

`oymap export <file.blv> --assets <root>` takes the geometry from the file, but the map's doors (and whatever else
the map's scene holds) from the root's own copy of that map. A staged BLV (`oymap install --mount <stage>`) exported
against assets_dev therefore comes with the **installed** map's doors: other vertex and face numbers as soon as the
geometry changed, so a check that leaves door faces out of the floors (check_drops.py), measures door leaves
(check_monster_fit.py, check_door_leaves.py) or moves decks (check_slots.py) reads the wrong faces (found 2026-11-30
on FD-03's rebuilt slabs: door faces 1654-1722 in an export of 1,606 faces).

The root is `assets` as symbolic links (engine, the other worlds, Xeen's folders) with a real `worlds/xeen/maps`
folder: links to the installed maps' files, and copies of the stage's map files in place of theirs (oymap does not
list a linked map file). Nothing is written into `assets` or the stage. Export a staged map as
`oymap export <root>/worlds/xeen/maps/<stem>.blv --world xeen --assets <root>`.
"""
import argparse
import hashlib
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def overlay_root(assets, mount, out=None):
    assets, mount = os.path.realpath(assets), os.path.realpath(mount)
    staged = os.path.join(mount, 'worlds', 'xeen', 'maps')
    if not os.path.isdir(staged):
        raise SystemExit(f'{mount}: no worlds/xeen/maps (not a staged Xeen root)')
    root = out or os.path.join(ROOT, 'output', 'xeen_fb', 'stage_overlays',
                               hashlib.md5((assets + '|' + mount).encode()).hexdigest()[:12])
    marker = os.path.join(root, '.stage_overlay')
    if os.path.lexists(root):
        # only a root this tool made is replaced (its links are removed as links: nothing they point to is touched)
        if os.path.islink(root) or not os.path.isfile(marker):
            raise SystemExit(f'{root} exists and is not a stage overlay: give another --out')
        shutil.rmtree(root)
    os.makedirs(root)
    with open(marker, 'w') as handle:
        handle.write(f'tools/xeen/stage_overlay.py: {assets} with the map files of {mount}\n')

    def link_all(source, target, skip=(), copy_files=False):
        os.makedirs(target, exist_ok=True)
        for name in os.listdir(source):
            if name in skip:
                continue
            if copy_files and os.path.isfile(os.path.join(source, name)):
                shutil.copyfile(os.path.join(source, name), os.path.join(target, name))   # the game reads no linked file
            else:
                os.symlink(os.path.join(source, name), os.path.join(target, name))

    link_all(assets, root, {'worlds'})
    link_all(os.path.join(assets, 'worlds'), os.path.join(root, 'worlds'), {'xeen'})
    link_all(os.path.join(assets, 'worlds', 'xeen'), os.path.join(root, 'worlds', 'xeen'), {'maps'}, copy_files=True)
    maps = os.path.join(root, 'worlds', 'xeen', 'maps')
    names = set(os.listdir(staged))
    # a staged map without a bake: the installed map's lighting is of other geometry and stays out
    stems = {name.split('.')[0] for name in names}
    link_all(os.path.join(assets, 'worlds', 'xeen', 'maps'), maps,
             {name for name in os.listdir(os.path.join(assets, 'worlds', 'xeen', 'maps'))
              if name in names or name.split('.')[0] in stems})
    for name in names:
        shutil.copyfile(os.path.join(staged, name), os.path.join(maps, name))
    return root


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('stage')
    parser.add_argument('--assets', default=os.path.join(ROOT, 'assets_dev'))
    parser.add_argument('--out')
    args = parser.parse_args()
    print(overlay_root(args.assets, args.stage, args.out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
