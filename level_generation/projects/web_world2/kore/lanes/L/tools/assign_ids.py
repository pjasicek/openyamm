#!/usr/bin/env python3
"""Lane L: give every clip of script.yml without a sound id the next free id of the voice block.

    python3 lanes/L/tools/assign_ids.py [--dry-run]

The block is lane W's and lane L's (`world/source/sound_ids.yml`, `voice`, PLAN.md 10.19) and is written into
script.yml as `id_block`. Ids are never renumbered: a clip keeps its id through retakes and rewordings; a cut clip
keeps its id unused. New clips (a pool variant the writers added) take the lowest free id. Hesper's rows (`world:
hesper`) keep Hesper's ids and are skipped. Then rerun `make_sound_names.py`.
"""
import argparse

from common import KORE, load_script, load_yaml, save_script


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    block = load_yaml(KORE / 'world/source/sound_ids.yml')['blocks']['voice']
    begin, end = int(block['begin']), int(block['end'])
    document = load_script()
    used = {r['id'] for r in document['lines'] if r.get('id') is not None and r.get('world') != 'hesper'}
    free = (i for i in range(begin, end + 1) if i not in used)
    given = 0
    for row in document['lines']:
        if row.get('world') == 'hesper' or row.get('id') is not None:
            continue
        try:
            row['id'] = next(free)
        except StopIteration:
            raise SystemExit(f'the voice block {begin}-{end} is full: ask lane W for reserve')
        given += 1
    document['id_block'] = [begin, end]
    print(f'{given} ids given; {len(used) + given} of {end - begin + 1} in {begin}-{end} used')
    if not args.dry_run:
        save_script(document)


if __name__ == '__main__':
    main()
