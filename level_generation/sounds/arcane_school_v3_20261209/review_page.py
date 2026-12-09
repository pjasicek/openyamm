#!/usr/bin/env python3
"""The review page of the Arcane v3 offensive sounds: review/index.html, self-contained in review/ (the audio copied
to review/audio/, relative links). Per sound: the installed v3 mix, the alternative mixes (the same recipe on other
takes), the v2 file as the game played it, what each layer is, the measurements, and every ElevenLabs take of the
sound's jobs with its prompt (collapsed). Then the volley preview (seven missiles, v2 and v3) and the channel loop.

    python3 -I level_generation/sounds/arcane_school_v3_20261209/review_page.py
"""
import html
import json
import shutil
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402
import mix  # noqa: E402
import moments  # noqa: E402
import time_stop  # noqa: E402

REPO = HERE.parents[2]
REVIEW = HERE / 'review'
AUDIO = REVIEW / 'audio'
IDS = {'arcane_arrow_cast': 47020, 'arcane_arrow_impact': 47021, 'arcane_missiles_charge': 47006,
       'arcane_missile_launch': 47007, 'arcane_missile_impact': 47008, 'arcane_power_draw': 47011}
ORDER = ['arcane_arrow_cast', 'arcane_arrow_impact', 'arcane_missile_launch', 'arcane_missile_impact',
         'arcane_missiles_charge', 'arcane_power_draw']
WHEN = {
    'arcane_arrow_cast': 'Magic Arrow leaves the hand (spells.txt sound column; the projectile\'s release sound).',
    'arcane_arrow_impact': 'Magic Arrow strikes (the projectile\'s impact: the spell\'s sound id + 1).',
    'arcane_missile_launch': 'Each missile leaves: the first at the cast, then one every 0.4 / 0.35 / 0.3 s '
                             '(Expert / Master / Grandmaster), up to 7; a solo hero\'s channel repeats it as long as '
                             'it is held.',
    'arcane_missile_impact': 'Each missile strikes (the spell\'s sound id + 1).',
    'arcane_missiles_charge': 'Not played by the engine today (no code or table refers to 47006). Made as a quick '
                              'charge-up for the main session to wire if wanted (before the first missile, or at a '
                              'channel\'s start).',
    'arcane_power_draw': 'Played once at the cast (not positional): the magic is torn out at once, the thread flies '
                         'back in 0.45-1.3 s; the absorbing whump lands at 1.12 s.',
}
GROUPS = {'arcane_arrow_cast': 'Magic Arrow cast', 'arcane_arrow_impact': 'Magic Arrow impact',
          'arcane_missile_launch': 'Arcane Missiles launch', 'arcane_missile_impact': 'Arcane Missiles impact',
          'arcane_missiles_charge': 'Arcane Missiles charge', 'arcane_power_draw': 'Power Draw'}
STYLE = """
:root { --bg: #f6f5f2; --card: #fff; --ink: #1d1d1b; --muted: #6b6a66; --line: #e2e0da; --new: #5b3fa8;
  --old: #8a8780; }
@media (prefers-color-scheme: dark) { :root { --bg: #161615; --card: #20201e; --ink: #ecebe6; --muted: #a09e97;
  --line: #34332f; --new: #b9a2f5; --old: #8d8a83; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.45 system-ui, sans-serif; }
main { max-width: 1180px; margin: 0 auto; padding: 24px 16px 64px; }
h1 { font-size: 22px; margin: 0 0 6px; } h2 { font-size: 17px; margin: 30px 0 8px; }
p { margin: 6px 0; } .muted { color: var(--muted); font-size: 13px; }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px;
  margin: 12px 0; }
.card header { display: flex; flex-wrap: wrap; gap: 10px; align-items: baseline; }
.row { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; margin-top: 8px; }
.side { border: 1px solid var(--line); border-radius: 6px; padding: 6px 8px; min-width: 0; }
.side.new { border-color: var(--new); box-shadow: inset 3px 0 0 var(--new); }
.side.old { border-style: dashed; }
.side h4 { margin: 0 0 4px; font-size: 13px; } .side.new h4 { color: var(--new); } .side.old h4 { color: var(--old); }
.meta { font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
audio { width: 100%; height: 34px; }
details { margin-top: 8px; } summary { cursor: pointer; font-size: 13px; color: var(--muted); }
.takes { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 8px; margin-top: 6px; }
.used { border-color: var(--new); }
code { font-size: 13px; }
"""


def metric_line(m):
    if not m:
        return ''
    b = m['bands']
    return (f"{m['seconds']:.2f} s &middot; loudness {m['lufs_max_m']} LUFS (max 400 ms) &middot; crest "
            f"{m['crest_db']} dB &middot; below 200 Hz {m['low_share']:.2f}, 200-800 {b['lowmid']:.2f}, 0.8-3k "
            f"{b['mid']:.2f}, 3-8k {b['presence']:.2f}, above 8k {b['high'] + b['air']:.2f} &middot; tonal "
            f"{m['tonality']:.2f}, chime {m['chime']:.2f} &middot; noisiness {m['flatness']:.2f} &middot; attack "
            f"{m['attack_ms']} ms &middot; tail {m['tail_s']} s")


def copy(source, folder):
    target = AUDIO / folder / source.name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    return f'audio/{folder}/{source.name}'


def player(src, loop=False):
    return f'<audio controls preload="none"{" loop" if loop else ""} src="{html.escape(src)}"></audio>'


def doc(function):
    return ' '.join((function.__doc__ or '').split())


def time_stop_card(metrics, report, jobs):
    """Time Stop's cast (47015): the new one beside v2's, the alternatives, the sync moment measured in each file,
    the loop it hands over to (unchanged), and the takes."""
    name = 'time_stop_cast'
    info = report.get(name, {})
    used = set(info.get('takes', []))

    def moment_line(path):
        m = moments.moments(al.read(path))
        return (f"impact onset {m['onset_s']:.3f} s, sharpest rise ends {m['rise_end_s']:.3f} s, loudest 5 ms at "
                f"{m['loudest_5ms_s']:.3f} s")

    new = HERE / 'mix' / f'{name}.wav'
    sides = [f'<div class="side new"><h4>v3, installed (impact at 0.12 s)</h4>'
             f'{player(copy(new, "v3"))}<div class="meta">{moment_line(new)}'
             f'<br>takes: {html.escape(", ".join(info.get("takes", [])))}<br>'
             f'{metric_line(metrics["new"].get(name))}</div></div>']
    for label in time_stop.ALTERNATES:
        stem = f'{name}__{label}'
        path = HERE / 'mix' / 'alt' / f'{stem}.wav'
        alt_info = report.get(stem, {})
        sides.append(f'<div class="side"><h4>v3 alternative "{html.escape(label)}"</h4>{player(copy(path, "alt"))}'
                     f'<div class="meta">{moment_line(path)}<br>takes: '
                     f'{html.escape(", ".join(alt_info.get("takes", [])))}<br>'
                     f'{metric_line(metrics["alt"].get(stem))}</div></div>')
    old = HERE / 'old_installed' / f'{name}.wav'
    sides.append(f'<div class="side old"><h4>v2 (a 1.1 s rising swell first; impact at 1.10 s)</h4>'
                 f'{player(copy(old, "v2"))}<div class="meta">{moment_line(old)}<br>'
                 f'{metric_line(metrics["old"].get(name))}</div></div>')
    loop_src = copy(REPO / 'assets_dev/engine/audio/time_stop_loop.wav', 'v2')
    loop_metrics = next((m for label, m in metrics['references'].items() if m['file'] == 'time_stop_loop.wav'), None)
    takes = []
    for job in jobs:
        if job.get('group') != 'Time Stop cast':
            continue
        for path in sorted((HERE / 'out' / job['id']).glob('v[0-9].wav')):
            key = f"{job['id']}/{path.name}"
            takes.append(f'<div class="side{" used" if key in used else ""}"><h4>{html.escape(key)}'
                         f'{" (in the installed mix)" if key in used else ""}</h4>'
                         f'{player(copy(path, "takes/" + job["id"]))}'
                         f'<div class="meta">{html.escape(" ".join(job["prompt"].split()))}</div></div>')
    return (
        '<section class="card"><header><strong>time_stop_cast</strong><code>47015</code></header>'
        '<p class="muted">When: at the cast; the screen\'s flash, sigil and colour drain land 0.12 s later '
        '(TimeStopCastImpactSeconds). The loop (47016) starts on the same frame and plays under it.</p>'
        f'<p>{html.escape(doc(time_stop.time_stop_cast))}</p><div class="row">{"".join(sides)}</div>'
        '<div class="row"><div class="side"><h4>time_stop_loop (47016), unchanged: under the held stop</h4>'
        f'{player(loop_src, loop=True)}<div class="meta">A deep D/A drone, a faint held A/E glass tone, sparse '
        'suspended grains, a muffled pulse twice per loop: the stillness the new cast\'s tail hands over to (its low '
        f'D/A hum and held D/A tone are on the same notes). {metric_line(loop_metrics)}</div></div></div>'
        f'<details><summary>The ElevenLabs takes for the cast ({len(takes)}), with their prompts</summary>'
        f'<div class="takes">{"".join(takes)}</div></details></section>')


def main():
    if AUDIO.exists():
        shutil.rmtree(AUDIO)
    metrics = json.loads((REVIEW / 'metrics.json').read_text())
    report = json.loads((HERE / 'mix' / 'report.json').read_text())
    jobs = yaml.safe_load((HERE / 'jobs.yml').read_text())['jobs']
    cards = []
    for name in ORDER:
        recipe = mix.RECIPES[name]
        info = report.get(name, {})
        used = set(info.get('takes', []))
        sides = [f'<div class="side new"><h4>v3, installed</h4>{player(copy(HERE / "mix" / f"{name}.wav", "v3"))}'
                 f'<div class="meta">takes: {html.escape(", ".join(info.get("takes", [])))}<br>'
                 f'{metric_line(metrics["new"].get(name))}</div></div>']
        for label in mix.ALTERNATES.get(name, {}):
            stem = f'{name}__{label}'
            alt_info = report.get(stem, {})
            sides.append(f'<div class="side"><h4>v3 alternative "{html.escape(label)}"</h4>'
                         f'{player(copy(HERE / "mix" / "alt" / f"{stem}.wav", "alt"))}'
                         f'<div class="meta">takes: {html.escape(", ".join(alt_info.get("takes", [])))}<br>'
                         f'{metric_line(metrics["alt"].get(stem))}</div></div>')
        sides.append(f'<div class="side old"><h4>v2 (as installed before, the glass family)</h4>'
                     f'{player(copy(HERE / "old_installed" / f"{name}.wav", "v2"))}'
                     f'<div class="meta">{metric_line(metrics["old"].get(name))}</div></div>')
        takes = []
        for job in jobs:
            if job.get('group') != GROUPS[name]:
                continue
            for path in sorted((HERE / 'out' / job['id']).glob('v[0-9].wav')):
                key = f"{job['id']}/{path.name}"
                src = copy(path, f"takes/{job['id']}")
                takes.append(f'<div class="side{" used" if key in used else ""}"><h4>{html.escape(key)}'
                             f'{" (in the installed mix)" if key in used else ""}</h4>{player(src)}'
                             f'<div class="meta">{html.escape(" ".join(job["prompt"].split()))}</div></div>')
        cards.append(
            f'<section class="card"><header><strong>{html.escape(name)}</strong><code>{IDS[name]}</code></header>'
            f'<p class="muted">When: {html.escape(WHEN[name])}</p>'
            f'<p>{html.escape(doc(recipe))}</p>'
            f'<div class="row">{"".join(sides)}</div>'
            f'<details><summary>The ElevenLabs takes of this sound ({len(takes)}), with their prompts</summary>'
            f'<div class="takes">{"".join(takes)}</div></details></section>')
    time_stop = time_stop_card(metrics, report, jobs)
    extra = metrics.get('extra', {})
    volley = (
        '<section class="card"><header><strong>A Grandmaster volley</strong></header>'
        '<p>Seven launches 0.3 s apart, each hit 0.35 s after its launch (3 dB lower), as the player hears a full '
        'volley (the engine also pans and attenuates them by position). The repeat check: v3\'s launch is 0.32 s and '
        'its hit 0.35 s with no ringing tail, so the shots stay separate instead of piling into a drone.</p>'
        '<div class="row">'
        f'<div class="side old"><h4>v2 volley</h4>{player(copy(HERE / "mix" / "volley_v2.wav", "volley"))}'
        f'<div class="meta">{metric_line(extra.get("volley_v2"))}</div></div>'
        f'<div class="side new"><h4>v3 volley</h4>{player(copy(HERE / "mix" / "volley_v3.wav", "volley"))}'
        f'<div class="meta">{metric_line(extra.get("volley_v3"))}</div></div></div></section>')
    channel_info = report.get('arcane_missiles_channel', {})
    channel = (
        '<section class="card"><header><strong>arcane_missiles_channel</strong><code>47022</code> (new, optional)'
        '</header><p class="muted">A seamless loop for a solo hero\'s held Arcane Missiles channel. Installed with '
        'its sounds.txt row only; the engine does not play it yet (the main session wires it). The player loops '
        'it.</p>'
        f'<p>{html.escape(doc(mix.channel_loop))}</p><div class="row">'
        f'<div class="side new"><h4>loop ({channel_info.get("loop_s")} s, RMS -23 dBFS)</h4>'
        f'{player(copy(HERE / "mix" / "arcane_missiles_channel.wav", "v3"), loop=True)}'
        f'<div class="meta">seam step {channel_info.get("seam_jump")} against inner steps up to '
        f'{channel_info.get("largest_inner_step")} (99th percentile {channel_info.get("inner_step_p99")}); '
        f'takes: {html.escape(", ".join(channel_info.get("takes", [])))}<br>'
        f'{metric_line(extra.get("arcane_missiles_channel"))}</div></div></div>'
        '<details><summary>The channel takes (seamless loops from the tool)</summary><div class="takes">'
        + ''.join(f'<div class="side"><h4>{html.escape(job["id"])}/{path.name}</h4>'
                  f'{player(copy(path, "takes/" + job["id"]), loop=True)}'
                  f'<div class="meta">{html.escape(" ".join(job["prompt"].split()))}</div></div>'
                  for job in jobs if job.get('group') == 'Arcane Missiles channel'
                  for path in sorted((HERE / 'out' / job['id']).glob('v[0-9].wav')))
        + '</div></details></section>')
    ledger = json.loads((HERE / 'ledger.json').read_text())
    charged = sum(entry.get('credits') or 0 for entry in ledger['requests'])
    estimate = sum(entry.get('estimate') or 0 for entry in ledger['requests'])
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Arcane sounds v3: the offensive missiles and Time Stop</title>'
            f'<style>{STYLE}</style></head><body><main>'
            '<h1>Arcane sounds v3: the offensive missiles and Time Stop</h1>'
            '<p>Magic Arrow, Arcane Missiles and Power Draw redone as energy, not glass (Time Stop\'s new cast is at '
            'the end). v2 built them on the school\'s '
            'struck glass chord and bells, which probably made these attacks sound wrong. v3 drops the glass. The '
            'launches are fast, phasey energy whooshes (pitch-swept zaps and a pulsing orb through a flanger) with a '
            'short crackle; the hits are a punchy, slightly muffled thump with a fizzing crackle and a short shimmer, '
            'no ring; the charge is a rising resonant whine; Power Draw is a sucking pull with a torn hum and a '
            'crackling tether, ending in a deep absorbing whump. A faint tint on the family\'s D (the orb\'s pitch, '
            'the zaps landing on D, the whine climbing D to D, the subs falling to D) keeps them in the school.</p>'
            '<p class="muted">Each card plays the installed v3 mix, the alternative mixes (the same recipe on other '
            'takes) and the v2 file the game played before. To install an alternative, copy its takes into '
            '<code>PICKS</code> in <code>mix.py</code>, then run <code>mix.py</code> and <code>install.py</code>. '
            'Loudness is the loudest 400 ms as played (BS.1770, LUFS). Tonal is the share of 150-6000 Hz energy in '
            'spectral peaks (glass and bells read high); chime is the same at 1-8 kHz; noisiness is the spectral '
            f'flatness (0 for a pure tone, 1 for white noise). ElevenLabs: {len(ledger["requests"])} requests, '
            f'{charged} credits charged ({estimate} at the docs rate).</p>'
            '<h2>The six sounds</h2>' + '\n'.join(cards) +
            '<h2>Repeats and the channel</h2>' + volley + channel +
            '<h2>Time Stop: the instant freeze</h2>' + time_stop + '</main></body></html>\n')
    (REVIEW / 'index.html').write_text(page)
    print(REVIEW / 'index.html')


if __name__ == '__main__':
    main()
