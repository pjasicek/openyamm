"""Spectrograms and envelopes of the supplied recordings (review/supplied_spectra.png): wide, linear 0-6 kHz rows
(where a voice's harmonics and formants sit) over log rows to 16 kHz, a 50 ms RMS envelope under each, to check a
recording for a voice line and see where its energy and its tail are before it is trimmed.

python3 -I level_generation/sounds/advanced_classes_20261211/supplied_spectra.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from scipy.signal import spectrogram

HERE = Path(__file__).resolve().parent
WIDTH, LINEAR_H, LOG_H, ENVELOPE_H, LABEL = 900, 200, 90, 60, 16
SECONDS = 2.7


def rows(path):
    rate, samples = wavfile.read(path)
    samples = samples.astype(np.float64)
    if samples.ndim > 1:
        samples = samples.mean(axis=1)
    samples /= 32768.0
    freqs, times, power = spectrogram(samples, rate, nperseg=1024, noverlap=896)
    power = np.clip((10 * np.log10(power + 1e-12) + 100) / 80, 0, 1)
    width = max(1, int(WIDTH * min(1.0, len(samples) / rate / SECONDS)))
    columns = np.linspace(0, power.shape[1] - 1, width).astype(int)
    linear = np.searchsorted(freqs, np.linspace(0, 6000, LINEAR_H)).clip(0, len(freqs) - 1)
    logarithmic = np.searchsorted(freqs, np.geomspace(6000, min(16000, rate / 2), LOG_H)).clip(0, len(freqs) - 1)
    picture = np.vstack([power[logarithmic][::-1], power[linear][::-1]])[:, columns]
    window = int(rate * 0.05)
    rms = [np.sqrt(np.mean(samples[i:i + window] ** 2)) for i in range(0, len(samples), window)]
    return (picture * 255).astype(np.uint8), rms, len(samples) / rate


def main():
    files = sorted((HERE / 'supplied').glob('*.wav'))
    cell_h = LABEL + LOG_H + LINEAR_H + ENVELOPE_H
    sheet = Image.new('RGB', (WIDTH, cell_h * len(files)), (0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(files):
        y = index * cell_h
        picture, rms, seconds = rows(path)
        draw.text((4, y + 2), f'{path.name}  {seconds:.2f} s  (top: 6-16 kHz log; middle: 0-6 kHz linear; bottom: '
                  f'RMS 50 ms, {SECONDS} s wide)', fill=(255, 220, 120))
        sheet.paste(Image.fromarray(picture).convert('RGB'), (0, y + LABEL))
        base = y + LABEL + LOG_H + LINEAR_H + ENVELOPE_H
        peak = max(rms) or 1.0
        step = WIDTH * 0.05 / SECONDS
        for column, value in enumerate(rms):
            x = int(column * step)
            draw.line([(x, base), (x, base - int((ENVELOPE_H - 4) * value / peak))], fill=(120, 200, 255), width=3)
    (HERE / 'review').mkdir(exist_ok=True)
    sheet.save(HERE / 'review' / 'supplied_spectra.png')
    print(HERE / 'review' / 'supplied_spectra.png')


if __name__ == '__main__':
    main()
