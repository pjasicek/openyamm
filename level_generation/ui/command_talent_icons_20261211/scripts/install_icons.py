#!/usr/bin/env python3
"""Installs runtime_x2/talent_<id>.png for every icon in icons.json into assets_dev/engine/icons_x2/ (what the
item-icon loader reads) and, as the source copy, assets_source/engine/icons_x2/. assets_dev files share inodes with
output/ mirrors, so each file is written to a temp file beside its target and renamed over it, never edited in place."""
import json
import os
import shutil

STUDY = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
REPO = os.path.normpath(os.path.join(STUDY, '../../..'))
TARGETS = [os.path.join(REPO, 'assets_dev/engine/icons_x2'), os.path.join(REPO, 'assets_source/engine/icons_x2')]


def main():
    with open(os.path.join(STUDY, 'icons.json')) as f:
        icons = json.load(f)
    for entry in icons:
        name = 'talent_' + entry['id'] + '.png'
        source = os.path.join(STUDY, 'runtime_x2', name)
        for folder in TARGETS:
            target = os.path.join(folder, name)
            temp = target + '.tmp_install'
            shutil.copyfile(source, temp)
            os.chmod(temp, 0o644)
            os.replace(temp, target)
            print('installed', target)


if __name__ == '__main__':
    main()
