#!/usr/bin/env python3
"""A dungeon's landing on an outdoor map, read from that map's named arrival (D-239, 2026-12-01).

A dungeon's way out (`evt.MoveToMap` onto an outdoor map, its `exit:` door's `arrival`) is one point that both maps
know. Spelled twice, one copy is left behind when the other map moves it (D1 p8, F90: D1's jail moved half a cell and
DD-02's numbers stayed). So the dungeon's generator reads it by name from the installed outdoor map's studio file
(`assets_dev/worlds/xeen/maps/<stem>.studio.yml`, `arrivals: [{name, at, facing}]`), plus the offset that
tools/xeen/check_arrivals_outdoor.yml records for its return when it lands off the name on purpose.

    import sys, os; sys.path.insert(0, os.path.join(<projects/xeen>, 'common'))
    from outdoor_arrival import named_arrival
    AT, FACING = named_arrival('xeen_d1', 'entrance:dd02_tower')                 # on the name
    AT, FACING = named_arrival('xeen_x3', 'entrance:xd24_crypt', (-256, -1280, -16))   # the recorded offset

The facing returned is the named arrival's; a return that faces another way (XD-24's, south) keeps its own.
A dungeon rebuilt for any reason switches to this helper and its line in check_arrivals_outdoor.yml goes (a landing
within 64 of its name needs no line); new dungeon exits use it from the start. The generator refuses when the name
is gone (rebuild the outdoor map first).
"""
import os

import yaml

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.realpath(os.path.join(HERE, '..', '..', '..', '..'))
MAPS = os.path.join(REPO, 'assets_dev', 'worlds', 'xeen', 'maps')


def named_arrival(stem, name, offset=(0, 0, 0)):
    """([x, y, z], facing in degrees) of `name` in the installed `<stem>.studio.yml`, moved by `offset`."""
    path = os.path.join(MAPS, stem + '.studio.yml')
    with open(path) as f:
        arrivals = (yaml.safe_load(f) or {}).get('arrivals') or []
    for a in arrivals:
        if a.get('name') == name:
            return [int(v) + int(d) for v, d in zip(a['at'], offset)], int(a.get('facing') or 0) * 360 // 2048
    raise SystemExit('the installed %s (%s) names no arrival %s: rebuild %s first' % (stem, path, name, stem))
