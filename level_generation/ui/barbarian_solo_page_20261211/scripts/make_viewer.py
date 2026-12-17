"""Writes viewer.html, the review page of the Barbarian solo page (Terrify and Whirlwind), from the files beside it
captures/ (make_captures.py's tours and the first-person spin frames), previews/ (page art, effects, spin clip sheets)
and audio/ (the two ElevenLabs sounds). Published as an Artifact with those files (README.md).

python3 -I make_viewer.py
"""
import html
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
CAPTURES = STUDY / 'captures'
PREVIEWS = STUDY / 'previews'
RESOLUTIONS = ['1920x1080', '1440x1080']

SECTIONS = [
    ('page', 'The Fury page in a MAW solo run',
     'Terrify takes Cleave\'s place (Novice), Whirlwind Frenzy\'s (Master); Second Wind stays. A Chieftain at '
     'Grandmaster Fury, spellbook opened with the Cast key.', '01_fury_page'),
    ('terrify', 'Terrify: the roar',
     'Four Mercenary Captains close in; Terrify at 0.05 to 3.5 s (game time): the dark red ring runs out to 1024, '
     'the camera shakes, every soldier turns and runs. No resistance roll; a blow frees the one it strikes.',
     '02_terrify'),
    ('ring', 'Terrify\'s ring from outside',
     'The look alone, spawned at scale 2 (authored to 512, so it reaches 1024), seen from a MAW party\'s view.',
     '03_terrify_ring_outside'),
    ('whirlwind', 'Whirlwind in first person',
     'Three held soldiers about him and a full bar; the spins every 0.5 s strike all three, behind too. The arms sweep '
     'one full circle per spin (two-handed axes in both hands: the off hand trails half a turn).',
     '04_whirlwind'),
    ('spin', 'The spin clip, frame by frame',
     'Held poses of one spin per kit (dual sword and mace, two-hander, polearm, one-hander; 1920x1080) and a live cast on the fixed 60 fps step, a still every 1/20 s with the press at f008 (dual and two-hander).', 'first_person/'),
    ('swirl', 'Whirlwind\'s swirl from outside',
     'One spin\'s look alone (0.76 s): red-grey trails at waist height and dark dust, from a MAW party\'s view.',
     '05_whirlwind_swirl_outside'),
]
AUDIO = [
    ('audio/fury_terrify_cast.wav', 'Terrify: the roar (sound 47210, ElevenLabs)'),
    ('audio/fury_whirlwind_spin.wav', 'Whirlwind: the whoosh of each spin (sound 47211, ElevenLabs)'),
]


def shots(prefix, resolution):
    if prefix.endswith('/'):
        folder = CAPTURES / prefix / resolution
        # The held poses at 1920x1080 only (the same frames at 1440x1080 add nothing); the live cast at both.
        pattern = '*.png' if resolution == RESOLUTIONS[0] else 'live_*.png'
        return [f'captures/{prefix}{resolution}/{p.name}' for p in sorted(folder.glob(pattern))] if folder.is_dir() else []
    return [f'captures/{p.name}' for p in sorted(CAPTURES.glob(f'{resolution}_{prefix}*.png'))]


def caption(path):
    stem = Path(path).stem
    tail = stem.rsplit('_', 1)[-1]
    if tail.isdigit() and len(tail) == 3:
        return f'{int(tail) / 100:.2f} s'
    return stem.replace('_', ' ')


def figure(path):
    # The page shows web.sh's JPEG copies (web/, same paths); the PNGs stay the record.
    name = html.escape('web/' + path[:-len('.png')] + '.jpg')
    return (f'<figure><a href="{name}" target="_blank"><img loading="lazy" src="{name}" alt="{html.escape(caption(path))}">'
            f'</a><figcaption>{html.escape(caption(path))}</figcaption></figure>')


parts = []
for key, title, text, prefix in SECTIONS:
    blocks = []
    for resolution in RESOLUTIONS:
        files = shots(prefix, resolution)
        if files:
            blocks.append(f'<div class="res" data-res="{resolution}"><div class="strip">'
                          + ''.join(figure(f) for f in files) + '</div></div>')
    if blocks:
        parts.append(f'<section id="{key}"><h2>{html.escape(title)}</h2><p>{html.escape(text)}</p>{"".join(blocks)}'
                     '</section>')

previews = sorted(p for p in PREVIEWS.glob('*.png'))
preview_html = ''.join(figure(f'previews/{p.name}') for p in previews)
audio_html = ''.join(f'<div class="snd"><span>{html.escape(label)}</span><audio controls preload="none" '
                     f'src="{html.escape(path)}"></audio></div>' for path, label in AUDIO)

page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Barbarian solo page review</title>
<meta name="claude:search" content="A review page for a game feature: two Barbarian abilities, a fear roar and a spinning
area attack, shown in in-game screenshots at two resolutions, with the spellbook page, effect previews and the two
sound effects to play. A gallery of captures with a resolution switch.">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#f6f1e7,#15110d);--ink:light-dark(#1d1712,#efe6d8);--mute:light-dark(#6b5d4d,#b3a58f);--red:#9e1b14;--line:light-dark(#dccfb8,#3a2f24)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;overflow-x:clip}}
header{{background:var(--red);color:#fff4e6;padding:28px 20px 22px}}
header h1{{font:700 40px/1.05 "Alegreya",Georgia,serif;margin:0 0 8px}}
header p{{margin:0;max-width:70ch}}
nav{{display:flex;flex-wrap:wrap;gap:8px;padding:12px 20px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--bg);z-index:2}}
nav a{{color:var(--ink);text-decoration:none;padding:10px 12px;border-radius:6px}}
nav a:hover{{background:var(--line)}}
nav button{{font:inherit;padding:10px 14px;border:1px solid var(--line);background:none;color:var(--ink);border-radius:6px;cursor:pointer;min-height:44px}}
nav button[aria-pressed=true]{{background:var(--red);color:#fff;border-color:var(--red)}}
main{{max-width:1240px;margin:0 auto;padding:0 20px 60px}}
h2{{font:700 28px/1.1 "Alegreya",Georgia,serif;margin:36px 0 6px}}
section p{{color:var(--mute);max-width:75ch;margin:0 0 12px}}
.strip{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:10px}}
figure{{margin:0}}figure img{{width:100%;display:block;border-radius:4px;border:1px solid var(--line)}}
figcaption{{font-size:13px;color:var(--mute)}}
.res{{display:none}}.res.on{{display:block}}
.snd{{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:8px 0}}.snd span{{flex:1 1 260px}}
ul{{max-width:75ch}}
</style>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@700&family=Alegreya+Sans:wght@400;700&display=swap">
</head><body>
<header><h1>The Barbarian's solo page</h1>
<p>In a MAW solo run the Fury page trades Cleave and Frenzy (which the Arms talents repeat) for Terrify (spell 161,
Novice: 20 rage, every hostile monster within 1024 flees 4 s + 0.05 s a point, at most 8) and Whirlwind (162, Master:
the full bar, 6 spins 0.5 s apart, 8 at Grandmaster, each striking everything in reach for 40 % + 0.25 % a point of a
blow, at most 60 %). Captures from the game at 1920x1080 and 1440x1080, slowed to 0.15.</p></header>
<nav><button type="button" data-set="1920x1080" aria-pressed="true">1920x1080</button>
<button type="button" data-set="1440x1080" aria-pressed="false">1440x1080</button>
{''.join(f'<a href="#{key}">{html.escape(title.split(":")[0])}</a>' for key, title, _, _ in SECTIONS)}
<a href="#previews">Previews</a><a href="#sounds">Sounds</a></nav>
<main>
{''.join(parts)}
<section id="previews"><h2>Previews</h2><p>The page art (Codex), the two effects (generator previews) and the spin clip
sheets (offline renders of each kit's clip).</p><div class="strip">{preview_html}</div></section>
<section id="sounds"><h2>Sounds</h2><p>Installed as rows 47210 and 47211 of sounds.txt; the hits keep the ordinary
melee hit sounds.</p>{audio_html}</section>
</main>
<script>
{{
const buttons=[...document.querySelectorAll('nav button')];
const show=r=>{{for(const d of document.querySelectorAll('.res'))d.classList.toggle('on',d.dataset.res===r);
for(const b of buttons)b.setAttribute('aria-pressed',String(b.dataset.set===r));}};
for(const b of buttons)b.addEventListener('click',()=>show(b.dataset.set));
show('1920x1080');
}}
</script>
</body></html>
'''
(STUDY / 'viewer.html').write_text(page)
print('wrote', STUDY / 'viewer.html')
