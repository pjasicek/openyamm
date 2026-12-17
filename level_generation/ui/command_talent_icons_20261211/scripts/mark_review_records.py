#!/usr/bin/env python3
"""Marks the first candidates of the review retries (Mark Prey, Twin Bond) as not selected in raw/runs_<id>.json; the
worker left both records of each selected. One-off record fix, kept for the trail."""
import json
import os

STUDY = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
REASONS = {
    'mark_prey': 'Replaced in review (batch d): the dark brown brute turned into a muddy blob under the crosshair at 40 px.',
    'twin_bond': 'Replaced in review (batch d): a wide strip of two edge-on circles that shrank to two smudges at 40 px.',
}


def main():
    for talent, reason in REASONS.items():
        path = os.path.join(STUDY, 'raw', 'runs_' + talent + '.json')
        with open(path) as f:
            records = json.load(f)
        for record in records:
            if record['file'] == 'raw/' + talent + '_1.png':
                record['selected'] = False
                record['reason'] = reason + ' First pick: ' + record['reason']
        with open(path, 'w') as f:
            json.dump(records, f, indent=1, ensure_ascii=False)
            f.write('\n')


if __name__ == '__main__':
    main()
