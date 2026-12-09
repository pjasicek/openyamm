#!/usr/bin/env python3
"""Lane L: check one writer's vote file against script.yml and the set rules before it is tallied.

    python3 lanes/L/tools/check_vote.py lanes/L/vote_A.md              # round 2: every clip of script.yml
    python3 lanes/L/tools/check_vote.py lanes/L/vote3_A.md --round 3   # round 3: the clips of ROUND3.md only

Errors: a clip missing or unknown; a pool with more or fewer lines than its variants, or one line twice; a twin
line without its `[key]`, with a key script.yml lacks, or on a part line or a pool; a line over its length (110
characters; 40 for a `sprung` moment; 30 for the ship); an exclamation mark; a number of seconds; part 2 with words
under a cut part 1; more than five "my makers" or more than three Hesper turns in the file.
Warnings: words above the row's state (triggers file section 3); "Hesper" without Hesper's QBit; "you" in a ship
line; the same pick missing on the two parts of one line.
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

from check_script import ALLOWED_ECHOES, FIRST_KNOWN, ORDER, SECONDS, grams, hesper_lines
from common import LANE_DIR, load_script, words
from tally import TWIN_PREFIX, form, is_cut, pool_family, read_votes, twin_parts


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('vote')
    parser.add_argument('--round', type=int, default=2)
    args = parser.parse_args()
    votes = read_votes(Path(args.vote))
    rows = load_script()['lines']
    by_sound = {r['sound']: r for r in rows}
    by_key = {}
    for row in rows:
        by_key.setdefault(row['key'], []).append(row)
    errors, warnings = [], []

    if args.round == 2:
        expected = {r['sound'] for r in rows if r['status'] not in ('agreed', 'cut')}
    else:
        text = (LANE_DIR / f'ROUND{args.round}.md').read_text()
        expected = set(re.findall(r'`((?:kr|hh)_[a-z0-9_]+)`', text))
        expected |= {s.strip() for line in re.findall(r'Slots to fill: (.*)', text) for s in line.split(',')}
    families = {pool_family(s) for s in expected if by_sound.get(s, {}).get('limit') == 'pool'
                or s.startswith(TWIN_PREFIX)}
    for clip in sorted(expected - set(votes)):
        errors.append(f'{clip}: no row')
    for clip in sorted(set(votes) - expected):
        if pool_family(clip) not in families:
            errors.append(f'{clip}: not a clip of this round')

    # Pools and twins: the right number of lines, none twice.
    for family in sorted(families):
        need = sum(1 for s in expected if pool_family(s) == family)
        lines = [votes[c]['line'] for c in votes if pool_family(c) == family and not is_cut(votes[c])]
        if len(lines) != need:
            errors.append(f'{family}: {len(lines)} lines, the round needs {need}')
        twice = [k for k, n in Counter(form(x) for x in lines).items() if n > 1]
        if twice:
            errors.append(f'{family}: a line twice: {twice[0]}')

    makers, echoes = 0, []
    hesper_grams = set().union(*(grams(line) for line in hesper_lines()))
    for clip, vote in votes.items():
        row = by_sound.get(clip)
        if row is None:
            family_rows = [r for r in rows if pool_family(r['sound']) == pool_family(clip)]
            row = family_rows[-1] if family_rows else None
        if row is None or is_cut(vote):
            continue
        text = vote['line']
        state = row.get('state', 'S0')
        if clip.startswith(TWIN_PREFIX):
            key, text = twin_parts(text)
            targets = [r for r in by_key.get(key, []) if not r['sound'].startswith(TWIN_PREFIX)]
            if not key:
                errors.append(f'{clip}: a twin line starts with its [key]')
            elif not targets:
                errors.append(f'{clip}: [{key}] is no key of script.yml')
            elif targets[0].get('part') or targets[0].get('limit') == 'pool' or len(targets) > 1:
                errors.append(f'{clip}: [{key}] is a long line, a pool or a twin already; twin a one-clip row')
            else:
                state = targets[0]['state']
        limit = 30 if row['speaker'] == 'ship' else (40 if row.get('moment') == 'sprung' else 110)
        if len(text) > limit:
            errors.append(f'{clip}: {len(text)} characters, over {limit}: {text}')
        if '!' in text:
            errors.append(f'{clip}: an exclamation mark')
        if SECONDS.search(text):
            errors.append(f'{clip}: names seconds (K-24)')
        lowered = text.lower()
        makers += lowered.count('my makers')
        if row.get('world') != 'hesper' and state in ORDER:
            for known_at, pattern in FIRST_KNOWN:
                if ORDER.index(state) < ORDER.index(known_at):
                    found = re.findall(pattern, lowered)
                    if found:
                        warnings.append(f'{clip}: says {sorted(set(found))} at {state}, known from {known_at}')
        if 'hesper' in lowered and row.get('needs') != 120000 and row.get('world') != 'hesper' \
                and not clip.startswith(TWIN_PREFIX):
            warnings.append(f'{clip}: names Hesper without needs 120000')
        if row['speaker'] == 'ship' and re.search(r'\b(you|your)\b', lowered):
            warnings.append(f'{clip}: the ship says "you"')
        if row.get('world') != 'hesper' and grams(text) & hesper_grams:
            echoes.append(clip)
            if not any(echo in ' '.join(words(text)) for echo in ALLOWED_ECHOES):
                warnings.append(f'{clip}: shares a Hesper turn: {sorted(grams(text) & hesper_grams)[:2]}')

    # Two-part lines: part 2 under a cut part 1, and picks that differ.
    for key, key_rows in by_key.items():
        parts = [r for r in key_rows if r.get('part') and r['sound'] in votes]
        if len(parts) < 2:
            continue
        first, second = votes[parts[0]['sound']], votes[parts[1]['sound']]
        if is_cut(first) and not is_cut(second):
            errors.append(f'{parts[1]["sound"]}: words under a cut part 1')
        if first['pick'].split()[0:1] != second['pick'].split()[0:1] and not is_cut(second):
            warnings.append(f'{key}: part 1 picks {first["pick"]!r}, part 2 {second["pick"]!r}')

    if makers > 5:
        errors.append(f'"my makers" {makers} times (at most 5)')
    if len(echoes) > 3:
        errors.append(f'{len(echoes)} lines share a five-word Hesper turn (at most 3): {echoes}')
    for line in warnings:
        print('warning:', line)
    for line in errors:
        print('ERROR:', line)
    print(f'{len(votes)} rows; {len(errors)} errors, {len(warnings)} warnings; "my makers" {makers}; '
          f'Hesper turns {len(echoes)}')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
