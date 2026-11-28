#!/usr/bin/env python3
"""Lane CV: the review page output/hesper_hive/CV/review/index.html (Blaster Cannon before and after).

    python3 make_review.py [--after <captures dir>] [--result <text file>]

Reads the capture runs in output/hesper_hive/CV/captures/before/ and the after folder (each <place>/: run.sh), copies the frames as
JPEGs and the sounds into review/, and writes one self-contained page (no external files) with a frame scrubber per
place, before beside after, the sounds and the party-safe check.
"""
import argparse
import html
import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
OUT = REPO / 'output/hesper_hive/CV'
REVIEW = OUT / 'review'
SOUNDS = REPO / 'level_generation/sounds/hh_cv/out'
PLACES = {'outdoor': 'Outdoors: Kreegfall, two Ganglions 1,300 ahead',
          'indoor': "Indoors: MM8's d06.blv hall, two Ganglions 420 ahead (the cannon goes to MM6-MM8 too)"}
STAGES = ('before', 'after')
CAPTURES = {'before': OUT / 'captures/before', 'after': OUT / 'captures/after'}


def frames(stage, place):
    folder = CAPTURES[stage] / place
    names = sorted(path.stem for path in folder.glob('f*.png'))
    target = REVIEW / 'img' / stage / place
    target.mkdir(parents=True, exist_ok=True)
    for name in names:
        jpeg = target / f'{name}.jpg'
        source = folder / f'{name}.png'
        if not jpeg.exists() or jpeg.stat().st_mtime < source.stat().st_mtime:
            Image.open(source).convert('RGB').save(jpeg, quality=86)
    return [f'img/{stage}/{place}/{name}.jpg' for name in names]


def audio():
    target = REVIEW / 'audio'
    target.mkdir(parents=True, exist_ok=True)
    rows = [('Before: shot', 'the stock blaster shot (shoot blaster01, SoundId 67)', REPO / 'assets_dev/engine/audio/shoot blaster01.wav'),
            ('Before: burst', 'none (the missile had no impact sound)', None),
            ('After: shot', 'hh_cannon_shot 60312 (installed take v2)', SOUNDS / 'hh_cannon_shot/hh_cannon_shot.wav'),
            ('After: burst', 'hh_cannon_blast 60313 (installed take v2)', SOUNDS / 'hh_cannon_blast/hh_cannon_blast.wav')]
    for job in ('hh_cannon_shot', 'hh_cannon_blast'):
        for take in ('v1', 'v2', 'v3'):
            rows.append((f'Take {job} {take}', 'ElevenLabs take', SOUNDS / job / f'{take}.wav'))
    out = []
    for label, note, source in rows:
        if source is None:
            out.append((label, note, None))
            continue
        name = source.name if source.parent.name != source.stem else source.name
        name = f'{source.parent.name}_{source.name}'.replace(' ', '_')
        shutil.copyfile(source, target / name)
        out.append((label, note, f'audio/{name}'))
    return out


def page(result_text):
    data = {place: {stage: frames(stage, place) for stage in STAGES} for place in PLACES}
    sounds = audio()
    parts = []
    for place, title in PLACES.items():
        before, after = data[place]['before'], data[place]['after']
        count = max(len(before), len(after))
        parts.append(f'''<section class="place" data-place="{place}">
  <h2>{html.escape(title)}</h2>
  <div class="pair">
    <figure><figcaption>Before: ember orb, Fireball's burst</figcaption><img id="{place}-before" alt="before"></figure>
    <figure><figcaption>After: plasma orb, plasma blast</figcaption><img id="{place}-after" alt="after"></figure>
  </div>
  <div class="scrub"><button data-step="-1" aria-label="previous frame">&#9664;</button>
    <input type="range" min="0" max="{count - 1}" value="3" aria-label="frame">
    <button data-step="1" aria-label="next frame">&#9654;</button><span class="label"></span>
    <button class="play">Play</button></div>
  <div class="strip">{''.join(f'<img src="{src}" data-index="{index}" alt="after frame {index}" loading="lazy">' for index, src in enumerate(after))}</div>
</section>''')
    sound_rows = ''.join(
        f'<tr><th>{html.escape(label)}</th><td>{html.escape(note)}</td>'
        f'<td>{f"<audio controls preload=none src=\"{src}\"></audio>" if src else "&mdash;"}</td></tr>'
        for label, note, src in sounds)
    import json
    script_data = json.dumps(data)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blaster Cannon energy</title>
<style>
:root {{ --bg: #f6f7f9; --panel: #ffffff; --text: #1b1f24; --muted: #5b6573; --line: #d9dee5; --accent: #1f7ae0; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg: #111418; --panel: #1a1f25;
  --text: #e8ecf1; --muted: #9aa5b3; --line: #2c333c; --accent: #6cb4ff; }} }}
:root[data-theme="dark"] {{ --bg: #111418; --panel: #1a1f25; --text: #e8ecf1; --muted: #9aa5b3; --line: #2c333c;
  --accent: #6cb4ff; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--text); font: 15px/1.5 system-ui, sans-serif; }}
main {{ max-width: 1280px; margin: 0 auto; padding: 24px 16px 64px; }}
h1 {{ font-size: 24px; margin: 0 0 4px; }} h2 {{ font-size: 18px; margin: 32px 0 12px; }}
p, li {{ color: var(--muted); }} strong {{ color: var(--text); }}
.pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
@media (max-width: 760px) {{ .pair {{ grid-template-columns: 1fr; }} }}
figure {{ margin: 0; background: var(--panel); border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }}
figcaption {{ padding: 6px 10px; font-size: 13px; color: var(--muted); }}
figure img {{ display: block; width: 100%; aspect-ratio: 16 / 9; object-fit: cover; background: #000; }}
.scrub {{ display: flex; align-items: center; gap: 8px; margin: 10px 0; flex-wrap: wrap; }}
.scrub input {{ flex: 1; min-width: 160px; }} .label {{ font-variant-numeric: tabular-nums; color: var(--muted); }}
button {{ background: var(--panel); color: var(--text); border: 1px solid var(--line); border-radius: 6px;
  padding: 4px 10px; cursor: pointer; }}
.strip {{ display: flex; gap: 4px; overflow-x: auto; padding-bottom: 6px; }}
.strip img {{ height: 64px; border-radius: 4px; cursor: pointer; opacity: .75; }}
.strip img.on {{ opacity: 1; outline: 2px solid var(--accent); }}
table {{ width: 100%; border-collapse: collapse; background: var(--panel); border: 1px solid var(--line); }}
th, td {{ text-align: left; padding: 6px 10px; border-top: 1px solid var(--line); vertical-align: middle; }}
audio {{ width: 260px; max-width: 100%; }}
pre {{ background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 10px; overflow-x: auto;
  font-size: 12px; color: var(--text); }}
</style></head>
<body><main>
<h1>Blaster Cannon: energy shot, energy blast, a burst that spares the party</h1>
<p>The user: <strong>"blaster cannon - the impact should be energy explosion, projectile should be energy"</strong> and
<strong>"blaster cannon aoe should not harm the party (special case)"</strong>. One shot at two Ganglions, captured at
time scale 0.35 (about 0.2 s of game time between frames), HUD off. Damage, the 512 burst, recovery and shield tier are
unchanged.</p>
<ul>
<li><strong>Before:</strong> the orb was a Fireball copy named "HH cannon fireball", so the Fireball recipe drew a flame
orb with an ember trail and Fireball's flame explosion and smoke, in orange light; the shot played the stock blaster
sound and the burst none.</li>
<li><strong>After:</strong> object 23010 is "HH cannon plasma orb", bound by name (Hesper's
<code>world/source/effect_bindings.yml</code>, written into <code>engine/effects/projectiles.yml</code> by build.py)
to two new generated effects: <code>plasma_orb</code> (blue-white core in cyan and violet electric shells, halo, glow
ribbon, two jittering arcs, sparks, cyan light) and <code>plasma_blast</code> (Fireball's sizes so it fills the 512
burst: blinding flash and rays, crackling plasma ball, arcs flickering across the blast, shock ring and ground
shockwave, sparks to the edge, lingering crackles, faint ozone haze, no flame or smoke, blue-white light). New sounds
<code>hh_cannon_shot</code> and <code>hh_cannon_blast</code> (ElevenLabs, 93 credits).</li>
<li><strong>Party-safe (DECISIONS H-108):</strong> object flag <code>SparesParty</code> on 23010; its burst never harms
a party (any co-op player's too), monsters take it as before.</li>
</ul>
{''.join(parts)}
<h2>Sounds</h2>
<table>{sound_rows}</table>
<h2>Party-safe check</h2>
<pre>{html.escape(result_text)}</pre>
</main>
<script>
const DATA = {script_data};
document.querySelectorAll('.place').forEach(section => {{
  const place = section.dataset.place, range = section.querySelector('input'), label = section.querySelector('.label');
  const strip = [...section.querySelectorAll('.strip img')];
  const show = index => {{
    index = Math.max(0, Math.min(+range.max, index)); range.value = index;
    for (const stage of ['before', 'after']) {{
      const list = DATA[place][stage]; const img = document.getElementById(place + '-' + stage);
      if (list.length) img.src = list[Math.min(index, list.length - 1)];
    }}
    const name = (DATA[place].after[index] || DATA[place].before[index] || '').split('/').pop().replace('.jpg', '');
    label.textContent = name;
    strip.forEach(img => img.classList.toggle('on', +img.dataset.index === index));
  }};
  range.addEventListener('input', () => show(+range.value));
  section.querySelectorAll('[data-step]').forEach(b => b.addEventListener('click', () => show(+range.value + +b.dataset.step)));
  strip.forEach(img => img.addEventListener('click', () => show(+img.dataset.index)));
  let timer = null; const play = section.querySelector('.play');
  play.addEventListener('click', () => {{
    if (timer) {{ clearInterval(timer); timer = null; play.textContent = 'Play'; return; }}
    play.textContent = 'Stop';
    timer = setInterval(() => show(+range.value >= +range.max ? 0 : +range.value + 1), 220);
  }});
  show(+range.value);
}});
</script>
</body></html>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--result', type=Path, help='text shown under "Party-safe check"')
    parser.add_argument('--after', type=Path, help='the after captures (default captures/after)')
    args = parser.parse_args()
    result = args.result.read_text() if args.result else 'not run yet'
    if args.after:
        CAPTURES['after'] = args.after.resolve()
    REVIEW.mkdir(parents=True, exist_ok=True)
    (REVIEW / 'index.html').write_text(page(result))
    print(REVIEW / 'index.html')


if __name__ == '__main__':
    main()
