#!/usr/bin/env python3
"""Hesper implants: the listening page output/hesper_hive/review/implant_sounds/index.html (run after finish.py).

Copies every finished take, the references (hh_implant_evolve, the engine's chime, pickup, click and error, decoded
from IMA ADPCM to PCM so browsers play them) and a spectrogram per take beside the page."""
import html
import shutil
import subprocess
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PAGE = REPO / 'output/hesper_hive/review/implant_sounds'

# What each take sounds like by its spectrogram and level envelope, and the verdict (pick, runner-up, keep, reject).
NOTES = {
    'hh_implant_fit_a/v1.wav': ('keep', 'Two hits, at 0.05 s and 0.78 s, over a steady high hiss for the whole 1.2 s. '
                                'The hiss reads as noise rather than a hum.'),
    'hh_implant_fit_a/v2.wav': ('keep', 'A wet thump, then about 0.35 s of near silence, then a clamp hit with crackle '
                                'at 0.75 s. The gap splits it into two sounds.'),
    'hh_implant_fit_b/v1.wav': ('keep', 'Faint ticks, then the whole event in the last 0.3 s: a crackling burst that '
                                'ends on a click.'),
    'hh_implant_fit_b/v2.wav': ('reject', 'Scattered faint clicks. Its loudest burst sits in the last 0.15 s and the '
                                '1.1 s request cuts it off.'),
    'hh_implant_fit_c/v1.wav': ('keep', 'Three clusters of chitin-like clicks (0.1, 0.45 and 0.9 s) after a hiss '
                                'slide. Busy, with no clear lock.'),
    'hh_implant_fit_c/v2.wav': ('pick', 'A wet pop at 0.1 s and tight clicks up to 0.45 s, then a tonal hum that drops '
                                'from about 1 kHz to 300 Hz and settles as it connects. The hum fades out by 0.94 s.'),
    'hh_implant_fit_d/v1.wav': ('keep', 'One heavy low thunk under a rising high shimmer, over by 0.45 s. Short and '
                                'plain.'),
    'hh_implant_fit_d/v2.wav': ('runner-up', 'A low thunk that swells into a rising crackle (its brightness climbs from '
                                '0.4 to 11 kHz) over 0.6 s. A clear power-up, less organic than the pick.'),
    'hh_implant_remove_a/v1.wav': ('pick', 'A hiss-and-click burst, a second rougher pull at 0.2-0.35 s, then sparse '
                                   'crackles dying out by 0.63 s: release, pull, power fading, in the order the brief '
                                   'asks for.'),
    'hh_implant_remove_a/v2.wav': ('keep', 'A steady hiss for 0.3 s, then a decay. Mostly released air, nothing wet.'),
    'hh_implant_remove_b/v1.wav': ('keep', 'A small wet pop at 0.15 s under a thin steady high whine. Quiet and short '
                                   '(0.40 s).'),
    'hh_implant_remove_b/v2.wav': ('runner-up', 'A loud release hiss with a falling whine and clicks at 0.3-0.4 s, '
                                   'then silence. Good character, but only 0.45 s long.'),
    # Prompt C redone (the first two takes built up to their loudest point and were cut off there); decay_gate.py:
    # peak in the first 40 %, nothing later within 3 dB of it, the tail 20 dB under it, no cut-off on a loud frame.
    'hh_implant_remove_c/v1.wav': ('keep', 'A dense wet squelch for 0.35 s ending on its sharpest snap, then sparse '
                                   'quiet snaps (-38 to -49 dB) out to 1.03 s. Passes the decay check (tail -34 dB), '
                                   'but the quiet scatter after the tear is long.'),
    'hh_implant_remove_c/v2.wav': ('reject', 'Fails the decay check: it peaks at 62 % of its length and is still '
                                   'within 7 dB of the peak just before the end.'),
    'hh_implant_remove_c/v3.wav': ('reject', 'Fails the decay check: a near-level plateau of wet snaps until about '
                                   '0.45 s of 0.67 s (still within 3 dB of the peak after 40 %), then a quick drop.'),
    'hh_implant_remove_c/v4.wav': ('best-c', 'The tear first: a wet squelch with a low thump, loudest at 0.2-0.3 s, '
                                   'then one smaller snap at 0.5 s (-9 dB) and crackles fading to silence by 0.85 s. '
                                   'Passes the decay check (tail -47 dB). The best of prompt C.'),
    'hh_implant_remove_d/v1.wav': ('keep', 'A hydraulic hiss that decays smoothly. One note, no click or wet layer.'),
    'hh_implant_remove_d/v2.wav': ('keep', 'Broadband noise whose brightness falls from 9 to 1.7 kHz: a power-down '
                                   'sweep with no click or wet layer.'),
}
REFERENCES = [
    ('hh_implant_evolve', REPO / 'level_generation/sounds/hh_map2/out/hh_implant_evolve/hh_implant_evolve.wav',
     'Hesper\'s evolve sound (60302), played when an implant reaches stage II.'),
    ('chimes', REPO / 'assets_dev/engine/audio/Chimes.wav', 'The engine chime, the evolve sound in a world without one.'),
    ('pickup', REPO / 'assets_dev/engine/audio/pickup.wav', 'Item pickup. Equipping an item plays no sound in the game, '
     'and neither does fitting or taking an implant today.'),
    ('error', REPO / 'assets_dev/engine/audio/error.wav', 'The error buzz, the loudest of the UI sounds.'),
    ('clickin', REPO / 'assets_dev/engine/audio/ClickIn.wav', 'Menu click.'),
]
LABEL = {'pick': 'Pick', 'runner-up': 'Runner-up', 'best-c': 'Best of C', 'keep': 'Candidate',
         'reject': 'Rejected'}
REDONE = {'hh_implant_remove_c': '. Redone on the user\'s note: the first prompt\'s two takes built up to their '
                                 'loudest point and were cut off there; this prompt puts the tear first and asks for '
                                 'the decay.'}


def spectrogram(source, target):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-af', 'apad=whole_dur=1.25', '-lavfi',
                    'showspectrumpic=s=600x120:legend=0:scale=log:fscale=log:color=magma', str(target)], check=True)


def main():
    import sys
    sys.path.insert(0, str(HERE))
    import measure

    finished = yaml.safe_load((HERE / 'finished.yml').read_text())
    jobs = {job['id']: job for job in yaml.safe_load((HERE / 'jobs.yml').read_text())['jobs']}
    for folder in ('takes', 'refs', 'spectra'):
        (PAGE / folder).mkdir(parents=True, exist_ok=True)
    sections = []
    for sound, title, brief in [
            ('hh_implant_fit', 'Implanting', 'Fitting an implant into a socket. Wanted: about 0.8-1.5 s, a wet '
             'insertion with a metal clamp, a neural hum rising as it connects, the claws clicking shut on the rim.'),
            ('hh_implant_remove', 'Removing', 'Taking an implant out. Wanted: about 0.6-1.2 s, the claws releasing '
             'with a hiss or click, a wet tearing pull, the hum dying out.')]:
        cards = []
        for job_id in [job for job in jobs if job.startswith(sound + '_')]:
            job = jobs[job_id]
            letter = job_id.rsplit('_', 1)[1].upper()
            takes = []
            for variant in [f'v{index}' for index in range(1, job.get('variants', 2) + 1)]:
                key = f'{job_id}/{variant}.wav'
                verdict, note = NOTES[key]
                name = f'{job_id}_{variant}'
                shutil.copyfile(HERE / 'finished' / f'{name}.wav', PAGE / 'takes' / f'{name}.wav')
                spectrogram(HERE / 'finished' / f'{name}.wav', PAGE / 'spectra' / f'{name}.png')
                metrics = finished['takes'][key]['finished']
                raw = finished['takes'][key]['raw']
                takes.append(f'''
        <div class="take {verdict}">
          <div class="take-head"><span class="take-name">Take {variant[1]}</span><span class="badge {verdict}">{LABEL[verdict]}</span></div>
          <audio controls preload="none" src="takes/{name}.wav"></audio>
          <img class="spec" src="spectra/{name}.png" alt="Spectrogram of {letter} take {variant[1]}" loading="lazy">
          <dl class="nums">
            <div><dt>Length</dt><dd>{metrics['seconds']:.2f} s <span class="muted">({raw['seconds']:.2f} raw)</span></dd></div>
            <div><dt>Loudness</dt><dd>{metrics['momentary_lufs']:.1f} LUFS</dd></div>
            <div><dt>Peak</dt><dd>{metrics['peak_db']:.1f} dBFS</dd></div>
          </dl>
          <p class="note">{html.escape(note)}</p>
        </div>''')
            cards.append(f'''
      <article class="prompt">
        <header><span class="letter">{letter}</span><p class="prompt-text">{html.escape(' '.join(job['prompt'].split()))}</p></header>
        <p class="request">Requested {job['duration']} s, {job.get('variants', 2)} takes{REDONE.get(job_id, '')}</p>
        <div class="takes">{''.join(takes)}</div>
      </article>''')
        sections.append(f'''
    <section>
      <h2>{title} <code>{sound}</code></h2>
      <p class="brief">{brief}</p>
      {''.join(cards)}
    </section>''')
    references = []
    for name, source, note in REFERENCES:
        target = PAGE / 'refs' / f'{name}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-c:a', 'pcm_s16le', str(target)], check=True)
        m = measure.measure(source)
        references.append(f'''
        <div class="ref">
          <div class="take-head"><span class="take-name">{name}</span></div>
          <audio controls preload="none" src="refs/{name}.wav"></audio>
          <dl class="nums">
            <div><dt>Length</dt><dd>{m['seconds']:.2f} s</dd></div>
            <div><dt>Loudness</dt><dd>{m['momentary_lufs']:.1f} LUFS</dd></div>
            <div><dt>Peak</dt><dd>{m['peak_db']:.1f} dBFS</dd></div>
          </dl>
          <p class="note">{html.escape(note)}</p>
        </div>''')
    page = TEMPLATE.replace('@SECTIONS@', ''.join(sections)).replace('@REFERENCES@', ''.join(references))
    page = page.replace('@TARGET@', f"{finished['target_lufs']:.1f}")
    (PAGE / 'index.html').write_text(page)
    print('wrote', PAGE / 'index.html')


TEMPLATE = '''<title>Implant Socket Sounds</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400&display=swap">
<style>
/* Layout: one reading column; per prompt a card with its takes side by side, references at the end. */
:root {
  --bg: #eeedf0; --surface: #f8f7f9; --ink: #1d1a17; --muted: #6b645a; --line: #d9d2c4;
  --gold: #8a6a1f; --gold-soft: #efe3c4; --violet: #5b3f8c; --reject: #9a3b2e; --reject-soft: #f3dcd6;
  --font-display: "Cinzel", Georgia, serif; --font-body: "Inter", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #0f0e10; --surface: #18161a; --ink: #ece6da; --muted: #9a9286; --line: #2f2b31;
  --gold: #d4a944; --gold-soft: #2c2412; --violet: #a98be0; --reject: #e0826f; --reject-soft: #2e1a16; color-scheme: dark } }
:root[data-theme="dark"] {
  --bg: #0f0e10; --surface: #18161a; --ink: #ece6da; --muted: #9a9286; --line: #2f2b31;
  --gold: #d4a944; --gold-soft: #2c2412; --violet: #a98be0; --reject: #e0826f; --reject-soft: #2e1a16; color-scheme: dark }
body { background: var(--bg); color: var(--ink); font-family: var(--font-body); line-height: 1.5; }
main { max-width: 1040px; margin: 0 auto; padding-block: 32px 64px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; gap: 40px; }
h1 { font-family: var(--font-display); font-weight: 600; font-size: 2rem; letter-spacing: 0.04em; margin: 0;
  color: var(--gold); text-wrap: balance; }
h2 { font-family: var(--font-display); font-weight: 600; font-size: 1.35rem; letter-spacing: 0.03em; margin: 0;
  text-wrap: balance; }
h2 code, .intro code { font-family: var(--font-mono); font-size: 0.8em; color: var(--muted); font-weight: 400; }
.intro { display: grid; gap: 12px; max-width: 70ch; }
.intro p { margin: 0; }
.muted { color: var(--muted); }
section { display: grid; gap: 16px; }
.brief { margin: 0; color: var(--muted); max-width: 70ch; }
.prompt { background: var(--surface); border: 1px solid var(--line); border-radius: 6px; padding: 16px;
  display: grid; gap: 10px; }
.prompt header { display: flex; gap: 12px; align-items: flex-start; }
.letter { font-family: var(--font-display); font-size: 1.4rem; color: var(--gold); line-height: 1.1; min-width: 1.2em; }
.prompt-text { margin: 0; font-size: 0.9rem; min-width: 0; }
.request { margin: 0; font-size: 0.8rem; color: var(--muted); letter-spacing: 0.02em; }
.takes, .refs { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 12px; }
.take, .ref { border: 1px solid var(--line); border-radius: 4px; padding: 12px; display: grid; gap: 8px; min-width: 0;
  background: var(--bg); }
.take.pick { border-color: var(--gold); box-shadow: inset 0 0 0 1px var(--gold); background: var(--gold-soft); }
.take.reject { opacity: 0.72; }
.take-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.take-name { font-weight: 600; font-size: 0.9rem; }
.badge { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.08em; padding: 2px 8px; border-radius: 999px;
  border: 1px solid var(--line); color: var(--muted); }
.badge.pick { background: var(--gold); color: var(--bg); border-color: var(--gold); }
.badge.runner-up, .badge.best-c { color: var(--violet); border-color: var(--violet); }
.take.best-c { border-color: var(--violet); }
.badge.reject { color: var(--reject); border-color: var(--reject); background: var(--reject-soft); }
audio { width: 100%; height: 36px; }
.spec { width: 100%; height: auto; border-radius: 2px; display: block; }
.nums { display: flex; flex-wrap: wrap; gap: 4px 16px; margin: 0; font-size: 0.8rem; }
.nums div { display: flex; gap: 6px; }
.nums dt { color: var(--muted); }
.nums dd { margin: 0; font-family: var(--font-mono); font-variant-numeric: tabular-nums; }
.note { margin: 0; font-size: 0.85rem; }
:focus-visible { outline: 2px solid var(--gold); outline-offset: 2px; }
</style>
<main>
  <div class="intro">
    <h1>Implant Socket Sounds</h1>
    <p>Hesper's implants view: the sound of fitting an implant into a socket and of taking it out. Four ElevenLabs
      prompts per sound, two takes each (four for the redone removal prompt C), trimmed, faded and levelled to @TARGET@ LUFS over the loudest 400 ms. That
      sits at the loud end of the game's UI sounds and under the evolve sound (-13.7). The picks are installed as
      <code>hh_implant_fit</code> (60308) and <code>hh_implant_remove</code> (60309).</p>
    <p class="muted">The picks were chosen from each take's spectrogram and level envelope, not by ear. Listen before
      accepting them. The spectrograms run 0-1.25 s, log frequency from 20 Hz at the bottom to 24 kHz at the top.</p>
  </div>
  @SECTIONS@
  <section>
    <h2>References</h2>
    <p class="brief">What plays near these sounds in the game, measured the same way.</p>
    <div class="refs">@REFERENCES@</div>
  </section>
</main>
'''

if __name__ == '__main__':
    main()
