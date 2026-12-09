#!/usr/bin/env python3
"""Why the v2 install is 16-bit PCM: encode every mix as IMA ADPCM at 48 kHz (what --format adpcm would install),
decode it and measure the coding error against the mix (overall SNR, the SNR above 4 kHz where the sparkle is, and
the error's level in the quiet tail). Writes review/adpcm_check.txt.

    python3 -I level_generation/sounds/arcane_school_v2_20261208/adpcm_check.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402


def main():
    lines = []
    build = HERE.parents[2] / 'build'
    total_pcm = total_adpcm = 0
    for path in sorted((HERE / 'mix').glob('*.wav')):
        with tempfile.TemporaryDirectory(dir=build) as folder:
            coded = Path(folder) / 'a.wav'
            subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-c:a', 'adpcm_ima_wav', '-block_size', '1024',
                            str(coded)], check=True)
            total_adpcm += coded.stat().st_size
            decoded = al.read(coded)
        total_pcm += path.stat().st_size
        source = al.read(path)
        n = min(len(source), len(decoded))
        error = decoded[:n] - source[:n]
        snr = al.db(np.sqrt(np.mean(source[:n] ** 2))) - al.db(np.sqrt(np.mean(error ** 2)))
        high_s = al.highpass(source[:n], 4000, 4)
        high_e = al.highpass(error, 4000, 4)
        snr_high = al.db(np.sqrt(np.mean(high_s ** 2))) - al.db(np.sqrt(np.mean(high_e ** 2)))
        tail = slice(int(n * 0.75), n)
        tail_snr = al.db(np.sqrt(np.mean(source[tail] ** 2))) - al.db(np.sqrt(np.mean(error[tail] ** 2)))
        lines.append(f'{path.stem:<24} SNR {snr:5.1f} dB, above 4 kHz {snr_high:5.1f} dB, '
                     f'last quarter {tail_snr:5.1f} dB')
    lines.append(f'sizes: 16-bit PCM {total_pcm / 1e6:.2f} MB, IMA ADPCM {total_adpcm / 1e6:.2f} MB')
    (HERE / 'review').mkdir(exist_ok=True)
    (HERE / 'review' / 'adpcm_check.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
