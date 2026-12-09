#!/usr/bin/env python3
"""Lane L: level each picked music take to its loudness target and write `lanes/L/music/install.yml`.

    python3 lanes/L/tools/level_music.py              # every music job with a pick in music/picks.yml
    python3 lanes/L/tools/level_music.py kr_music_rind

Run after `tools/run_elevenlabs.sh process lanes/L/music/jobs.yml` (and after a `choice:` set by hand in picks.yml).
The tool levels a loop by RMS (`loop_rms_db`); the targets are integrated loudness (lanes/L.md 6.5: outdoor -21.4
LUFS, dungeons -16.8, a fight -16.0; the job's `target_lufs`), so this measures the picked master with ffmpeg's
EBU R128 meter, applies the gain, keeps the true peak at -1 dBTP or under (a shortfall is reported, never clipped),
encodes the engine's 320 kbit/s MP3 as `out/<id>/<id>_levelled.mp3` (a later `process` does not overwrite it), and
measures the MP3 again. The loop's seam is checked on the levelled master: the level of the last and first quarter
second, the sample step across the wrap against the track's own steps, and the last 3 s against the median 3 s (a
fade-out shows as a drop). Writes `music/levels.log` and `music/install.yml` (`music:` rows of track and file, read
by lane W's build like Hesper's `hh_*/install.yml`).
"""
import argparse
import re
import subprocess
import sys

import numpy as np
import yaml

from common import LANE_DIR, dump_yaml

MUSIC = LANE_DIR / 'music'
RATE = 48000
PEAK_LIMIT = -1.0


def measure(path):
    """(integrated LUFS, true peak dBTP) of a file."""
    report = subprocess.run(['ffmpeg', '-nostats', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                            capture_output=True, text=True, check=True).stderr
    summary = report[report.rindex('Summary:'):]
    lufs = float(re.search(r'I:\s+(-?[\d.]+) LUFS', summary).group(1))
    peak = re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', summary).group(1)
    return lufs, float('-inf') if peak == '-inf' else float(peak)


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '2', '-ar', str(RATE), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').reshape(-1, 2)


def level_db(block):
    return float(20 * np.log10(max(float(np.sqrt(np.mean(block ** 2))), 1e-12)))


def seam(audio):
    quarter, window = RATE // 4, 3 * RATE
    steps = np.abs(np.diff(audio, axis=0)).max(axis=1)
    windows = [level_db(audio[i:i + window]) for i in range(0, len(audio) - window + 1, window)]
    return {'head_db': round(level_db(audio[:quarter]), 1), 'tail_db': round(level_db(audio[-quarter:]), 1),
            'wrap_step': round(float(np.abs(audio[0] - audio[-1]).max()), 4),
            'step_p99': round(float(np.percentile(steps, 99)), 4),
            'last3s_vs_median_db': round(float(windows[-1] - np.median(windows)), 1),
            'seconds': round(len(audio) / RATE, 2)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('ids', nargs='*')
    args = parser.parse_args()
    jobs = yaml.safe_load((MUSIC / 'jobs.yml').read_text())['jobs']
    picks = yaml.safe_load((MUSIC / 'picks.yml').read_text()) if (MUSIC / 'picks.yml').exists() else {}
    install_path = MUSIC / 'install.yml'
    install = yaml.safe_load(install_path.read_text()) if install_path.exists() else {'music': []}
    rows = {row['track']: row for row in install.get('music', [])}
    log, problems = [], []
    for job in jobs:
        if job['kind'] != 'music' or (args.ids and job['id'] not in args.ids):
            continue
        pick = (picks.get(job['id']) or {}).get('picked')
        if not pick:
            log.append(f"{job['id']}: no pick yet (run the tool's process first)")
            continue
        out = MUSIC / 'out' / job['id']
        source = out / pick
        before, before_peak = measure(source)
        gain = job['target_lufs'] - before
        if before_peak + gain > PEAK_LIMIT:
            short = before_peak + gain - PEAK_LIMIT
            gain -= short
            problems.append(f"{job['id']}: {short:.1f} dB short of {job['target_lufs']} LUFS (true peak)")
        master = out / f"{job['id']}_levelled.flac"
        mp3 = out / f"{job['id']}_levelled.mp3"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-af', f'volume={gain:.2f}dB',
                        '-sample_fmt', 's16', str(master)], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(master), '-codec:a', 'libmp3lame', '-b:a', '320k',
                        str(mp3)], check=True)
        after, after_peak = measure(mp3)
        loop = seam(decode(master))
        if abs(loop['tail_db'] - loop['head_db']) > 3 or loop['last3s_vs_median_db'] < -4 \
                or loop['wrap_step'] > 2 * loop['step_p99']:
            problems.append(f"{job['id']}: the seam needs a listen ({loop})")
        log.append(f"{job['id']} ({job['track']}): {pick}, {before:.1f} LUFS, gain {gain:+.2f} dB -> MP3 "
                   f"{after:.1f} LUFS (target {job['target_lufs']}), true peak {after_peak:.1f} dBTP; loop {loop}")
        rows[job['track']] = {'track': job['track'], 'file': str(mp3.relative_to(MUSIC)), 'name': job['id'],
                              'lufs': round(after, 1)}
    install = {'music': [rows[track] for track in sorted(rows)]}
    dump_yaml(install_path, install, '# Written by lanes/L/tools/level_music.py; lane W\'s build reads the music '
              'rows.\n')
    (MUSIC / 'levels.log').write_text('\n'.join(log + problems) + '\n')
    print('\n'.join(log))
    for line in problems:
        print('CHECK:', line)
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
