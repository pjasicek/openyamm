"""A contact sheet of every take's spectrogram and envelope (review/spectra.png), to check the takes by eye beside the
listening: length, attack, tail, where the energy sits.

python3 -I level_generation/sounds/summoner_20261211/spectra.py
"""
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw
from scipy.io import wavfile
from scipy.signal import spectrogram

HERE = Path(__file__).resolve().parent
CELL_W, CELL_H, LABEL = 300, 120, 14


def cell(path, seconds_span):
    rate, samples = wavfile.read(path)
    samples = samples.astype(np.float64)
    if samples.ndim > 1:
        samples = samples.mean(axis=1)
    samples /= 32768.0
    freqs, times, power = spectrogram(samples, rate, nperseg=1024, noverlap=768)
    keep = freqs <= 16000
    power = 10 * np.log10(power[keep] + 1e-12)
    power = np.clip((power + 100) / 80, 0, 1)
    # Log frequency rows: 40 Hz .. 16 kHz.
    rows = np.geomspace(40, 16000, CELL_H)
    index = np.searchsorted(freqs[keep], rows).clip(0, power.shape[0] - 1)
    image = power[index][::-1]
    width = max(1, int(CELL_W * min(1.0, times[-1] / seconds_span)))
    columns = np.linspace(0, image.shape[1] - 1, width).astype(int)
    picture = (image[:, columns] * 255).astype(np.uint8)
    out = Image.new("RGB", (CELL_W, CELL_H + LABEL), (20, 20, 20))
    out.paste(Image.fromarray(picture).convert("RGB"), (0, LABEL))
    return out, len(samples) / rate


def main():
    picks = yaml.safe_load((HERE / "picks.yml").read_text())
    jobs = list(picks)
    columns = max(len(picks[job]["variants"]) for job in jobs)
    sheet = Image.new("RGB", (CELL_W * columns + 160, (CELL_H + LABEL) * len(jobs)), (0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    for row, job in enumerate(jobs):
        y = row * (CELL_H + LABEL)
        draw.text((4, y + 4), job, fill=(255, 255, 255))
        for column, variant in enumerate(picks[job]["variants"]):
            picture, seconds = cell(HERE / "out" / job / variant["file"], 2.6)
            label = f"{variant['file']} {seconds:.2f}s score {variant['score']}"
            if variant["file"] == picks[job]["picked"]:
                label += "  PICK"
            ImageDraw.Draw(picture).text((2, 1), label, fill=(255, 220, 120))
            sheet.paste(picture, (160 + column * CELL_W, y))
    (HERE / "review").mkdir(exist_ok=True)
    sheet.save(HERE / "review" / "spectra.png")
    print(HERE / "review" / "spectra.png")


if __name__ == "__main__":
    main()
