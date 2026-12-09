#!/usr/bin/env python3
"""Lane L: count the writers' votes on the text-only lines (the second table of vote_<id>.md, round 2).

    python3 lanes/L/tools/tally_text.py            # writes script.yml `text_changes` and `text_only` texts
    python3 lanes/L/tools/tally_text.py --dry-run

Each vote file's table whose first header cell is `Where` (`| Where | Pick | Final text | Why |`). A text is
changed when two votes carry the same new words; two `keep` votes keep it, and so does a split (a text-only line is
not recorded, so no third round is needed: the old words stand). The texts kept in script.yml's `text_only`
(`voice.ripe_one`, `ripe_many`, `leak_plugged`, `sun_rail_shut`) take the new words there; every agreed change is
listed in `text_changes` (where, now, new) for lane W, whose files hold the greeting, the topics and the hints.
"""
import argparse
from collections import Counter

from common import LANE_DIR, load_script, normal, save_script
from tally import VOTERS, form


def read_table(path):
    rows, header = {}, None
    for line in path.read_text().splitlines():
        if not line.startswith('|'):
            if not line.strip():
                header = None
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if cells and cells[0].lower() == 'where':
            header = [c.lower() for c in cells]
            continue
        if header is None or set(''.join(cells)) <= set('-: '):
            continue
        row = dict(zip(header, cells))
        where = row.get('where', '').strip('`').strip()
        if where:
            rows[where] = {'pick': row.get('pick', '').lower(), 'text': normal(row.get('final text', ''))}
    return rows


def drafts_now():
    """The `Now` column of the drafts' text-only tables, by where."""
    now = {}
    for voter in VOTERS:
        path = LANE_DIR / f'draft_{voter}.md'
        header = None
        for line in path.read_text().splitlines():
            if not line.startswith('|'):
                header = None if not line.strip() else header
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if cells and cells[0].lower() == 'where':
                header = [c.lower() for c in cells]
                continue
            if header and 'now' in header and not set(''.join(cells)) <= set('-: '):
                row = dict(zip(header, cells))
                now.setdefault(row.get('where', '').strip('`').strip(), normal(row.get('now', '')))
    return now


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    ballots = {}
    for voter in VOTERS:
        for where, vote in read_table(LANE_DIR / f'vote_{voter}.md').items():
            ballots.setdefault(where, {})[voter] = vote
    now = drafts_now()
    document = load_script()
    text_only = {t['key']: t for t in document.get('text_only', [])}
    changes, kept, split = [], [], []
    for where, votes in ballots.items():
        signatures = Counter('KEEP' if v['pick'].startswith('keep') else form(v['text']) for v in votes.values())
        best, count = signatures.most_common(1)[0]
        if count < 2 or best == 'KEEP':
            (kept if best == 'KEEP' and count >= 2 else split).append(where)
            continue
        text = Counter(v['text'] for v in votes.values() if form(v['text']) == best).most_common(1)[0][0]
        changes.append({'where': where, 'now': now.get(where, text_only.get(where, {}).get('text', '')), 'new': text})
        if where in text_only:
            text_only[where]['text'] = text
            text_only[where]['status'] = 'agreed'
    print(f'{len(ballots)} text-only lines voted: {len(changes)} changed, {len(kept)} kept, {len(split)} split '
          f'(the old words stand)')
    for change in changes:
        print(f"  {change['where']}: {change['new']}")
    if args.dry_run:
        return
    document['text_changes'] = changes
    save_script(document)


if __name__ == '__main__':
    main()
