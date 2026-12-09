#!/usr/bin/env python3
"""Lane L: book a delivery's coming ElevenLabs calls in SPENDING.md before they are run (PLAN.md section 4).

    python3 lanes/L/tools/book.py vo [job ids ...]          # every request `run` would send, one row each
    python3 lanes/L/tools/book.py vo_test --cap 2000        # refuse if the delivery's bookings would pass 2,000
    python3 lanes/L/tools/book.py --jobs level_generation/sounds/hh_vo/jobs.yml --split voice --tag hh_vo ids...

One row a call, at what the API has charged with a margin (common.py `booking`: TTS 0.6 a character, sounds 14 a
second, music 900 a minute, a voice design its preview text), holding `output/kore/locks/spending.lock`. The tool's
own guard (`budget:` in the job file) still counts the docs rates, which are higher.
`publish.py` later appends one correction row with what the API charged. A call already booked is not booked
twice. The split's cap is checked, and a booking that would take lane L past four fifths of a split stops unless
`--past-four-fifths` is given (the orchestrator's word). Each booking is also kept in `<delivery>/spending.json`.
"""
import argparse
import json
import sys
from pathlib import Path

from common import (DELIVERY_SPLIT, LANE_DIR, REPO, SPLITS, append_rows, booking, ledger_rows, request_tag,
                    spending_locked, totals)

sys.path.insert(0, str(REPO / 'tools/audio'))
import elevenlabs_gen as tool  # noqa: E402


def pending_requests(jobs_path, ids):
    workspace = tool.Workspace(Path(jobs_path))
    result = []
    for job in workspace.select(ids):
        if job['kind'] == 'derived':
            continue
        for index, path in enumerate(tool.raw_paths(workspace, job), start=1):
            if path is None:
                result.append((job, index, tool.job_hash(job), booking(job)))
    return workspace, result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('delivery', nargs='?', help='a folder of lanes/L with a jobs.yml (vo, vo_test, music, ...)')
    parser.add_argument('ids', nargs='*')
    parser.add_argument('--jobs', help='another job file (Hesper\'s hh_vo for the three clips booked under lane L)')
    parser.add_argument('--split', help='the split, with --jobs')
    parser.add_argument('--tag', help='the name used in the rows, with --jobs')
    parser.add_argument('--cap', type=int, help='refuse if this delivery\'s bookings would pass this many credits')
    parser.add_argument('--past-four-fifths', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if args.jobs:
        if not (args.split and args.tag):
            raise SystemExit('--jobs needs --split and --tag')
        jobs_path, split, tag = Path(args.jobs), args.split, args.tag
        record_path = LANE_DIR / f'spending_{tag}.json'
    else:
        if not args.delivery:
            raise SystemExit('name a delivery (vo, vo_test, music, amb, sfx) or give --jobs')
        jobs_path = LANE_DIR / args.delivery / 'jobs.yml'
        split, tag = DELIVERY_SPLIT[args.delivery], args.delivery
        record_path = LANE_DIR / args.delivery / 'spending.json'
    if split not in SPLITS:
        raise SystemExit(f'unknown split {split}; one of {", ".join(SPLITS)}')
    _, pending = pending_requests(jobs_path, args.ids)
    record = json.loads(record_path.read_text()) if record_path.exists() else {}
    with spending_locked():
        booked_text = '\n'.join(row['what'] for row in ledger_rows())
    entries = []
    for job, index, job_hash, cost in pending:
        name = request_tag(tag, job['id'], index, job_hash)
        if name in record or name in booked_text:
            continue
        entries.append((f'{split}: {name}, booked', cost, name))
    if not entries:
        print('nothing to book: every request is booked or already made')
        return
    adding = sum(cost for _, cost, _ in entries)
    lane_total, grand, by_split = totals()
    delivery_booked = sum(item['booked'] for item in record.values())
    cap = SPLITS[split]
    print(f'{len(entries)} calls, {adding} credits booked; split {split}: {by_split[split]} of {cap} '
          f'booked or charged before; this delivery {delivery_booked} booked before')
    if args.cap is not None and delivery_booked + adding > args.cap:
        raise SystemExit(f'refused: {tag} would reach {delivery_booked + adding}, past the cap of {args.cap}')
    if by_split[split] + adding > cap:
        raise SystemExit(f'refused: the {split} split would reach {by_split[split] + adding}, past its {cap}')
    if by_split[split] + adding > 0.8 * cap and not args.past_four_fifths:
        raise SystemExit(f'stopped: the {split} split would pass four fifths of {cap}; tell the orchestrator '
                         '(PLAN.md section 4) and rerun with --past-four-fifths on its word')
    if args.dry_run:
        for what, cost, _ in entries:
            print(f'  would book {cost:>5}  {what}')
        return
    after = append_rows([(what, cost) for what, cost, _ in entries])
    for _, cost, name in entries:
        record[name] = {'booked': cost, 'charged': None}
    temporary = record_path.with_name(record_path.name + '.tmp')
    temporary.write_text(json.dumps(record, indent=1) + '\n')
    temporary.replace(record_path)
    print(f'booked; lane L {after[0]}, {split} {after[2][split]} of {cap}, ElevenLabs grand total {after[1]}')


if __name__ == '__main__':
    main()
