#!/usr/bin/env python3
"""Lane L: check `lanes/L/script.yml` against the baseline and the rules for the set (lanes/L.md 6.1 and 7).

    python3 lanes/L/tools/check_script.py            # errors and warnings; exit 1 on an error
    python3 lanes/L/tools/check_script.py --quiet    # errors and the counts only

Errors (they fail the check):
- a voiced key of `baseline/systems/directives.yml` with no row, or a row claiming a baseline key that does not
  exist there (rows marked `new_key` are requests to lane W and are listed);
- two rows with one `sound`, or one sound id twice, or an id outside the agreed block (`id_block` in script.yml);
- a row agreed, recorded or installed that is over its length (110 characters; 40 for a `sprung` moment; 30 for the
  ship), has no words, has a `prompt` with other words than its `text`, or has an exclamation mark or a number of
  seconds;
- more than five "my makers" or more than three Hesper turns (a shared run of five words) among the agreed rows.
Warnings (a person reads them): the same for baseline and open rows; words above a row's state (triggers file
section 3), except the words a row's `state_ok` lists with the reason they are right there; "Hesper" in a row that does not need Hesper's QBit 120000; "you" in a ship line; pools short of variants.
"""
import argparse
import re
import sys

from common import DIRECTIVES, REPO, load_script, load_yaml, words

# Words she first learns at each state (triggers file section 3). A row may use a word only from its state on.
FIRST_KNOWN = [
    ('S1', r'\b(ship|ship\'s|hull|decks?|garden|gardens|gardeners?|kore|nursery)\b'),
    ('S2', r'\benroth\b'),
    ('S3', r'\b(almanacs?|cradles?|firstleaf|(?<!blinking )(?<!cyan )lamp)\b'),
    ('S4', r'\b(manifest|destroyer|planting on arrival)\b'),
    ('S5', r'\b(lastleaf|combine|sun rail|autumn)\b'),
    ('S6', r'\bregard\b'),
    ('S8', r'\bfallow\b'),
]
ORDER = ['-', 'S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8']
ALLOWED_ECHOES = ['still your problem', 'better than it did', 'i will mind the']
FINISHED = ('agreed', 'recorded', 'installed')
# A duration in seconds (K-24), not the ordinal ("Second ring", "a second deck").
SECONDS = re.compile(r'\bseconds\b|\b(\d+|one|half a|in a|wait a|just a)\s+second\b', re.I)


def baseline_keys():
    data = load_yaml(DIRECTIVES)
    keys = set()
    for d in data['directives']:
        keys.add(f"directive.{d['key']}")
        for field in ('next', 'next_missing'):
            if d.get(field):
                keys.add(f"directive.{d['key']}.{field}")
    keys.update(f"kill.{k['monster']}" for k in data['kills'])
    voiced = {f'voice.{name}' for name, entry in data['lantern']['voice'].items() if entry.get('sound')}
    text_only = {f'voice.{name}' for name, entry in data['lantern']['voice'].items() if not entry.get('sound')}
    keys.update(voiced)
    keys.update(f"enter.{e['key']}" for e in data['lantern']['enter'])
    keys.update(f"ship.{e['ambush']}" for e in data['lantern']['ship']['lines'])
    return keys, text_only


def hesper_lines():
    path = REPO / 'level_generation/sounds/hh_vo/jobs.yml'
    jobs = load_yaml(path)['jobs']
    return [j['line'] for j in jobs if j['kind'] == 'derived' and j.get('line')]


def grams(text, n=5):
    """Five-word runs: four flagged ordinary phrases ("is at the top"); five catch Hesper's real turns."""
    w = words(text)
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--quiet', action='store_true')
    args = parser.parse_args()
    document = load_script()
    rows = document['lines']
    errors, warnings = [], []
    keys, text_only = baseline_keys()

    present = {r['key'] for r in rows} | {r.get('also') for r in rows if r.get('also')}
    present |= {t['key'] for t in document.get('text_only', [])}
    for key in sorted(keys - present):
        errors.append(f'baseline key {key} has no row')
    new_keys = sorted({r['key'] for r in rows if r.get('new_key') and r['key'] not in keys and r['status'] != 'cut'})
    new_twins = sorted({r['sound'] for r in rows if r.get('new_key') and r['key'] in keys and r.get('twin')})
    landed = sorted({r['sound'] for r in rows if r.get('new_key') and r['key'] in keys and not r.get('twin')})
    for row in rows:
        if row['key'] not in keys and not row.get('new_key') and row.get('world') != 'hesper' \
                and row['key'] != 'web.first_open':
            errors.append(f"{row['sound']}: key {row['key']} is not in the baseline and not marked new_key")
    for key in sorted(text_only - present):
        errors.append(f'text-only baseline key {key} is missing from text_only')

    seen, ids = {}, {}
    block = document.get('id_block')
    for row in rows:
        if row['sound'] in seen:
            errors.append(f"sound {row['sound']} twice")
        seen[row['sound']] = row
        if row.get('id') is not None and row.get('world') != 'hesper':
            if row['id'] in ids:
                errors.append(f"id {row['id']} on {ids[row['id']]} and {row['sound']}")
            ids[row['id']] = row['sound']
            if block and not block[0] <= row['id'] <= block[1]:
                errors.append(f"{row['sound']}: id {row['id']} outside the block {block}")

    hesper = hesper_lines()
    hesper_grams = set().union(*(grams(line) for line in hesper))
    makers, echoes = 0, []
    for row in rows:
        text = row['text'] or ''
        finished = row['status'] in FINISHED
        complain = errors.append if finished else warnings.append
        name = f"{row['sound']} ({row['status']})"
        if finished and not text:
            errors.append(f'{name}: no words')
        if not text:
            continue
        limit = 30 if row['speaker'] == 'ship' else (40 if row.get('moment') == 'sprung' else 110)
        if len(text) > limit:
            complain(f'{name}: {len(text)} characters, over {limit}')
        if '!' in text:
            complain(f'{name}: an exclamation mark')
        if SECONDS.search(text):
            complain(f'{name}: names seconds (K-24)')
        if row.get('prompt') and not words(row['prompt']) == words(text):
            complain(f'{name}: the prompt says other words than the text')
        lowered = text.lower()
        if 'my makers' in lowered:
            makers += lowered.count('my makers') if finished else 0
        state = row.get('state', 'S0')
        allowed = {w.lower() for w in (row.get('state_ok') or {})}
        if row.get('world') != 'hesper' and state in ORDER:
            for known_at, pattern in FIRST_KNOWN:
                if ORDER.index(state) < ORDER.index(known_at):
                    found = [w for w in re.findall(pattern, lowered) if w not in allowed]
                    if found:
                        warnings.append(f"{name}: says {sorted(set(found))} at {state}, known from {known_at}")
        if 'hesper' in lowered and row.get('needs') != 120000 and row.get('world') != 'hesper' \
                and row.get('twin') != 'known':
            warnings.append(f'{name}: names Hesper without needs 120000')
        if row['speaker'] == 'ship' and re.search(r'\b(you|your)\b', lowered):
            warnings.append(f'{name}: the ship says "you"')
        if row.get('world') != 'hesper':
            shared = grams(text) & hesper_grams
            if shared and not any(echo in ' '.join(words(text)) for echo in ALLOWED_ECHOES):
                (echoes.append(name) if finished else None)
                warnings.append(f'{name}: shares a Hesper turn: {sorted(shared)[:2]}')
            elif shared and finished:
                echoes.append(name)
    if makers > 5:
        errors.append(f'"my makers" {makers} times among finished rows (at most 5)')
    if len(echoes) > 3:
        errors.append(f'{len(echoes)} finished rows share a Hesper turn (at most 3): {echoes}')

    counts = {}
    for row in rows:
        counts[row['status']] = counts.get(row['status'], 0) + 1
    print(f"{len(rows)} clips ({sum(r['speaker'] == 'lantern' for r in rows)} the Lantern, "
          f"{sum(r['speaker'] == 'ship' for r in rows)} the ship); status " +
          ', '.join(f'{k} {v}' for k, v in sorted(counts.items())))
    print(f'{len(new_keys)} keys are new (requests to lane W): {", ".join(new_keys)}')
    print(f'{len(new_twins)} new twins of baseline keys (requests to lane W): {", ".join(new_twins)}')
    if landed:
        print(f'{len(landed)} rows marked new_key whose key lane W has added (the mark can go): {", ".join(landed)}')
    if not args.quiet:
        for line in warnings:
            print('warning:', line)
    print(f'{len(errors)} errors, {len(warnings)} warnings')
    for line in errors:
        print('ERROR:', line)
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
