#!/usr/bin/env python3
"""Lane VO: read every take of every Lantern line and pick one (writes `choice` and `listening` into picks.yml).

    level_generation/sounds/xeen_20261120/work/venv/bin/python pick.py [clip ...]

Per take (out/<clip>/vN.wav, the treated clip the game plays; pitch from out/<clip>_take/vN.wav, the dry take):
- the words: faster-whisper small.en at most one word off and base.en two (stricter rules fail on the world's
  names: "Kriegan", "Wardhart"), the takes with the fewest small.en errors first, names read leniently;
- the length: at most 7.0 s (the Lantern's limit; the Web of Worlds greeting 6.0 s);
- the delivery: dry and unhurried. The pitch spread (standard deviation of F0 in semitones over voiced frames) is the
  proxy for acting: the take with the least wins, among the takes no more than 8 % faster than the slowest.
The result goes to out/takes.json as well (the review page reads it).
"""
import json
import math
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import yaml
from scipy.io import wavfile
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
NAMES = {'kreegan', 'kreegfall', 'vharakesh', 'hesper', 'ssekh', 'mraal', 'xith', 'hornholt', 'ashjaw', 'ashgate',
         'glassfall', 'pylorus', 'hellwyrm', 'hellforge', 'forgemaster', 'vharg', 'vreth', 'hierarch', 'swollen',
         'gullet', 'brimstone', 'harvester', 'armoury', 'reliquary', 'huntmaster', 'kennelmaster'}
NUMERALS = {'i': 'one', 'ii': 'two', 'iii': 'three'}
LIMIT = 7.0
LIMITS = {'hh_lantern_wake': 6.0}


def words(text, numerals=False):
    text = text.lower().replace("'s", 's').replace('-', ' ').replace('colour', 'color').replace('armoury', 'armory')
    result = re.sub(r"[^a-z0-9 ]+", ' ', text).split()
    if numerals:
        result = [NUMERALS.get(w, w) for w in result]
    return [{'1': 'one', '2': 'two', '3': 'three'}.get(w, w) for w in result]


def errors(expected, heard):
    if ''.join(expected) == ''.join(heard):
        return 0            # the same letters, split differently ("Wardhart" for "Ward Heart")
    matcher = SequenceMatcher(a=expected, b=heard, autojunk=False)
    count = 0
    for op, a0, a1, b0, b1 in matcher.get_opcodes():
        if op == 'equal':
            continue
        span = expected[a0:a1]
        if op == 'replace' and ''.join(span) == ''.join(heard[b0:b1]):
            continue        # the same letters, split differently ("Wardhart" for "Ward Heart")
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
    values = values[np.abs(values - median) < 7]          # octave errors out
    return float(np.std(values)), float(100 * 2 ** (median / 12))


def main():
    from faster_whisper import WhisperModel
    jobs = yaml.safe_load((HERE / 'jobs.yml').read_text())['jobs']
    lines = [j for j in jobs if j['kind'] == 'derived']
    only = set(sys.argv[1:])
    models = {name: WhisperModel(name, device='cpu', compute_type='int8', cpu_threads=8)
              for name in ('small.en', 'base.en')}
    picks_path = HERE / 'picks.yml'
    picks = yaml.safe_load(picks_path.read_text()) or {}
    report_path = HERE / 'out/takes.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    for job in lines:
        clip = job['id']
        if only and clip not in only:
            continue
        expected = words(job['line'], numerals=True)
        takes = []
        for path in sorted((HERE / 'out' / clip).glob('v[0-9]*.wav')):
            audio, rate = load(path)
            seconds = len(audio) / 16000
            heard = {}
            verdict = {}
            for name, model in models.items():
                segments, _ = model.transcribe(audio, language='en', beam_size=5)
                heard[name] = ' '.join(s.text.strip() for s in segments)
                verdict[name] = errors(expected, words(heard[name], numerals=True))
            spread, median_hz = pitch_spread(HERE / 'out' / (clip + '_take') / path.name)
            takes.append({'file': path.name, 'seconds': round(seconds, 2), 'small': verdict['small.en'],
                          'base': verdict['base.en'], 'heard': heard['small.en'], 'heard_base': heard['base.en'], 'pitch_spread': round(spread, 2),
                          'median_hz': round(median_hz), 'rate': round(len(expected) / seconds, 2)})
        limit = LIMITS.get(clip, LIMIT)
        # The recogniser mishears the world's words (Kriegan, Wardhart): one word off on small.en, two on base.en.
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
        reason += (f"{best['file']}: {best['seconds']} s, Whisper {best['small']}/{best['base']}, pitch spread "
                   f"{best['pitch_spread']} st (driest of {len(calm)} unhurried passing takes of {len(takes)})")
        entry = picks.setdefault(clip, {})
        entry['choice'] = best['file']
        entry['listening'] = reason
        report[clip] = {'line': job['line'], 'trigger': job.get('title', ''), 'choice': best['file'], 'why': reason,
                        'takes': takes}
        print(f'{clip}: {reason}')
        for take in takes:
            print(f"    {take['file']} {take['seconds']} s small {take['small']} base {take['base']} spread "
                  f"{take['pitch_spread']} rate {take['rate']}  | {take['heard']} || {take['heard_base']}")
        picks_path.write_text(yaml.safe_dump(picks, sort_keys=False, width=120, allow_unicode=True))
        report_path.write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    main()
