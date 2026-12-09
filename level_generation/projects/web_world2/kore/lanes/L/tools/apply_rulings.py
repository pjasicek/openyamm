#!/usr/bin/env python3
"""Lane L: apply to script.yml the rulings that came from outside the writers' votes (stint 2, 2026-12-05).

    python3 lanes/L/tools/apply_rulings.py            # idempotent: run again after any tally
    python3 lanes/L/tools/apply_rulings.py --dry-run

1. `event.death_wake` is cut: the on-load hook cannot tell a death (lane W, `lanes/W_STATE.md`, answer 4a; no engine
   flag is planned). The writers' agreed words are kept in `cut_words` in case one ever is.
2. Hesper's second way-home line is `lantern.voice.gate_home`, said once at the first click on the Gate Mesa's gate
   ring, before the box opens (lane W, answer 4c): key `hesper.gate_home`, sound `hh_lantern_gate_home` (was
   `hesper.way_home_2`, `hh_lantern_way_home_2`; tally.py maps the old id). Its words may not repeat `beacon_home`'s;
   round two's line did ("at no cost", "Coming back ..."), so it is reopened for round four.
3. `state_ok`: three words above a row's state that all three voters kept, each for the reason given here.
4. Rows marked `new_key` whose key lane W has since added to `directives.yml` lose the mark.
5. `hold`: drop lines wait for proofs P4 and P5 (lanes/L.md 5, batch 1: a fallback turns drops into bursts);
   `gen_jobs.py` leaves held rows out unless `--with-held`.
"""
import argparse

from check_script import baseline_keys
from common import load_script, save_script, words

GATE_OLD, GATE_NEW = 'hh_lantern_way_home_2', 'hh_lantern_gate_home'
GATE_CONFLICT = 'The gate ring will send you home from the mesa, at no cost. Coming back to the hive is your own idea.'
STATE_OK = {
    'kr_lantern_hail_next_2': {'manifest': 'names the document, not its content ("should be in the Cold Stacks"); '
                                           'the three voters, round two'},
    'kr_lantern_spring_next': {'autumn': 'said as the Season Lock opens on autumn: the moment she learns it; the '
                                         'three voters, round two'},
    'kr_lantern_place_season_lock': {'autumn': 'inside the open Season Lock, after spring.next named it; the three '
                                               'voters, round two'},
}
HOLD = {'voice.drop_after', 'pool.drop.sprung', 'pool.drop.after'}
HOLD_REASON = 'proofs P4 and P5 (baseline/world/SLICE_0.md): a fallback turns drops into bursts'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    document = load_script()
    rows = document['lines']
    keys, _ = baseline_keys()
    done = []
    for row in rows:
        if row['key'] == 'event.death_wake' and row['status'] != 'cut':
            row.update({'cut_words': row['text'], 'text': '', 'status': 'cut',
                        'note': 'cut: the on-load hook cannot tell a death (lane W, 2026-12-05)'})
            done.append(f"cut {row['sound']}")
        if row['sound'] in (GATE_OLD, GATE_NEW):
            if row['sound'] == GATE_OLD or row['key'] != 'hesper.gate_home':
                row.update({'sound': GATE_NEW, 'key': 'hesper.gate_home',
                            'fired_by': 'W (Hesper: first click on the Gate Mesa\'s gate ring, before the box opens)',
                            'not_yet': "Nothing of Kore; not beacon_home's words or turn (lane W)"})
                done.append(f'renamed {GATE_OLD} to {GATE_NEW}')
            if words(row['text']) == words(GATE_CONFLICT):
                row.update({'text': '', 'status': 'open', 'prompt': '',
                            'note': "reopened: round two's words repeat beacon_home's (lane W's condition)"})
                done.append(f'reopened {GATE_NEW}')
        for word, reason in STATE_OK.get(row['sound'], {}).items():
            if (row.get('state_ok') or {}).get(word) != reason:
                row.setdefault('state_ok', {})[word] = reason
                done.append(f"state_ok {row['sound']}: {word}")
        if row.get('new_key') and row['key'] in keys and not row.get('twin'):
            del row['new_key']
            done.append(f"new_key mark off {row['sound']}")
        if row['key'] in HOLD and row.get('hold') != HOLD_REASON:
            row['hold'] = HOLD_REASON
            done.append(f"hold {row['sound']}")
    print('\n'.join(done) or 'nothing to change')
    if not args.dry_run and done:
        save_script(document)


if __name__ == '__main__':
    main()
