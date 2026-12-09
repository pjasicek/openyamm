#!/usr/bin/env python3
"""Lane L: count the writers' votes and carry the agreed lines into script.yml (lanes/L.md 6.1).

    python3 lanes/L/tools/tally.py              # round 2: lanes/L/vote_A.md, vote_B.md, vote_C.md
    python3 lanes/L/tools/tally.py --round 3    # round 3: lanes/L/vote3_A.md ... over what is still split
    python3 lanes/L/tools/tally.py --round 4    # a convergence pass (vote4_*.md) over round 3's three-way splits
    python3 lanes/L/tools/tally.py --dry-run    # count and report, change nothing
    python3 lanes/L/tools/tally.py --self-test  # the decision rules on made-up ballots

A vote file holds one markdown table whose first header cell is `Clip`, with the columns `Clip`, `Pick`,
`Final line` (round 2 also `Delivery` and `Why`). Votes are counted by unit, not by row:

- a single clip is agreed when two votes carry the same words (case and punctuation aside; the words kept are the
  most common exact form); two `cut` picks cut it;
- a two-part line (rows with `part`) is one unit: agreed when two votes carry the same words on every part (a part
  2 voted `cut` means "one clip"); part 1 cut by two votes cuts the line;
- a pool (rows with `limit: pool`) is a set: each vote's lines for the pool's ids, in any order; a line two votes
  carry is agreed; the agreed lines fill the pool's variants by votes; a pool with too few agreed lines, or a tie
  for its last place, stays split;
- the two `twin.known` rows are a set like a pool; each line starts with the twinned key in square brackets,
  `[directive.lock] Firstleaf. ...`, and two votes must carry the same key and words.

Agreed clips get `text`, `note` (the delivery of the first agreeing vote, when the round has one) and
`status: agreed` in script.yml. An agreed twin takes its key, state, class and limit from the twinned row, keeps
`needs: 120000` and `twin: known`, and the twinned row gets `unless: 120000`. Each round writes `tally<n>.json`
(round 2: `tally.json`) and, for what is still split, `ROUND<n+1>.md` with the votes side by side; a unit with
three different votes after round 3 is listed as a three-way split.
"""
import argparse
import copy
import json
import re
from collections import Counter

from common import LANE_DIR, load_script, normal, save_script, words

VOTERS = ('A', 'B', 'C')
# Clip ids renamed after the drafts were written: old id -> script.yml's.
ALIASES = {'kr_lantern_event_manifest_skipped': 'kr_lantern_manifest_skipped',
           'hh_lantern_way_home_2': 'hh_lantern_gate_home'}
TWIN_PREFIX = 'kr_lantern_twin_known_'
TWIN_RE = re.compile(r'^\s*\[\s*([a-z0-9_.\-]+)\s*\]\s*(.*)$', re.I)


def read_votes(path):
    """Rows of the tables whose first header cell is `Clip`: {clip: {'pick', 'line', 'delivery'}}."""
    votes, header = {}, None
    for line in path.read_text().splitlines():
        if not line.startswith('|'):
            if not line.strip():
                header = None
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if cells and cells[0].lower() == 'clip':
            header = [c.lower() for c in cells]
            continue
        if header is None or set(''.join(cells)) <= set('-: '):
            continue
        row = dict(zip(header, cells))
        clip = row.get('clip', '').strip('`').strip()
        clip = ALIASES.get(clip, clip)
        if not clip.startswith(('kr_', 'hh_')):
            continue
        line_text = row.get('final line', row.get('final line (exact words)', ''))
        votes[clip] = {'pick': row.get('pick', ''), 'line': normal(line_text), 'delivery': row.get('delivery', '')}
    return votes


def is_cut(vote):
    return vote is None or vote['pick'].lower().startswith('cut') or vote['line'] in ('', '-', '(cut)')


def form(text):
    return ' '.join(words(text))


def twin_parts(line):
    """'[directive.lock] Words.' -> ('directive.lock', 'Words.'); no bracket -> ('', line)."""
    match = TWIN_RE.match(line or '')
    return (match.group(1), normal(match.group(2))) if match else ('', normal(line))


# --- Units --------------------------------------------------------------------------------------------------------
def pool_family(sound):
    match = re.match(r'^(.*)_(\d+)$', sound)
    return match.group(1) if match else sound


def build_units(rows):
    """[{'kind': single|parts|pool|twin, 'name', 'rows': [row, ...]}] in script order."""
    units, by_name = [], {}
    for row in rows:
        if row['sound'].startswith(TWIN_PREFIX):
            kind, name = 'twin', 'twin.known'
        elif row.get('limit') == 'pool':
            kind, name = 'pool', row['key']
        elif row.get('part'):
            kind, name = 'parts', f"{row['key']}|{row.get('twin') or ''}"
        else:
            kind, name = 'single', row['sound']
        if name not in by_name:
            by_name[name] = {'kind': kind, 'name': name, 'rows': []}
            units.append(by_name[name])
        by_name[name]['rows'].append(row)
    return units


def clips_of(unit, ballots):
    """The ballot clips that belong to a unit (pools and twins also take ids beyond the script's variants)."""
    if unit['kind'] in ('single', 'parts'):
        return [r['sound'] for r in unit['rows']]
    family = pool_family(unit['rows'][0]['sound'])
    return sorted({c for c in ballots if pool_family(c) == family}, key=lambda c: int(c.rsplit('_', 1)[1]))


def decide_single(votes):
    """votes: {voter: vote or None}. ('agreed', text, delivery) / ('cut', ...) / ('split', ...)."""
    present = {v: x for v, x in votes.items() if x is not None}
    if sum(is_cut(x) for x in present.values()) >= 2:
        return 'cut', '', ''
    lines = [x for x in present.values() if not is_cut(x)]
    groups = Counter(form(x['line']) for x in lines)
    if groups:
        best, count = groups.most_common(1)[0]
        if count >= 2 and best:
            agreeing = [x for x in lines if form(x['line']) == best]
            text = Counter(x['line'] for x in agreeing).most_common(1)[0][0]
            return 'agreed', text, agreeing[0]['delivery']
    return 'split', '', ''


def decide_parts(unit, ballots):
    """Every part of a long line voted as one: ('agreed', [text or '' per part], [delivery per part]) / cut / split."""
    sounds = [r['sound'] for r in unit['rows']]
    tuples = {}
    for voter in VOTERS:
        parts = [ballots.get(s, {}).get(voter) for s in sounds]
        if all(p is None for p in parts):
            continue
        tuples[voter] = parts
    if sum(1 for parts in tuples.values() if is_cut(parts[0])) >= 2:
        return 'cut', [], ''
    keyed = {}
    for voter, parts in tuples.items():
        if is_cut(parts[0]):
            continue
        signature = tuple('' if is_cut(p) else form(p['line']) for p in parts)
        keyed.setdefault(signature, []).append(parts)
    if keyed:
        signature, agreeing = max(keyed.items(), key=lambda item: len(item[1]))
        if len(agreeing) >= 2:
            texts = []
            for index in range(len(sounds)):
                forms = [p[index]['line'] for p in agreeing if not is_cut(p[index])]
                texts.append(Counter(forms).most_common(1)[0][0] if forms else '')
            deliveries = [next((p[index]['delivery'] for p in agreeing if not is_cut(p[index])), '')
                          for index in range(len(sounds))]
            return 'agreed', texts, deliveries
    return 'split', [], ''


def decide_set(unit, ballots, fixed):
    """A pool or the twins: returns (agreed [(text, delivery, count)], open_slots, candidates Counter).

    `fixed` holds the forms already agreed in an earlier round (they keep their slots)."""
    clips = clips_of(unit, ballots)
    slots = [r for r in unit['rows'] if r['status'] != 'agreed']
    counts, first, delivery = Counter(), {}, {}
    for voter in VOTERS:
        seen = set()
        for clip in clips:
            vote = ballots.get(clip, {}).get(voter)
            if is_cut(vote):
                continue
            key = twin_parts(vote['line']) if unit['kind'] == 'twin' else ('', vote['line'])
            signature = (key[0], form(key[1]))
            if signature in seen or signature in fixed:
                continue
            seen.add(signature)
            counts[signature] += 1
            first.setdefault(signature, vote['line'])
            delivery.setdefault(signature, vote['delivery'])
    ranked = [s for s, c in counts.most_common() if c >= 2]
    need = len(slots)
    if unit['kind'] == 'twin':
        # One twin a key: of two agreed lines for one key only the stronger stays.
        kept, keys = [], set()
        for s in ranked:
            if s[0] and s[0] not in keys:
                kept.append(s)
                keys.add(s[0])
        ranked = kept
    take = ranked[:need]
    if need and len(ranked) > need and counts[ranked[need - 1]] == counts[ranked[need]]:
        # A tie for the last place: the tied lines go to the next round.
        tied = counts[ranked[need - 1]]
        take = [s for s in ranked if counts[s] > tied][:need]
    agreed = [(first[s], delivery[s], counts[s]) for s in take]
    candidates = Counter({first[s]: c for s, c in counts.items() if s not in take})
    return agreed, need - len(agreed), candidates


# --- Applying -------------------------------------------------------------------------------------------------
def apply_twin(row, line, rows):
    key, text = twin_parts(line)
    target = next((r for r in rows if r['key'] == key and not r['sound'].startswith(TWIN_PREFIX)
                   and r.get('twin') != 'known'), None)
    if target is None:
        raise SystemExit(f'{row["sound"]}: the twinned key {key} has no row in script.yml')
    row.update({'key': key, 'twin': 'known', 'state': target['state'], 'class': target['class'],
                'limit': target['limit'], 'needs': 120000, 'twin_of': target['sound'],
                'not_yet': target.get('not_yet', ''), 'must_keep': target.get('must_keep', ''),
                'wave': target.get('wave'), 'fired_by': target.get('fired_by')})
    if target.get('needs') not in (None, 120000):
        row['needs_also'] = target['needs']
    target['unless'] = 120000 if target.get('unless') in (None, 120000) else target['unless']
    if target.get('unless') != 120000:
        target['unless_also'] = 120000
    return text


def agree(row, text, delivery):
    row.update({'text': text, 'status': 'agreed', 'prompt': ''})
    if delivery:
        row['note'] = delivery


def run(round_number, dry_run):
    prefix = 'vote' if round_number == 2 else f'vote{round_number}'
    ballots = {}
    for voter in VOTERS:
        path = LANE_DIR / f'{prefix}_{voter}.md'
        if not path.exists():
            raise SystemExit(f'{path} is missing')
        for clip, vote in read_votes(path).items():
            ballots.setdefault(clip, {})[voter] = vote
    document = load_script()
    rows = document['lines']
    units = build_units(rows)
    result, split = {}, []
    agreed_count = cut_count = 0
    for unit in units:
        open_rows = [r for r in unit['rows'] if r['status'] not in ('agreed', 'cut')]
        if not open_rows:
            continue
        clips = clips_of(unit, ballots)
        if not any(c in ballots for c in clips):
            if round_number == 2:
                split.append(unit)
                result[unit['name']] = {'verdict': 'unvoted'}
            continue
        votes_shown = {c: {v: ballots.get(c, {}).get(v, {}).get('line') for v in VOTERS} for c in clips}
        if unit['kind'] == 'single':
            verdict, text, delivery = decide_single(ballots.get(unit['rows'][0]['sound'], {}))
            row = unit['rows'][0]
            if verdict == 'agreed':
                agree(row, text, delivery)
                agreed_count += 1
            elif verdict == 'cut':
                row.update({'status': 'cut', 'text': '', 'note': 'cut by the writers'})
                cut_count += 1
            result[unit['name']] = {'verdict': verdict, 'text': text, 'votes': votes_shown}
        elif unit['kind'] == 'parts':
            verdict, texts, delivery = decide_parts(unit, ballots)
            if verdict == 'agreed':
                for row, text, note in zip(unit['rows'], texts, delivery):
                    if text:
                        agree(row, text, note)
                        agreed_count += 1
                    else:
                        row.update({'status': 'cut', 'text': '', 'note': 'one clip (the writers)'})
                        cut_count += 1
            elif verdict == 'cut':
                for row in unit['rows']:
                    row.update({'status': 'cut', 'text': '', 'note': 'cut by the writers'})
                    cut_count += 1
            result[unit['name']] = {'verdict': verdict, 'texts': texts, 'votes': votes_shown}
        else:
            fixed = set()
            for row in unit['rows']:
                if row['status'] == 'agreed':
                    line = f"[{row['key']}] {row['text']}" if unit['kind'] == 'twin' else row['text']
                    key = twin_parts(line) if unit['kind'] == 'twin' else ('', line)
                    fixed.add((key[0], form(key[1])))
            agreed, missing, candidates = decide_set(unit, ballots, fixed)
            slots = [r for r in unit['rows'] if r['status'] != 'agreed']
            for row, (line, delivery, _count) in zip(slots, agreed):
                text = apply_twin(row, line, rows) if unit['kind'] == 'twin' else line
                agree(row, text, delivery)
                agreed_count += 1
            verdict = 'agreed' if missing == 0 else 'split'
            result[unit['name']] = {'verdict': verdict, 'agreed': [a[0] for a in agreed], 'open_slots': missing,
                                    'candidates': dict(candidates), 'votes': votes_shown}
        if result[unit['name']]['verdict'] == 'split':
            split.append(unit)
    out = LANE_DIR / ('tally.json' if round_number == 2 else f'tally{round_number}.json')
    print(f'round {round_number}: {len(units)} units; {agreed_count} clips agreed, {cut_count} cut; '
          f'{len(split)} units still split')
    status = Counter(r['status'] for r in rows)
    print('script.yml after this round: ' + ', '.join(f'{k} {v}' for k, v in sorted(status.items())))
    if dry_run:
        for unit in split:
            print('  split:', unit['name'])
        return
    out.write_text(json.dumps(result, indent=1) + '\n')
    save_script(document)
    if split:
        write_next_round(round_number, split, ballots, result)


def write_next_round(round_number, split, ballots, result):
    nxt = round_number + 1
    three_way = []
    lines = [f'# Round {nxt}: the units still split after round {round_number}', '',
             f'Each unit with the round-{round_number} votes (voter, pick, then the voted line). Write '
             f'`vote{nxt}_<id>.md` with one table `| Clip | Pick | Final line |` covering only these clips.', '']
    for unit in split:
        rows = unit['rows']
        info = result.get(unit['name'], {})
        lines.append(f"## {unit['name']} ({unit['kind']})")
        if unit['kind'] in ('pool', 'twin'):
            slots = [r['sound'] for r in rows if r['status'] != 'agreed']
            done = [r['text'] if unit['kind'] == 'pool' else f"[{r['key']}] {r['text']}"
                    for r in rows if r['status'] == 'agreed']
            lines.append(f'- Agreed already: {"; ".join(done) if done else "none"}')
            lines.append(f'- Slots to fill: {", ".join(slots)}')
            lines.append('- Candidates (votes):')
            for text, count in Counter(info.get('candidates', {})).most_common():
                lines.append(f'  - ({count}) {text}')
        else:
            distinct = set()
            for row in rows:
                lines.append(f"- `{row['sound']}`")
                for voter in VOTERS:
                    vote = ballots.get(row['sound'], {}).get(voter)
                    shown = f"{vote['pick']}: {vote['line'] or '-'}" if vote else '-'
                    lines.append(f'  - {voter} ({shown})')
            for voter in VOTERS:
                distinct.add(tuple(form((ballots.get(r['sound'], {}).get(voter) or {}).get('line', ''))
                                   for r in rows))
            if round_number >= 3 and len(distinct) == 3:
                three_way.append(unit['name'])
        lines.append('')
    path = LANE_DIR / f'ROUND{nxt}.md'
    path.write_text('\n'.join(lines))
    print(f'{path}: {len(split)} units')
    if three_way:
        print('three-way splits:', ', '.join(three_way))


# --- Self-test ------------------------------------------------------------------------------------------------
def self_test():
    v = lambda line, pick='A', delivery='': {'pick': pick, 'line': line, 'delivery': delivery}  # noqa: E731
    assert decide_single({'A': v('One.'), 'B': v('one'), 'C': v('Two.')})[0] == 'agreed'
    assert decide_single({'A': v('-', 'cut'), 'B': v('-', 'cut'), 'C': v('Two.')})[0] == 'cut'
    assert decide_single({'A': v('One.'), 'B': v('Two.'), 'C': v('Three.')})[0] == 'split'
    rows = [{'sound': 'x', 'part': 1, 'key': 'k', 'status': 'open'},
            {'sound': 'x_2', 'part': 2, 'key': 'k', 'status': 'open'}]
    unit = {'kind': 'parts', 'name': 'k|', 'rows': rows}
    ballots = {'x': {'A': v('First.'), 'B': v('First.'), 'C': v('First.')},
               'x_2': {'A': v('Second.'), 'B': v('-', 'cut'), 'C': v('Other.')}}
    assert decide_parts(unit, ballots)[0] == 'split'
    ballots['x_2']['C'] = v('-', 'cut')
    verdict, texts, _ = decide_parts(unit, ballots)
    assert verdict == 'agreed' and texts == ['First.', ''], texts
    pool_rows = [{'sound': f'p_{n}', 'key': 'pool.x', 'limit': 'pool', 'status': 'open'} for n in (1, 2)]
    unit = {'kind': 'pool', 'name': 'pool.x', 'rows': pool_rows}
    ballots = {'p_1': {'A': v('a'), 'B': v('b'), 'C': v('c')},
               'p_2': {'A': v('b'), 'B': v('a'), 'C': v('d')}}
    agreed, missing, _ = decide_set(unit, ballots, set())
    assert missing == 0 and sorted(a[0] for a in agreed) == ['a', 'b'], agreed
    ballots = {'p_1': {'A': v('a'), 'B': v('b'), 'C': v('c')},
               'p_2': {'A': v('b'), 'B': v('c'), 'C': v('a')}}
    agreed, missing, _ = decide_set(unit, ballots, set())
    assert missing == 2 and not agreed, (agreed, missing)  # a, b and c each twice: a tie for the places
    ballots = {'p_1': {'A': v('a'), 'B': v('a'), 'C': v('c')},
               'p_2': {'A': v('b'), 'B': v('c'), 'C': v('b')},
               'p_3': {'A': v('c'), 'B': v('b'), 'C': v('d')}}
    agreed, missing, _ = decide_set(unit, ballots, set())
    assert missing == 0 and sorted(a[0] for a in agreed) == ['b', 'c'], agreed  # b and c three times, a twice
    twin_rows = [{'sound': f'{TWIN_PREFIX}{n}', 'key': 'twin.known', 'status': 'open'} for n in (1, 2)]
    unit = {'kind': 'twin', 'name': 'twin.known', 'rows': twin_rows}
    ballots = {f'{TWIN_PREFIX}1': {'A': v('[directive.lock] Green.'), 'B': v('[directive.lock] Green.'),
                                   'C': v('[voice.first_directive] Glow.')},
               f'{TWIN_PREFIX}2': {'A': v('[event.threeway_first] Each other.'), 'B': v('[directive.leaks] Hull.'),
                                   'C': v('[directive.lock] Green, again.')}}
    agreed, missing, candidates = decide_set(unit, ballots, set())
    assert missing == 1 and agreed[0][0] == '[directive.lock] Green.', agreed
    print('self-test passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--round', type=int, default=2)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    run(args.round, args.dry_run)


if __name__ == '__main__':
    main()
