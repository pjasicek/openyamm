#!/usr/bin/env python3
"""Lane VO: the listening page, lanes/VO/review/index.html with review/audio/*.mp3. Per trigger the old line and
clip (lanes/VO/current_audio), the new line, the chosen take and its alternates (level_generation/sounds/hh_vo/out),
and below it the full script (FINAL_SCRIPT.md's rows)."""
import html
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
REPO = LANE.parents[4]
OUT = REPO / 'level_generation/sounds/hh_vo/out'
REVIEW = LANE / 'review'
AUDIO = REVIEW / 'audio'
sys.path.insert(0, str(HERE))
import script  # noqa: E402

inventory = {e['id']: e for e in json.loads((LANE / 'inventory.json').read_text())['entries']}
takes = json.loads((OUT / 'takes.json').read_text())
OLD = {'web.first_open': 'web.first_open', 'arrival.hesper': 'arrival.hesper', 'arrival.vharakesh': 'arrival.vharakesh',
       'objective.hornholt_muster': 'objective.hornholt_muster', 'objective.hornholt_radar': 'objective.hornholt_radar',
       'objective.creep_beacon_lit': 'objective.creep_beacon_lit', 'objective.relay': 'objective.relay'}
GROUPS = [('Arrivals, returns and leaving', ('web.', 'arrival.', 'objective.cleansed', 'objective.leave')),
          ('First entry of each dungeon', ('enter.',)), ('Directives', ('directive.',)),
          ('Boss kills', ('kill.',)), ('Special objectives', ('new.', 'objective.'))]


def mp3(source, name):
    target = AUDIO / name
    if not target.exists() or target.stat().st_mtime < source.stat().st_mtime:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-ac', '1', '-b:a', '64k', str(target)],
                       check=True)
    return 'audio/' + name


def old_entry(line):
    key = line['trigger'].split(' ')[0]
    entry = inventory.get(OLD.get(key, key))
    if entry is None:
        return None, None
    text = entry.get('text') or ''
    audio = entry.get('audio') or {}
    clip = (audio.get('name') or audio.get('sound') or '') if isinstance(audio, dict) else ''
    if isinstance(audio, dict) and audio.get('matches_text') is False:
        text += f" (the clip said instead: \"{audio.get('spoken_text')}\")"
    file = LANE / 'current_audio' / f'{clip}.wav' if clip else None
    if (file is None or not file.exists()) and line.get('clip'):
        candidate = LANE / 'current_audio' / f"{line['clip']}.wav"
        file = candidate if candidate.exists() else None
    return text, file


def player(src, label, chosen=False):
    cls = 'take chosen' if chosen else 'take'
    return (f'<div class="{cls}"><span class="tlabel">{html.escape(label)}</span>'
            f'<audio controls preload="none" src="{src}"></audio></div>')


def card(line):
    clip = line['clip']
    info = takes.get(clip, {})
    old_text, old_file = old_entry(line)
    old_html = '<p class="none">No line before (new trigger).</p>'
    if old_text:
        old_html = f'<p class="oldtext">{html.escape(old_text)}</p>'
        if old_file:
            old_html += player(mp3(old_file, 'old_' + old_file.stem + '.mp3'), 'installed clip')
        else:
            old_html += '<p class="none">Text only, no clip.</p>'
    take_html = []
    for take in info.get('takes', []):
        chosen = take['file'] == info.get('choice')
        src = mp3(OUT / clip / take['file'], f"{clip}_{take['file'][:-4]}.mp3")
        label = (f"{'chosen ' if chosen else ''}{take['file'][:-4]} · {take['seconds']} s · pitch "
                 f"{take['pitch_spread']} st")
        take_html.append(player(src, label, chosen))
    return f'''<article class="card" id="{html.escape(clip)}">
  <header><h3>{html.escape(line['trigger'])}</h3><code>{html.escape(clip)} · {line['id']}</code></header>
  <div class="cols">
    <section class="was"><h4>Before</h4>{old_html}</section>
    <section class="now"><h4>Now</h4><p class="newtext">{html.escape(line['text'])}</p>
      <p class="note">{html.escape(line.get('note', ''))}</p>
      <div class="takes">{''.join(take_html)}</div>
      <p class="why">{html.escape(info.get('why', ''))}</p></section>
  </div>
</article>'''


def main():
    AUDIO.mkdir(parents=True, exist_ok=True)
    voiced = script.voiced()
    used = set()
    sections = []
    for title, prefixes in GROUPS:
        lines = [l for l in voiced if l['trigger'].startswith(prefixes) and l['clip'] not in used]
        used.update(l['clip'] for l in lines)
        sections.append(f'<h2>{html.escape(title)} <span class="count">{len(lines)}</span></h2>'
                        + '\n'.join(card(l) for l in lines))
    rows = []
    for line in script.LINES:
        state = 'cut' if line.get('cut') else ('voiced' if line.get('clip') else 'text')
        rows.append(f"<tr class=\"{state}\"><td>{html.escape(line['trigger'])}</td><td>{html.escape(line['text'])}</td>"
                    f"<td>{state}</td><td><code>{html.escape(line.get('clip') or '-')}</code></td>"
                    f"<td>{html.escape(line.get('note', ''))}</td></tr>")
    seconds = [t['seconds'] for i in takes.values() for t in i['takes'] if t['file'] == i['choice']]
    page = TEMPLATE.replace('{SECTIONS}', '\n'.join(sections)).replace('{ROWS}', '\n'.join(rows)).replace(
        '{SUMMARY}', f'{len(voiced)} voiced lines, three takes each; the chosen takes run '
        f'{min(seconds):.1f}-{max(seconds):.1f} s.')
    (REVIEW / 'index.html').write_text(page)
    print(f'{REVIEW / "index.html"}: {len(voiced)} cards, {len(list(AUDIO.iterdir()))} audio files')


TEMPLATE = '''<title>The Lantern's Voice</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&family=JetBrains+Mono:wght@400&display=swap">
<style>
/* Layout: one reading column of trigger cards (before | now), then the full script as a table. */
:root {
  --bg: #f3f5f8; --surface: #ffffff; --fg: #1b2330; --muted: #5b6676; --line: #d9dfe8;
  --accent: #2f6fb0; --accent-soft: #e3eefa; --cut: #9a5a4a;
  --display: "Space Grotesk", "Segoe UI", system-ui, sans-serif;
  --body: "Inter", system-ui, -apple-system, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, Menlo, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #10141b; --surface: #171d26; --fg: #e4e9f0; --muted: #98a3b3; --line: #2a3340;
  --accent: #a9d6ff; --accent-soft: #1d2b3b; --cut: #d99a88; color-scheme: dark } }
:root[data-theme="dark"] {
  --bg: #10141b; --surface: #171d26; --fg: #e4e9f0; --muted: #98a3b3; --line: #2a3340;
  --accent: #a9d6ff; --accent-soft: #1d2b3b; --cut: #d99a88; color-scheme: dark }
body { background: var(--bg); color: var(--fg); font: 15px/1.55 var(--body); }
main { max-width: 1040px; margin: 0 auto; padding-block: 32px 64px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: flex; flex-direction: column; gap: 18px; }
h1, h2, h3, h4 { font-family: var(--display); text-wrap: balance; margin: 0; }
h1 { font-size: 2rem; letter-spacing: -0.01em; }
h2 { font-size: 1.3rem; margin-top: 28px; display: flex; gap: 10px; align-items: baseline; }
h3 { font-size: 1rem; }
h4 { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }
.count { font: 0.85rem var(--mono); color: var(--muted); }
.lede { max-width: 68ch; color: var(--muted); margin: 0; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 16px;
  display: flex; flex-direction: column; gap: 12px; }
.card header { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; align-items: baseline; }
code { font: 0.8rem var(--mono); color: var(--muted); }
.cols { display: grid; grid-template-columns: 1fr 1.4fr; gap: 20px; }
.cols > section { min-width: 0; display: flex; flex-direction: column; gap: 8px; }
.oldtext { color: var(--muted); margin: 0; }
.newtext { font-size: 1.05rem; margin: 0; }
.note { margin: 0; font-style: italic; color: var(--muted); font-size: 0.9rem; }
.why { margin: 0; font: 0.75rem var(--mono); color: var(--muted); }
.none { margin: 0; color: var(--muted); font-size: 0.9rem; }
.takes { display: flex; flex-direction: column; gap: 6px; }
.take { display: grid; grid-template-columns: 13.5rem 1fr; gap: 10px; align-items: center; padding: 4px 8px;
  border-radius: 6px; }
.take.chosen { background: var(--accent-soft); }
.take.chosen .tlabel { color: var(--accent); font-weight: 600; }
.tlabel { font: 0.75rem var(--mono); font-variant-numeric: tabular-nums; }
audio { width: 100%; height: 34px; }
.tablewrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 8px; background: var(--surface); }
table { border-collapse: collapse; width: 100%; font-size: 0.85rem; }
th, td { text-align: left; vertical-align: top; padding: 8px 10px; border-bottom: 1px solid var(--line); }
th { font-family: var(--display); font-weight: 600; }
tr.cut td { color: var(--cut); }
tr.text td:nth-child(3) { color: var(--muted); }
@media (max-width: 720px) { .cols { grid-template-columns: 1fr; } .take { grid-template-columns: 1fr; gap: 2px; } }
</style>
<main>
  <h1>The Lantern's Voice</h1>
  <p class="lede">Hesper's companion, re-voiced dry and deadpan. For each trigger: the line and clip installed before,
  and the agreed line with the three takes recorded for it; the highlighted take is the one installed. {SUMMARY}
  Takes were picked by the words (Whisper), the 7 s limit and the least pitch movement among the unhurried takes.
  The full script follows the cards.</p>
  {SECTIONS}
  <h2>The full script</h2>
  <div class="tablewrap"><table><thead><tr><th>Trigger</th><th>Text</th><th>Voiced</th><th>Clip</th>
  <th>Delivery</th></tr></thead><tbody>
  {ROWS}
  </tbody></table></div>
</main>
'''

if __name__ == '__main__':
    main()
