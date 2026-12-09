#!/usr/bin/env python3
"""Lane L, task L0.4: write `lanes/L/vo_test/jobs.yml`, wave 0's voice tests, from `lanes/L/vo_test/spec.yml`.

    python3 lanes/L/tools/voice_test.py            # writes the job file and prints its docs-rate total

Two parts (lanes/L.md 6.3 and L0.4; PLAN.md section 12, G0):
- the ship's casting: each candidate voice reads the ship's baseline lines, `takes` takes each, with the ship's
  treatment (no ring, a public-address band, a short room, the Lantern's level). Jobs `s_<candidate>_<sound>`.
- round one's lines in the Lantern's voice and treatment, beside Hesper's clips (`compare`). Jobs `t_<sound>`.
The job file's `budget` is the stint's cap; the tool's guard counts the docs rate (a credit a character), which is
above what is charged, so the cap holds for what is charged too. Run `book.py vo_test --cap <budget>` before `run`.
"""
import sys

from common import LANE_DIR, dump_yaml, estimate, load_script, load_yaml
from gen_jobs import SHIP_TREATMENT


def main():
    folder = LANE_DIR / 'vo_test'
    spec = load_yaml(folder / 'spec.yml')
    script = load_script()
    rows = {r['sound']: r for r in script['lines']}
    lantern = script['voices']['lantern']
    takes = int(spec.get('takes', 2))
    jobs = []
    ship = spec['ship']
    for candidate in ship['candidates']:
        for sound in ship['lines']:
            text = rows[sound]['text']
            take_id = f"s_{candidate['id']}_{sound}_take"
            jobs.append({'id': take_id, 'kind': 'tts', 'group': 'Ship takes (untreated)', 'prompt': text,
                         'line': f'The ship: {text}', 'variants': takes, 'voice_id': candidate['voice_id'],
                         'model': ship.get('model', 'eleven_multilingual_v2'),
                         'voice_settings': dict(ship['settings'])})
            jobs.append({'id': f"s_{candidate['id']}_{sound}", 'kind': 'derived', 'each': True, 'from': [take_id],
                         'group': 'Ship casting', 'line': text, 'title': rows[sound]['key'], 'speaker': 'ship',
                         'limit_seconds': 3.5,
                         'review': {'section': 'ship', 'candidate': candidate['id'], 'sound': sound},
                         **{k: (dict(v) if isinstance(v, dict) else v) for k, v in SHIP_TREATMENT.items()}})
    for line in spec.get('lantern') or []:
        take_id = f"t_{line['sound']}_take"
        jobs.append({'id': take_id, 'kind': 'tts', 'group': 'Lantern takes (untreated)',
                     'prompt': line.get('prompt') or line['text'], 'line': line['text'], 'variants': takes,
                     'voice_id': lantern['voice_id'], 'model': lantern['model'],
                     'voice_settings': dict(lantern['voice_settings'])})
        jobs.append({'id': f"t_{line['sound']}", 'kind': 'derived', 'each': True, 'from': [take_id],
                     'group': 'Lantern lines', 'line': line['text'], 'title': line['key'], 'speaker': 'lantern',
                     'limit_seconds': 3.5 if line['key'].startswith('ship.') else 7.0,
                     'review': {'section': 'lines', 'kind': line.get('kind', ''), 'writer': line.get('writer', ''),
                                'note': line.get('note', ''), 'compare': line.get('compare'),
                                'carry': bool(line.get('carry')), 'why': line.get('why', '')},
                     **{k: (dict(v) if isinstance(v, dict) else v) for k, v in lantern['treatment'].items()}})
    total = sum(estimate(j) * j['variants'] for j in jobs if j['kind'] == 'tts')
    budget = int(spec['budget'])
    document = {'schema': 'openyamm.elevenlabs.jobs.v1', 'budget': budget,
                'defaults': {'variants': 1, 'formats': ['mp3_44100_192', 'mp3_44100_128']}, 'jobs': jobs}
    dump_yaml(folder / 'jobs.yml', document,
              '# Written by lanes/L/tools/voice_test.py from vo_test/spec.yml (L0.4); edit the spec, not this.\n')
    print(f"{folder / 'jobs.yml'}: {sum(j['kind'] == 'tts' for j in jobs)} TTS jobs, {takes} takes each; "
          f'{total} credits at the docs rate against a budget of {budget}')
    if total > budget:
        print('over the budget: the tool will stop before the last requests', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
