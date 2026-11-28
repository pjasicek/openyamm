#!/usr/bin/env python3
"""Lane MU (Hesper, DECISIONS H-101): three of the old Hesper's Eleven Music loops (design/kreegan_world/audio, made
2026-10-23/24 by that project's jobs.yml, picks.yml and ledger.json) as Hesper tracks 93012-93014. No new generation:
each picked master (already folded into a seamless loop with an equal-power crossfade by tools/audio/elevenlabs_gen.py)
is copied here under its old take name (v1.flac or v2.flac), levelled to V-AU's integrated loudness (outdoor -21.4 LUFS, dungeons -16.8; lanes/V-AU.md),
kept as <name>.flac and encoded as the engine's 320 kbit/s LAME MP3 (gapless header, as encode_mp3 in
elevenlabs_gen.py). Writes install.yml (read by build.py's hh_*/install.yml glob) and levels.log (loudness, peaks and
the loop seam).

    python3 level_generation/sounds/hh_h101/make.py
"""
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OLD = REPO / 'design/kreegan_world/audio/out'
RATE = 48000

# name, track, old pick, target LUFS, what plays it
TRACKS = [
    ('hes_music_crown', 93012, 'v1', -21.4, 'Kreegfall and Vharakesh (old 108, "The Crown")'),
    ('hes_music_kreegan', 93013, 'v2', -16.8, 'D04 Spawning Pits and D06 The Gullet (old 104, "Kreegan")'),
    ('hes_music_crownspire', 93014, 'v1', -16.8, 'D12 The Forsaken Palace (old 107, "Crownspire")'),
]


def loudness(path):
    report = subprocess.run(['ffmpeg', '-nostats', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                            capture_output=True, text=True, check=True).stderr
    summary = report[report.rindex('Summary:'):]
    integrated = float(re.search(r'I:\s+(-?[\d.]+) LUFS', summary).group(1))
    peak = float(re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', summary).group(1))
    return integrated, peak


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '2', '-ar', str(RATE), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').reshape(-1, 2)


def db(value):
    return 20 * np.log10(max(float(value), 1e-12))


def seam(audio):
    """The loop wrap: last vs first quarter-second level, the sample step across the wrap against the track's typical
    step (99th percentile), and the last 3 s against the median 3 s level (a fade-out would show as a drop)."""
    quarter = RATE // 4
    head = db(np.sqrt(np.mean(audio[:quarter] ** 2)))
    tail = db(np.sqrt(np.mean(audio[-quarter:] ** 2)))
    steps = np.abs(np.diff(audio, axis=0)).max(axis=1)
    wrap = float(np.abs(audio[0] - audio[-1]).max())
    window = 3 * RATE
    levels = [db(np.sqrt(np.mean(audio[i:i + window] ** 2))) for i in range(0, len(audio) - window + 1, window)]
    # Adjacent quarter-second levels across the wrap against every adjacent pair in the track (a seam jump would sit
    # above the track's own rhythm, the 95th percentile).
    quarters = [db(np.sqrt(np.mean(audio[i:i + quarter] ** 2))) for i in range(0, len(audio) - quarter + 1, quarter)]
    jumps = np.abs(np.diff(quarters))
    return {'quarter_jump_p95_db': round(float(np.percentile(jumps, 95)), 2), 'head_db': round(float(head), 1), 'tail_db': round(float(tail), 1), 'head_tail_diff_db': round(float(tail - head), 2),
            'wrap_step': round(wrap, 4), 'step_p99': round(float(np.percentile(steps, 99)), 4),
            'last3s_vs_median_db': round(float(levels[-1] - np.median(levels)), 1),
            'seconds': round(len(audio) / RATE, 3)}


def main():
    manifest = {'music': []}
    log = ['Integrated loudness (ffmpeg ebur128), lane MU (H-101); masters from design/kreegan_world/audio/out']
    provenance = []
    for name, track, pick, target, use in TRACKS:
        source = OLD / name / f'{name}.flac'
        if source.read_bytes() != (OLD / name / f'{pick}.flac').read_bytes():
            raise SystemExit(f'{source} is not the picked {pick}.flac')
        out = HERE / 'out' / name
        out.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, out / f'{pick}.flac')
        shutil.copyfile(OLD / name / 'prompt.txt', out / 'prompt.txt')
        before, before_peak = loudness(source)
        gain = round(target - before, 2)
        master = out / f'{name}.flac'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-af', f'volume={gain}dB',
                        '-sample_fmt', 's16', str(master)], check=True)
        mp3 = out / f'{name}.mp3'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(master), '-codec:a', 'libmp3lame', '-b:a', '320k',
                        str(mp3)], check=True)
        after, after_peak = loudness(mp3)
        flac_audio, mp3_audio = decode(master), decode(mp3)
        loop = seam(flac_audio)
        log.append(f'{name}.mp3 ({track})  I: {after:.1f} LUFS  (master {before:.1f}, gain {gain:+.2f} dB; '
                   f'true peak {before_peak:.1f} -> {after_peak:.1f} dBFS)')
        log.append(f'    loop {loop}; mp3 decodes {len(mp3_audio)} samples, master {len(flac_audio)}')
        manifest['music'].append({'track': track, 'file': f'out/{name}/{name}.mp3'})
        provenance.append({'track': track, 'name': name, 'use': use, 'source': str(source.relative_to(REPO)),
                           'pick': f'{pick}.flac', 'gain_db': gain, 'lufs': round(after, 1)})
    (HERE / 'install.yml').write_text('# Written by make.py (lane MU, H-101); edit there.\n'
                                      + yaml.safe_dump(manifest, sort_keys=False))
    (HERE / 'provenance.yml').write_text(
        '# Written by make.py (lane MU, H-101). Eleven Music (music_v2_5, instrumental) takes made for the old Hesper\n'
        '# (design/kreegan_world/AUDIO.md "Music"; its jobs.yml, picks.yml and ledger.json, batches of 2026-10-23/24),\n'
        '# under the user\'s 2026-10-23 decision to make Hesper music with Eleven Music (the terms\' "Music Library"\n'
        '# clause, tools/audio/README.md). No new spend. Chosen for these maps by the user on 2026-11-27 (H-101).\n'
        + yaml.safe_dump({'tracks': provenance}, sort_keys=False, width=120))
    (HERE / 'levels.log').write_text('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main()
