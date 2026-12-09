#!/usr/bin/env python3
"""Lane L: read every take of every voiced clip of a delivery and pick one (writes `choice` and `listening` into the
delivery's picks.yml, and out/takes.json for the review page).

    level_generation/sounds/xeen_20261120/work/venv/bin/python lanes/L/tools/pick.py [--delivery vo] [clip ...]

Hesper's pick (`level_generation/sounds/hh_vo/pick.py`), with Kore's names and each clip's own limit (the derived
job's `limit_seconds`: the Lantern 7.0 s, the ship 3.5 s, the Web greeting 6.0 s). Per take (out/<clip>/vN.wav, the
treated clip the game plays; the pitch from the dry take, out/<from>/vN.wav):
- the words: faster-whisper small.en at most one word off and base.en two (names read leniently), the takes with the
  fewest small.en errors first;
- the length: within the clip's limit;
- the delivery: dry and unhurried. The pitch spread (standard deviation of F0 in semitones over voiced frames) is the
  proxy for acting: the take with the least wins, among the takes no more than 8 % faster than the slowest.
Nobody in this lane can hear: the page shows every take, and the user's ear overrules the pick.
"""
import argparse
import json
import math
import re
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import yaml
from scipy.io import wavfile
from scipy.signal import resample_poly

LANE_DIR = Path(__file__).resolve().parent.parent
NAMES = {'kore', 'enroth', 'hesper', 'kreegan', 'escaton', 'firstleaf', 'lastleaf', 'rind', 'almanac', 'almanacs',
         'rimeworks', 'glasshouse', 'apiary', 'heartwood', 'granary', 'midden', 'combine', 'husbandman',
         'lamplighter', 'archivist', 'islandback', 'gardeners', 'gardener', 'thawed', 'russetwood', 'lilymere',
         'parterre', 'sunbird', 'mould', 'miller', 'seven', 'crowned', 'warden', 'antagarich', 'jadame', 'cradle',
         'cradles', 'manifest', 'midsummer', 'skylight', 'arborist', 'pruner', 'pruners', 'tiller', 'tillers',
         'heliostat', 'specimen', 'griffin', 'hart', 'share', 'regard', 'limb', 'antenna', 'fleet', 'canister'}
NUMERALS = {'i': 'one', 'ii': 'two', 'iii': 'three'}


def words(text, numerals=False):
    text = re.sub(r'<[^>]+>', ' ', text.lower()).replace("'s", 's').replace('-', ' ').replace('colour', 'color')\
        .replace('cancelled', 'canceled')
    result = re.sub(r"[^a-z0-9 ]+", ' ', text).split()
    if numerals:
        result = [NUMERALS.get(w, w) for w in result]
    return [{'1': 'one', '2': 'two', '3': 'three', '4': 'four'}.get(w, w) for w in result]


def errors(expected, heard):
    if ''.join(expected) == ''.join(heard):
        return 0
    matcher = SequenceMatcher(a=expected, b=heard, autojunk=False)
    count = 0
    for op, a0, a1, b0, b1 in matcher.get_opcodes():
        if op == 'equal':
            continue
        span = expected[a0:a1]
        if op == 'replace' and ''.join(span) == ''.join(heard[b0:b1]):
            continue
        if op == 'replace' and all(w in NAMES for w in span) and (b1 - b0) <= 2 * len(span):
            continue
        count += max(a1 - a0, b1 - b0)
    return count


def load(path, rate_out=16000):
    rate, data = wavfile.read(path)
    audio = data.astype(np.float32) / (32768.0 if data.dtype == np.int16 else 1.0)
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    return (resample_poly(audio, rate_out, rate).astype(np.float32) if rate != rate_out else audio), rate


def pitch_spread(path):
    """F0 by normalised autocorrelation per 40 ms frame (60-400 Hz); the spread of the voiced frames in semitones."""
    audio, _ = load(path, 16000)
    frame, hop = 640, 160
    values = []
    level = np.sqrt(np.mean(audio ** 2)) + 1e-9
    for start in range(0, len(audio) - frame, hop):
        x = audio[start:start + frame]
        if np.sqrt(np.mean(x ** 2)) < 0.5 * level:
            continue
        x = x - x.mean()
        corr = np.correlate(x, x, 'full')[frame - 1:]
        corr /= corr[0] + 1e-9
        lo, hi = 16000 // 400, 16000 // 60
        lag = lo + int(np.argmax(corr[lo:hi]))
        if corr[lag] > 0.55:
            values.append(12 * math.log2(16000 / lag / 100.0))
    if len(values) < 10:
        return 99.0, 0.0
    values = np.array(values)
    median = np.median(values)
    values = values[np.abs(values - median) < 7]
    return float(np.std(values)), float(100 * 2 ** (median / 12))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--delivery', default='vo')
    parser.add_argument('clips', nargs='*')
    args = parser.parse_args()
    from faster_whisper import WhisperModel
    folder = LANE_DIR / args.delivery
    jobs = yaml.safe_load((folder / 'jobs.yml').read_text())['jobs']
    lines = [j for j in jobs if j['kind'] == 'derived' and j.get('line')]
    only = set(args.clips)
    models = {name: WhisperModel(name, device='cpu', compute_type='int8', cpu_threads=8)
              for name in ('small.en', 'base.en')}
    picks_path = folder / 'picks.yml'
    picks = (yaml.safe_load(picks_path.read_text()) or {}) if picks_path.exists() else {}
    report_path = folder / 'out/takes.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    for job in lines:
        clip = job['id']
        if only and clip not in only:
            continue
        expected = words(job['line'], numerals=True)
        source = job['from'][0]
        takes = []
        for path in sorted((folder / 'out' / clip).glob('v[0-9]*.wav')):
            audio, _ = load(path)
            seconds = len(audio) / 16000
            heard, verdict = {}, {}
            for name, model in models.items():
                segments, _ = model.transcribe(audio, language='en', beam_size=5)
                heard[name] = ' '.join(s.text.strip() for s in segments)
                verdict[name] = errors(expected, words(heard[name], numerals=True))
            dry = folder / 'out' / source / path.name
            spread, median_hz = pitch_spread(dry if dry.exists() else path)
            takes.append({'file': path.name, 'seconds': round(seconds, 2), 'small': verdict['small.en'],
                          'base': verdict['base.en'], 'heard': heard['small.en'], 'heard_base': heard['base.en'],
                          'pitch_spread': round(spread, 2), 'median_hz': round(median_hz),
                          'rate': round(len(expected) / seconds, 2)})
        if not takes:
            print(f'{clip}: no processed takes (run `tools/run_elevenlabs.sh process` first)')
            continue
        limit = float(job.get('limit_seconds', 7.0))
        good = [t for t in takes if t['small'] <= 1 and t['base'] <= 2 and t['seconds'] <= limit]
        fewest = min((t['small'] for t in good), default=0)
        good = [t for t in good if t['small'] == fewest]
        reason = ''
        if not good:
            good = sorted(takes, key=lambda t: (t['small'] + t['base'], t['seconds']))[:1]
            reason = 'no take passed every check; the fewest word errors. '
        slowest = min(t['rate'] for t in good)
        calm = [t for t in good if t['rate'] <= slowest * 1.08] or good
        best = min(calm, key=lambda t: t['pitch_spread'])
        for take in takes:
            take['passed'] = take in good and not reason
        reason += (f"{best['file']}: {best['seconds']} s (limit {limit} s), Whisper {best['small']}/{best['base']}, "
                   f"pitch spread {best['pitch_spread']} st (driest of {len(calm)} unhurried passing takes of "
                   f"{len(takes)})")
        entry = picks.setdefault(clip, {})
        entry['choice'] = best['file']
        entry['listening'] = reason
        report[clip] = {'line': job['line'], 'trigger': job.get('title', ''), 'speaker': job.get('speaker', ''),
                        'choice': best['file'], 'why': reason, 'takes': takes}
        print(f'{clip}: {reason}')
        for take in takes:
            print(f"    {take['file']} {take['seconds']} s small {take['small']} base {take['base']} spread "
                  f"{take['pitch_spread']} rate {take['rate']}  | {take['heard']}")
        temporary = picks_path.with_name('picks.yml.tmp')
        temporary.write_text(yaml.safe_dump(picks, sort_keys=False, width=120, allow_unicode=True))
        temporary.replace(picks_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    main()
