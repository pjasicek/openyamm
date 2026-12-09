#!/usr/bin/env python3
"""Lane L: write `lanes/L/vo/jobs.yml` (the ElevenLabs tool's job file) from `lanes/L/script.yml`.

    python3 lanes/L/tools/gen_jobs.py                     # rows with status agreed
    python3 lanes/L/tools/gen_jobs.py --batch 1           # only recording batch 1 (lanes/L.md section 5)
    python3 lanes/L/tools/gen_jobs.py --sounds a b ...    # only these clips
    python3 lanes/L/tools/gen_jobs.py --estimate          # print the characters and credits of every worded row

Each line is two jobs, as Hesper's (`level_generation/sounds/hh_vo/gen_jobs.py`): `<sound>_take`, three TTS takes in
the speaker's voice (script.yml `voices`), and `<sound>`, the clip the game plays: each take treated (`each: true`).
The Lantern's treatment is the 78 Hz ring modulation and the 170-6,600 Hz band; the tool applies `ring` only on a
derived job. The ship's is its own (no ring, a public-address band, a short room, the Lantern's level) and its rows
are left out until `voices.ship.voice_id` is set (cast at G0). Hesper's clips (`world: hesper`) are made in
Hesper's `hh_vo` delivery and left out here. The job file's `budget` is the tool's guard at list prices
(common.py `TOOL_BUDGETS`); the voice split itself (PLAN.md section 4) is held by book.py.
"""
import argparse
import sys

from common import LANE_DIR, TOOL_BUDGETS, dump_jobs, load_script

# The ship's treatment (lanes/L.md 6.3): no ring; a public-address band; a short room; loudness matched to the
# Lantern's clips (their loudest 100 ms sit at about -14 dBFS: Hesper's hh_vo picks, measured 2026-12-05).
SHIP_TREATMENT = {'highpass_hz': 280, 'lowpass_hz': 4200,
                  'room': {'seconds': 0.5, 'mix': 0.14, 'lowpass_hz': 3500, 'predelay_ms': 10},
                  'loudness_db': -14.0}
SHIP_SETTINGS = {'stability': 0.75, 'similarity_boost': 0.8}


def voice_jobs(row, voices, group_take, group_clip, variants=3):
    """The take job and the derived (installed) job of one script row; None for a ship row while uncast."""
    speaker = row['speaker']
    voice = voices[speaker]
    if not voice.get('voice_id'):
        return None
    treatment = voice['treatment'] if isinstance(voice.get('treatment'), dict) else SHIP_TREATMENT
    settings = voice.get('voice_settings') or SHIP_SETTINGS
    limit = 3.5 if speaker == 'ship' else (6.0 if row['key'] == 'web.first_open' else 7.0)
    take = {'id': row['sound'] + '_take', 'kind': 'tts', 'group': group_take, 'prompt': row.get('prompt') or row['text'],
            'line': row['text'], 'variants': variants, 'voice_id': voice['voice_id'],
            'model': voice.get('model', 'eleven_multilingual_v2'), 'voice_settings': dict(settings)}
    clip = {'id': row['sound'], 'kind': 'derived', 'each': True, 'from': [take['id']], 'group': group_clip,
            'line': row['text'], 'title': row['key'], 'speaker': speaker, 'limit_seconds': limit,
            'sound_id': row.get('id'), **{k: (dict(v) if isinstance(v, dict) else v) for k, v in treatment.items()}}
    return take, clip


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--status', action='append', help='statuses to take (default: agreed)')
    parser.add_argument('--batch', type=int)
    parser.add_argument('--sounds', nargs='*')
    parser.add_argument('--estimate', action='store_true')
    parser.add_argument('--with-held', action='store_true', help='also rows with a `hold` (drop lines before P4/P5)')
    args = parser.parse_args()
    document = load_script()
    rows = document['lines']
    if args.estimate:
        worded = [r for r in rows if r['text'] and r.get('world') != 'hesper']
        characters = sum(len(r.get('prompt') or r['text']) for r in worded)
        print(f'{len(worded)} worded clips of {len(rows)}, {characters} characters: about {3 * characters} credits '
              f'booked at the docs rate for three takes, about {round(1.38 * characters)} charged at Hesper\'s rate')
        return
    statuses = set(args.status or ['agreed'])
    chosen = [r for r in rows if r['status'] in statuses and r['text']]
    held = [r['sound'] for r in chosen if r.get('hold') and not args.with_held]
    chosen = [r for r in chosen if r['sound'] not in set(held)]
    if args.batch is not None:
        chosen = [r for r in chosen if r.get('batch', r['wave']) == args.batch]
    if args.sounds:
        chosen = [r for r in chosen if r['sound'] in set(args.sounds)]
    jobs, skipped = [], []
    for row in chosen:
        if row.get('world') == 'hesper':
            skipped.append(f"{row['sound']} (Hesper's: hh_vo)")
            continue
        pair = voice_jobs(row, document['voices'], 'takes', 'clips')
        if pair is None:
            skipped.append(f"{row['sound']} (the ship is not cast yet)")
            continue
        jobs.extend(pair)
    out = {'schema': 'openyamm.elevenlabs.jobs.v1', 'budget': TOOL_BUDGETS['vo'],
           'defaults': {'variants': 1, 'formats': ['mp3_44100_192', 'mp3_44100_128']}, 'jobs': jobs}
    target = LANE_DIR / 'vo/jobs.yml'
    target.parent.mkdir(exist_ok=True)
    header = '# Written by lanes/L/tools/gen_jobs.py from lanes/L/script.yml; edit the script, not this.\n'
    dump_jobs(target, out, header, 'vo')
    print(f'{target}: {len(jobs) // 2} lines, {len(jobs)} jobs')
    for line in skipped:
        print('  left out:', line, file=sys.stderr)
    for sound in held:
        print(f'  held: {sound} (script.yml `hold`; --with-held to include)', file=sys.stderr)


if __name__ == '__main__':
    main()
