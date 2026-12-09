#!/usr/bin/env python3
"""Lane L: after a run, correct the delivery's bookings in SPENDING.md to what the API charged, and write the
delivery's install manifest.

    python3 lanes/L/tools/publish.py vo                 # corrections, then vo/install.yml and script.yml statuses
    python3 lanes/L/tools/publish.py vo_test --no-install
    python3 lanes/L/tools/publish.py --jobs level_generation/sounds/hh_vo/jobs.yml --split voice --tag hh_vo

Corrections are appended, never rewritten: one row a publish, "charged C against B booked", with credits C - B,
so the running totals of every lane's later rows stay true. A call the ledger has and nobody booked gets its own row
at the charged amount (and a warning: it should have been booked). `install.yml` lists each derived job's picked
take (`out/<id>/<id>.wav`) with its sound id from script.yml; a clip without an id is listed with `id: null` and lane
W's build refuses it until the id block is agreed. Clips with a pick are marked `recorded` in script.yml when their
words are still the script's.
"""
import argparse
import json
from pathlib import Path

from common import (DELIVERY_SPLIT, LANE_DIR, SPLITS, append_rows, dump_yaml, load_script, load_yaml, read_ledger,
                    request_tag, same_words, save_script)


def correct(jobs_path, split, tag, record_path):
    folder = Path(jobs_path).parent
    record = json.loads(record_path.read_text()) if record_path.exists() else {}
    unbooked, booked, charged, count = [], 0, 0, 0
    for request in read_ledger(folder):
        name = request_tag(tag, request['job'], request['variant'], request['hash'])
        entry = record.get(name)
        if entry is None:
            unbooked.append((f"{split}: {name}, not booked before the run ({request['credits_source']})",
                             request['credits']))
            record[name] = {'booked': request['credits'], 'charged': request['credits']}
            continue
        if entry.get('charged') is not None:
            continue
        entry['charged'] = request['credits']
        booked += entry['booked']
        charged += request['credits']
        count += 1
    rows = list(unbooked)
    if count:
        rows.append((f'{split}: {tag} correction for {count} booked calls: charged {charged} '
                     f'against {booked} booked', charged - booked))
    if rows:
        after = append_rows(rows)
        print(f'{len(rows)} rows appended; lane L {after[0]}, {split} {after[2][split]} of {SPLITS[split]}, '
              f'ElevenLabs grand total {after[1]}')
    else:
        print('no corrections: every call is already corrected')
    if unbooked:
        print(f'WARNING: {len(unbooked)} calls had no booking; they are now in the ledger at what was charged')
    temporary = record_path.with_name(record_path.name + '.tmp')
    temporary.write_text(json.dumps(record, indent=1) + '\n')
    temporary.replace(record_path)


def install(delivery):
    folder = LANE_DIR / delivery
    jobs = load_yaml(folder / 'jobs.yml')['jobs']
    picks = load_yaml(folder / 'picks.yml') if (folder / 'picks.yml').exists() else {}
    document = load_script()
    rows = {row['sound']: row for row in document['lines']}
    manifest = {'sounds': [], 'music': []}
    recorded = 0
    for job in jobs:
        if job['kind'] != 'derived' or not (picks.get(job['id']) or {}).get('choice'):
            continue
        path = Path('out') / job['id'] / (job['id'] + '.wav')
        if not (folder / path).is_file():
            raise SystemExit(f'missing processed file {folder / path}')
        row = rows.get(job['id'])
        manifest['sounds'].append({'name': job['id'], 'id': row.get('id') if row else job.get('sound_id'),
                                   'file': str(path), 'comment': f"{job.get('speaker', 'lantern')}: {job.get('title', '')}"})
        if row and same_words(row['text'], job['line']) and row['status'] == 'agreed':
            row['status'] = 'recorded'
            recorded += 1
    dump_yaml(folder / 'install.yml', manifest,
              f'# Written by lanes/L/tools/publish.py ({delivery}); the picks are in picks.yml (tools/pick.py).\n')
    if recorded:
        save_script(document)
    print(f"{folder / 'install.yml'}: {len(manifest['sounds'])} sounds; {recorded} rows marked recorded")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('delivery', nargs='?')
    parser.add_argument('--jobs')
    parser.add_argument('--split')
    parser.add_argument('--tag')
    parser.add_argument('--no-install', action='store_true')
    args = parser.parse_args()
    if args.jobs:
        if not (args.split and args.tag):
            raise SystemExit('--jobs needs --split and --tag')
        correct(args.jobs, args.split, args.tag, LANE_DIR / f'spending_{args.tag}.json')
        return
    if not args.delivery:
        raise SystemExit('name a delivery or give --jobs')
    folder = LANE_DIR / args.delivery
    correct(folder / 'jobs.yml', DELIVERY_SPLIT[args.delivery], args.delivery, folder / 'spending.json')
    if not args.no_install:
        install(args.delivery)


if __name__ == '__main__':
    main()
