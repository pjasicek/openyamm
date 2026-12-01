#!/usr/bin/env python3
"""Print the resolved actors.yml bindings (model, skin, scale, scale_reference, clips, attachments) of descriptors.

python3 show_bindings.py "Xeen Coven A" "Xeen Witch A" ... [--full]
"""
import sys
import yaml

ACTORS = 'assets_dev/worlds/xeen/models/actors.yml'


def main():
    full = '--full' in sys.argv
    names = [a for a in sys.argv[1:] if a != '--full']
    data = yaml.safe_load(open(ACTORS))
    by = {a['descriptor']: a for a in data['actors']}
    for n in names:
        a = by.get(n)
        if not a:
            print(f'{n}: NOT BOUND')
            continue
        if full:
            print(yaml.safe_dump({n: a}, sort_keys=False, width=200))
            continue
        att = [(x.get('model'), x.get('skin'), x.get('node') or x.get('socket')) for x in a.get('attachments') or []]
        print(f"{n}: model={a.get('model')} skin={a.get('skin')} scale={a.get('scale')} "
              f"ref={a.get('scale_reference')} yaw={a.get('yaw_offset')}")
        print(f"    clips={a.get('clips')}")
        if att:
            print(f'    attachments={att}')


if __name__ == '__main__':
    main()
