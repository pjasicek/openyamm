#!/usr/bin/env python3
"""The review page of the Arcane v2 sounds: review/compare.html, self-contained in review/ (the audio copied to
review/audio/): per installed sound the old one as the game played it beside the new one, what the new one is made
of, the measurements of both, and the engine's strongest spell sounds for reference. Also runs the tool's own takes
page (review/index.html, every ElevenLabs take with its prompt; choose a layer's take with `choice:` there).

    python3 -I level_generation/sounds/arcane_school_v2_20261208/review_page.py
"""
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402
import mix  # noqa: E402
from install import NAMES  # noqa: E402
from measure import REFERENCES  # noqa: E402

REPO = HERE.parents[2]
REVIEW = HERE / 'review'
AUDIO = REVIEW / 'audio'
IDS = {name: 47001 + index for index, name in enumerate(NAMES)}
# Mixes the user rejected after listening, kept in rejected/ and shown as a third column: name -> (file, why).
REJECTED = {'arcane_mana_storm': ('arcane_mana_storm_v2.wav', 'rejected v2 (the user, 2026-12-08: "bells and chimes '
                                                                 'and idk what"; replaced by the aggressive v3)')}
OLD_FOR = {'arcane_arrow_cast': '35magicarrow01', 'arcane_arrow_impact': '35magicarrow03'}
STYLE = """
:root { --bg: #f6f5f2; --card: #fff; --ink: #1d1d1b; --muted: #6b6a66; --line: #e2e0da; --new: #5b3fa8;
  --old: #8a8780; }
@media (prefers-color-scheme: dark) { :root { --bg: #161615; --card: #20201e; --ink: #ecebe6; --muted: #a09e97;
  --line: #34332f; --new: #b9a2f5; --old: #8d8a83; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.45 system-ui, sans-serif; }
main { max-width: 1120px; margin: 0 auto; padding: 24px 16px 64px; }
h1 { font-size: 22px; margin: 0 0 6px; } h2 { font-size: 17px; margin: 30px 0 8px; }
p { margin: 6px 0; } .muted { color: var(--muted); font-size: 13px; }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px;
  margin: 10px 0; }
.card header { display: flex; flex-wrap: wrap; gap: 10px; align-items: baseline; }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 8px; }
.pair.three { grid-template-columns: 1fr 1fr 1fr; }
.side.rejected { border-style: dotted; opacity: 0.85; }
@media (max-width: 700px) { .pair, .pair.three { grid-template-columns: 1fr; } }
.side { border: 1px solid var(--line); border-radius: 6px; padding: 6px 8px; min-width: 0; }
.side.new { border-color: var(--new); box-shadow: inset 3px 0 0 var(--new); }
.side.old { border-style: dashed; }
.side h4 { margin: 0 0 4px; font-size: 13px; } .side.new h4 { color: var(--new); } .side.old h4 { color: var(--old); }
.meta { font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
audio { width: 100%; height: 34px; }
code { font-size: 13px; }
table { border-collapse: collapse; width: 100%; font-size: 13px; font-variant-numeric: tabular-nums; }
th, td { text-align: left; padding: 4px 6px; border-bottom: 1px solid var(--line); }
.refs { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 8px; }
"""


def metric_line(m):
    if not m:
        return ''
    b = m['bands']
    return (f"{m['seconds']:.2f} s, {m['channels']} ch &middot; loudness (max 400 ms) {m['lufs_max_m']} LUFS &middot; "
            f"crest {m['crest_db']} dB &middot; below 200 Hz {m['low_share']:.2f}, 200-800 {b['lowmid']:.2f}, "
            f"0.8-3k {b['mid']:.2f}, 3-8k {b['presence']:.2f}, above 8k {b['high'] + b['air']:.3f} &middot; "
            f"tonal {m['tonality']:.2f} (chime, 1-8 kHz: {m['chime']:.2f}) &middot; attack {m['attack_ms']} ms "
            f"&middot; tail {m['tail_s']} s &middot; width {m['width']:.2f}")


def copy_audio():
    for folder in ('new', 'old', 'refs', 'rejected'):
        (AUDIO / folder).mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        shutil.copyfile(HERE / 'mix' / f'{name}.wav', AUDIO / 'new' / f'{name}.wav')
    for path in (HERE / 'rejected').glob('*.wav'):
        shutil.copyfile(path, AUDIO / 'rejected' / path.name)
    for path in (HERE / 'old_installed').glob('*.wav'):
        shutil.copyfile(path, AUDIO / 'old' / path.name)
    for label, file in REFERENCES.items():
        target = AUDIO / 'refs' / file.replace(' ', '_')
        if not target.exists():
            # The engine's files are IMA ADPCM, which browsers do not play: decoded to 16-bit PCM.
            subprocess.run(['ffmpeg', '-v', 'error', '-i', str(REPO / 'assets_dev/engine/audio' / file),
                            '-c:a', 'pcm_s16le', str(target)], check=True)


def main():
    copy_audio()
    metrics = json.loads((REVIEW / 'metrics.json').read_text())
    report = json.loads((HERE / 'mix' / 'report.json').read_text())
    moments = report['_moments']
    cards = []
    for name in NAMES:
        recipe = mix.RECIPES[name]
        old_name = OLD_FOR.get(name, name)
        old_label = ('before: Magic Arrow played the engine\'s ' + old_name if name in OLD_FOR
                     else 'before (v1, as the game played it: 22 050 Hz mono ADPCM)')
        old_metrics = metrics['old'].get(name) or next(
            (m for label, m in metrics['references'].items() if m['file'].startswith(old_name)), None)
        info = report.get(name, {})
        loop = ' loop' if name == 'time_stop_loop' else ''
        extra = ''
        if name == 'time_stop_cast':
            extra = f"<p><strong>Sync:</strong> the creation's impact at {moments['time_stop_cast_impact_s']} s.</p>"
        if name == 'time_stop_end':
            extra = f"<p><strong>Sync:</strong> the shatter at {moments['time_stop_end_shatter_s']} s.</p>"
        takes = ', '.join(sorted(set(info.get('takes', []))))
        rejected = ''
        if name in REJECTED:
            file, why = REJECTED[name]
            measured = al.measure(al.read(HERE / 'rejected' / file))
            rejected = (f'<div class="side rejected"><h4>{html.escape(why)}</h4><audio controls preload="none" '
                        f'src="audio/rejected/{file}"></audio><div class="meta">{metric_line(measured)}</div></div>')
        cards.append(
            f'<section class="card"><header><strong>{html.escape(name)}</strong><code>{IDS[name]}</code></header>'
            f'<p>{html.escape(" ".join(recipe.__doc__.split()))}</p>{extra}'
            f'<p class="muted">ElevenLabs takes: {html.escape(takes)} &middot; master: '
            f'{html.escape(json.dumps({k: v for k, v in info.items() if k not in ("takes", "recipe")}))}</p>'
            f'<div class="pair{" three" if rejected else ""}">'
            f'<div class="side old"><h4>{html.escape(old_label)}</h4><audio controls preload="none"{loop} '
            f'src="audio/old/{old_name}.wav"></audio><div class="meta">{metric_line(old_metrics)}</div></div>'
            f'<div class="side new"><h4>new (v2, installed: 48 kHz stereo 16-bit PCM)</h4><audio controls '
            f'preload="none"{loop} src="audio/new/{name}.wav"></audio>'
            f'<div class="meta">{metric_line(metrics["new"].get(name))}</div></div>{rejected}</div></section>')
    refs = []
    for label, m in metrics['references'].items():
        refs.append(f'<div class="side"><h4>{html.escape(label)}</h4><audio controls preload="none" '
                    f'src="audio/refs/{m["file"].replace(" ", "_")}"></audio><div class="meta">{metric_line(m)}</div>'
                    '</div>')
    ledger = json.loads((HERE / 'ledger.json').read_text())
    spent = sum(r.get('credits') or 0 for r in ledger['requests'])
    estimate = sum(r.get('estimate') or 0 for r in ledger['requests'])
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>Arcane sounds v2: old and new</title><style>{STYLE}</style></head><body><main>'
            '<h1>Arcane school sounds, v2: old and new</h1>'
            '<p>Every Arcane sound redone after the first play ("thin", "no substance", "should be ARCANE"). Each new '
            'sound is ElevenLabs takes layered with synthesis (sub drops, a glass and bowed-metal tonal core on one '
            'chord, D Lydian: D A E G# C#, sparkling glass grains, one shared hall) and mastered to a loudness at or '
            'above the engine\'s strongest spells. The old file is what the game played (22 050 Hz mono ADPCM); the '
            'new one is installed as 48 kHz stereo 16-bit PCM.</p>'
            '<p class="muted">Loudness is the loudest 400 ms as played (BS.1770, LUFS; a mono file counts on both '
            'speakers). Shares are of the energy. Tonal: the share of 150-6000 Hz energy in spectral peaks (noise near '
            '0, ringing tones near 1; "chime" the same at 1-8 kHz, where bells and chimes sit). Attack: ms from 30 dB '
            'under the loudest to 3 dB under it. To swap a layer\'s take, open the <a href="index.html">takes page</a>, write '
            '<code>choice: vN.wav</code> under the job in <code>picks.yml</code>, then run <code>mix.py</code> and '
            f'<code>install.py</code>. ElevenLabs: {spent} credits charged ({estimate} at the docs rate, the cap '
            'was 12 000).</p>'
            '<h2>The engine\'s strongest spells (reference)</h2><div class="refs">' + ''.join(refs) + '</div>'
            '<h2>The Arcane sounds</h2>' + '\n'.join(cards) + '</main></body></html>\n')
    (REVIEW / 'compare.html').write_text(page)
    subprocess.run([str(REPO / 'tools/run_elevenlabs.sh'), 'review', str(HERE / 'jobs.yml')], check=True)
    print(REVIEW / 'compare.html')


if __name__ == '__main__':
    main()
