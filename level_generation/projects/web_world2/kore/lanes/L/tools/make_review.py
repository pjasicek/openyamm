#!/usr/bin/env python3
"""Lane L: the listening page, `output/kore/review/L/index.html` with its audio in `output/kore/review/L/audio/`.

    python3 lanes/L/tools/make_review.py                 # wave 0's voice tests (lanes/L/vo_test)
    python3 lanes/L/tools/make_review.py --delivery vo   # a voice batch: every take of every clip, the pick marked

Nobody in this lane can hear: the page is how the orchestrator and the user listen. For the voice tests it shows
the ship's casting (each candidate reading each line, the picked treated take first, the other take and the untreated
reads folded), the G0 check that the Lantern's voice carries over to Kore (a Kore line beside a Hesper clip), and
round one's lines across the kinds, each beside a Hesper clip of the same kind. Every take carries its length, the
two Whisper readings and the pitch spread the pick used (out/takes.json, written by pick.py).
"""
import argparse
import html
import json
import subprocess
from pathlib import Path

from common import LANE_DIR, REPO, REVIEW, load_yaml, read_ledger, totals

HESPER = REPO / 'level_generation/sounds/hh_vo'
AUDIO = REVIEW / 'audio'
E = html.escape


def mp3(source, name):
    AUDIO.mkdir(parents=True, exist_ok=True)
    target = AUDIO / name
    if not target.exists() or target.stat().st_mtime < source.stat().st_mtime:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-ac', '1', '-b:a', '96k', str(target)],
                       check=True)
    return 'audio/' + name


def player(src, label, chosen=False, extra=''):
    return (f'<div class="take{" chosen" if chosen else ""}"><span class="tlabel">{E(label)}</span>'
            f'<audio controls preload="none" src="{src}"></audio>{extra}</div>')


def take_label(take, chosen):
    words = 'Whisper ok' if take['small'] == 0 and take['base'] == 0 else f"Whisper {take['small']}/{take['base']}"
    return f"{'pick · ' if chosen else ''}{take['file'][:-4]} · {take['seconds']} s · {words}"


def takes_html(folder, job, info, delivery):
    out = []
    for take in info.get('takes', []):
        chosen = take['file'] == info.get('choice')
        src = mp3(folder / 'out' / job['id'] / take['file'], f"{delivery}_{job['id']}_{take['file'][:-4]}.mp3")
        heard = '' if take['small'] == 0 else f'<span class="heard">heard: {E(take["heard"])}</span>'
        out.append((chosen, player(src, take_label(take, chosen), chosen, heard)))
    out.sort(key=lambda item: not item[0])
    return ''.join(html_ for _, html_ in out)


def dry_html(folder, job, delivery):
    source = job['from'][0]
    files = sorted((folder / 'out' / source).glob('v[0-9]*.wav'))
    if not files:
        return ''
    players = ''.join(player(mp3(f, f'{delivery}_{source}_{f.stem}.mp3'), f'untreated {f.stem}') for f in files)
    return f'<details><summary>Untreated reads</summary>{players}</details>'


def hesper_clip(name):
    jobs = {j['id']: j for j in load_yaml(HESPER / 'jobs.yml')['jobs']}
    path = HESPER / 'out' / name / f'{name}.wav'
    if name not in jobs or not path.exists():
        return ''
    return (f'<div class="hesper"><h4>Hesper, the same kind</h4><p class="oldtext">{E(jobs[name]["line"])}</p>'
            + player(mp3(path, f'hesper_{name}.mp3'), f'{name} (installed on Hesper)') + '</div>')


def ship_section(folder, jobs, takes, spec):
    candidates = spec['ship']['candidates']
    cards = []
    for c in candidates:
        cards.append(f'<div class="cand"><span class="badge">{E(c["id"].upper())}</span><div><h3>{E(c["name"])}</h3>'
                     f'<p class="meta">{E(c["register"])}</p></div></div>')
    rows = []
    script = {r['sound']: r for r in load_yaml(LANE_DIR / 'script.yml')['lines']}
    for sound in spec['ship']['lines']:
        cells = []
        for c in candidates:
            job = jobs.get(f's_{c["id"]}_{sound}')
            info = takes.get(job['id'], {}) if job else {}
            if not job or not info:
                cells.append('<div class="cell"><p class="none">Not made.</p></div>')
                continue
            cells.append(f'<div class="cell"><h4>{E(c["id"].upper())} · {E(c["name"])}</h4>'
                         f'{takes_html(folder, job, info, "vo_test")}{dry_html(folder, job, "vo_test")}</div>')
        rows.append(f'<article class="card"><header><h3>The ship: "{E(script[sound]["text"])}"</h3>'
                    f'<code>{E(script[sound]["key"])} · {E(sound)}</code></header>'
                    f'<div class="grid3">{"".join(cells)}</div></article>')
    return f'''<section id="ship"><h2>The ship's voice <span class="count">3 candidates</span></h2>
<p class="lede">A second speaker, shown as <em>The ship: "…"</em> as an ambush opens where Gardeners wait, and on a few
events. Calm, administrative, horticultural; it never jokes, never threatens, never says "you". Its treatment is its
own so it is never confused with the Lantern: no ring modulation, a public-address band (280 to 4,200 Hz), a short
room, and the Lantern's level. Each candidate reads the combat design's five lines, two takes each; the pick (the
driest of the takes Whisper reads right) is first. <strong>Choose one: A, B or C.</strong></p>
<div class="cands">{"".join(cards)}</div>{"".join(rows)}</section>'''


def line_card(folder, job, info):
    review = job.get('review', {})
    compare = hesper_clip(review['compare']) if review.get('compare') else ''
    meta = ' · '.join(x for x in (review.get('kind'), f"writer {review['writer']}" if review.get('writer') else '')
                      if x)
    return f'''<article class="card" id="{E(job['id'])}">
  <header><h3>{E(meta)}</h3><code>{E(job.get('title', ''))}</code></header>
  <div class="cols">
    <section class="now"><h4>Kore, round one</h4><p class="newtext">{E(job['line'])}</p>
      <p class="note">{E(review.get('note', ''))}</p>
      <div class="takes">{takes_html(folder, job, info, 'vo_test')}</div>
      {dry_html(folder, job, 'vo_test')}
      <p class="why">{E(review.get('why', ''))}</p></section>
    <section class="was">{compare or '<p class="none">No Hesper clip of this kind.</p>'}</section>
  </div>
</article>'''


def spending_html(folder):
    charged = sum(r['credits'] for r in read_ledger(folder))
    lane, grand, split = totals()
    return (f'<p class="lede">Charged for these tests: <strong>{charged}</strong> ElevenLabs credits of the 2,000 '
            f'allowed (the API\'s own reports, <code>lanes/L/vo_test/ledger.json</code>). Lane L in '
            f'<code>SPENDING.md</code>: {lane} in all, voice {split["voice"]} of 45,000.</p>')


def test_page(delivery):
    folder = LANE_DIR / delivery
    spec = load_yaml(folder / 'spec.yml')
    jobs = {j['id']: j for j in load_yaml(folder / 'jobs.yml')['jobs']}
    takes = json.loads((folder / 'out/takes.json').read_text()) if (folder / 'out/takes.json').exists() else {}
    sections = [ship_section(folder, jobs, takes, spec)]
    lines = [j for j in jobs.values() if j['kind'] == 'derived' and j.get('review', {}).get('section') == 'lines'
             and j['id'] in takes]
    carry = [j for j in lines if j['review'].get('carry')]
    if carry:
        sections.append('<section id="carry"><h2>The Lantern carries over</h2><p class="lede">The G0 check: one of '
                        'the Lantern\'s Kore lines in her Hesper voice (River, the 78 Hz ring and the 170 to 6,600 Hz '
                        'band, unchanged), beside the line she greets the party with on Hesper. If these two sound '
                        'like one companion, the voice carries over.</p>'
                        + ''.join(line_card(folder, j, takes[j['id']]) for j in carry) + '</section>')
    rest = [j for j in lines if not j['review'].get('carry')]
    if rest:
        sections.append(f'<section id="lines"><h2>Round one, across the kinds <span class="count">{len(rest)} '
                        'lines</span></h2><p class="lede">Lines from the three writers\' first drafts (not yet voted), '
                        'one or two of each kind, each beside a Hesper clip of the same kind. They are here to check '
                        'the tone before the rest of the voice budget is spent: dry, a companion, never cringe. '
                        'The humour should be in the words, said flat. The beats the delivery notes ask for are not in these '
                        'takes (a pause costs characters, and the tests had 2,000 credits); recorded batches put them '
                        'in as pauses in the spoken text, as Hesper\'s did.</p>'
                        + ''.join(line_card(folder, j, takes[j['id']]) for j in rest) + '</section>')
    sections.append('<section id="made"><h2>How these were made</h2>' + spending_html(folder) +
                    '<p class="lede">ElevenLabs <code>eleven_multilingual_v2</code>. The Lantern: River '
                    '(<code>SAz9YHcvj6GT2YYXdXww</code>), stability 0.85, similarity 0.8, as on Hesper. The ship\'s '
                    'candidates: premade voices at stability 0.75. Treatments by <code>tools/run_elevenlabs.sh '
                    'process</code>; picks by <code>lanes/L/tools/pick.py</code> (two Whisper models read the words; '
                    'within the length limit; the least pitch movement among the unhurried takes). The script, the '
                    'drafts and these jobs are in <code>level_generation/projects/web_world2/kore/lanes/L/</code>.'
                    '</p></section>')
    return TEMPLATE.replace('{TITLE}', 'Kore Voice Tests').replace('{LEDE}', LEDE).replace(
        '{SECTIONS}', '\n'.join(sections))


LEDE = ('Gate G0\'s listening page for the Lantern and the ship on Kore. Two things to decide by ear: which of three '
        'voices the ship speaks with, and whether the Lantern\'s Kore lines sound like the companion from Hesper. '
        'Below them, round one\'s lines across the kinds, for tone, before the rest of the voice budget is spent.')


def batch_page(delivery):
    folder = LANE_DIR / delivery
    jobs = [j for j in load_yaml(folder / 'jobs.yml')['jobs'] if j['kind'] == 'derived']
    takes = json.loads((folder / 'out/takes.json').read_text())
    cards = []
    for job in jobs:
        info = takes.get(job['id'])
        if not info:
            continue
        cards.append(f'''<article class="card"><header><h3>{E(job.get('title', ''))}</h3><code>{E(job['id'])}</code>
</header><p class="newtext">{E(job['line'])}</p><div class="takes">{takes_html(folder, job, info, delivery)}</div>
<p class="why">{E(info.get('why', ''))}</p></article>''')
    return TEMPLATE.replace('{TITLE}', 'Kore Voice Batch').replace(
        '{LEDE}', f'Every take of every clip of <code>lanes/L/{delivery}</code>; the pick first.').replace(
        '{SECTIONS}', f'<section><h2>Clips <span class="count">{len(cards)}</span></h2>{"".join(cards)}</section>')


TEMPLATE = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&family=JetBrains+Mono:wght@400&display=swap">
<style>
/* One reading column: the ship's casting grid, the carry-over check, then the round-one cards (Kore | Hesper). */
:root { --bg: #f4f6f2; --surface: #ffffff; --fg: #1d2620; --muted: #5d6a62; --line: #d8dfd8;
  --accent: #1f7a72; --accent-soft: #dff1ee; --gold: #9a7a2c;
  --display: "Space Grotesk", "Segoe UI", system-ui, sans-serif; --body: "Inter", system-ui, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, Menlo, monospace; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #0e1412; --surface: #151d1a; --fg: #e3ebe6; --muted: #9aa9a1; --line: #26332e;
  --accent: #5fe0e6; --accent-soft: #163130; --gold: #d9c27a; color-scheme: dark } }
:root[data-theme="dark"] { --bg: #0e1412; --surface: #151d1a; --fg: #e3ebe6; --muted: #9aa9a1; --line: #26332e;
  --accent: #5fe0e6; --accent-soft: #163130; --gold: #d9c27a; color-scheme: dark }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--fg); font: 15px/1.55 var(--body); }
main { max-width: 1080px; margin: 0 auto; padding: 32px 16px 64px; display: flex; flex-direction: column; gap: 18px; }
h1, h2, h3, h4 { font-family: var(--display); margin: 0; text-wrap: balance; }
h1 { font-size: 2rem; letter-spacing: -0.01em; }
h2 { font-size: 1.35rem; margin: 30px 0 8px; display: flex; gap: 10px; align-items: baseline; }
h3 { font-size: 1rem; }
h4 { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); margin-bottom: 4px; }
section { display: flex; flex-direction: column; gap: 14px; }
.count { font: 0.85rem var(--mono); color: var(--muted); }
.lede { max-width: 72ch; color: var(--muted); margin: 0; }
.lede strong { color: var(--fg); }
code { font: 0.8rem var(--mono); color: var(--muted); overflow-wrap: anywhere; }
.cands { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; }
.cand { display: flex; gap: 12px; align-items: flex-start; background: var(--surface); border: 1px solid var(--line);
  border-radius: 8px; padding: 12px; }
.badge { flex: none; width: 2rem; height: 2rem; border-radius: 50%; display: grid; place-items: center;
  background: var(--accent-soft); color: var(--accent); font: 600 1rem var(--display); }
.meta { margin: 2px 0 0; color: var(--muted); font-size: 0.88rem; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 16px;
  display: flex; flex-direction: column; gap: 12px; min-width: 0; }
.card header { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; align-items: baseline; }
.grid3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.cell { min-width: 0; display: flex; flex-direction: column; gap: 6px; }
.cols { display: grid; grid-template-columns: 1.3fr 1fr; gap: 20px; }
.cols > section { min-width: 0; gap: 8px; }
.newtext { font-size: 1.08rem; margin: 0; }
.oldtext { color: var(--muted); margin: 0; }
.note { margin: 0; font-style: italic; color: var(--muted); font-size: 0.9rem; }
.why { margin: 0; font: 0.75rem var(--mono); color: var(--muted); }
.none { margin: 0; color: var(--muted); font-size: 0.9rem; }
.takes { display: flex; flex-direction: column; gap: 6px; }
.take { display: flex; flex-direction: column; gap: 2px; padding: 6px 8px; border-radius: 6px; }
.take.chosen { background: var(--accent-soft); }
.take.chosen .tlabel { color: var(--accent); font-weight: 600; }
.tlabel { font: 0.75rem var(--mono); font-variant-numeric: tabular-nums; }
.heard { font: 0.72rem var(--mono); color: var(--gold); }
audio { width: 100%; height: 34px; }
details summary { cursor: pointer; font-size: 0.82rem; color: var(--muted); padding: 2px 0; }
.hesper { border-left: 3px solid var(--line); padding-left: 12px; display: flex; flex-direction: column; gap: 6px; }
@media (max-width: 760px) { .grid3, .cols { grid-template-columns: 1fr; } }
</style></head>
<body><main>
  <h1>{TITLE}</h1>
  <p class="lede">{LEDE}</p>
  {SECTIONS}
</main></body></html>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--delivery', default='vo_test')
    args = parser.parse_args()
    page = test_page(args.delivery) if args.delivery == 'vo_test' else batch_page(args.delivery)
    REVIEW.mkdir(parents=True, exist_ok=True)
    (REVIEW / 'index.html').write_text(page)
    print(f"{REVIEW / 'index.html'}: {len(list(AUDIO.glob('*.mp3')))} audio files")


if __name__ == '__main__':
    main()
