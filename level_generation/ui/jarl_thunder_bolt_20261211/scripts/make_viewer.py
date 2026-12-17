"""Writes viewer.html, the review page of the Jarl's Thunder Bolt (and the Frenzy and Whirlwind sounds), from the
files beside it: captures/ (make_captures.py's tours), previews/ (page art, the hammer's renders, the supplied sounds'
spectra) and audio/ (the installed sounds). Published as an Artifact with those files (README.md).

python3 -I make_viewer.py
"""
import html
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
CAPTURES = STUDY / 'captures'
PREVIEWS = STUDY / 'previews'
RESOLUTIONS = ['1920x1080', '1440x1080']

SECTIONS = [
    ('page', 'The Runes page',
     'Thunder Rune in the first slot (Novice), the new Thunder Bolt in the second (Expert), Thunderclap in the third '
     '(Master). A Warlord at Grandmaster Runes in a MAW solo run, spellbook opened with the Cast key.', '01_runes_page'),
    ('bolt', 'Thunder Bolt in first person',
     'A held soldier 900 ahead; the hammer is thrown (0.03 s), spins end over end at 720 degrees a second with its '
     'storm-blue trail, and strikes at about 0.27 s: the blue-white flash, the crackle of the stun.', '02_bolt'),
    ('side', 'Thunder Bolt side on',
     'The same projectile fired across the view (from a Standard party, HUD off) at a soldier 900 away: the '
     'spinning hammer, its trail and the impact.', '03_side'),
]
AUDIO = [
    ('audio/runes_thunder_bolt_launch.wav', 'Thunder Bolt: the throw (47204; StormBoltLaunch.wav, first second, faded)'),
    ('audio/runes_thunder_bolt_impact.wav', 'Thunder Bolt: the strike (47207; ThunderBoltMissileDeath.wav)'),
    ('audio/fury_frenzy_cast.wav', 'Frenzy: the cast (47203; BerzerkerCaster.wav)'),
    ('audio/fury_whirlwind_spin.wav', 'Whirlwind: the loop, one pass (47211; HeroBlademasterWhirlwind.wav, seam '
     'crossfaded)'),
    ('audio/whirlwind_loop_x6.wav', 'Whirlwind: six passes back to back, as the game loops it'),
]


def shots(prefix, resolution):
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
<title>Jarl Thunder Bolt review</title>
<meta name="claude:search" content="A review page for a game feature: a thrown spinning hammer ability for a
warrior class, shown in in-game screenshots at two resolutions, with its spellbook page, the hammer model's renders
and the sound effects to play. A gallery of captures with a resolution switch.">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#f6f1e7,#15110d);--ink:light-dark(#1d1712,#efe6d8);--mute:light-dark(#6b5d4d,#b3a58f);--red:#1d4f86;--line:light-dark(#dccfb8,#3a2f24)}}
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
<header><h1>The Jarl's Thunder Bolt</h1>
<p>Thunder Bolt replaces Fire Rune on the Runes page (spell 159, Expert): 15 Runic Power, cooldown 6 s (5 at
Grandmaster); a spinning hammer thrown at one monster within 1536 strikes for (100 + skill) % of a blow, at most 150 %,
and stuns it 1 s; its recovery is a third of a swing's. Thunder Rune moves to Novice (158), Thunderclap to Master
(160, 150 % of a blow). Captures from the game at 1920x1080 and 1440x1080, slowed to 0.15.</p></header>
<nav><button type="button" data-set="1920x1080" aria-pressed="true">1920x1080</button>
<button type="button" data-set="1440x1080" aria-pressed="false">1440x1080</button>
{''.join(f'<a href="#{key}">{html.escape(title.split(":")[0])}</a>' for key, title, _, _ in SECTIONS)}
<a href="#previews">Previews</a><a href="#sounds">Sounds</a></nav>
<main>
{''.join(parts)}
<section id="previews"><h2>Previews</h2><p>The Runes page art (Codex; normal and lit), the hammer projectile model
(Blender renders of projectile_hammer.glb, from the Holy Hammer) and the spectra of the supplied sounds (no voice line
in the launch or in Frenzy's cast).</p><div class="strip">{preview_html}</div></section>
<section id="sounds"><h2>Sounds</h2><p>The supplied Warcraft III recordings as installed (48 kHz mono). Whirlwind's
sound now loops from the first spin until the last ends, in place of a whoosh a spin.</p>{audio_html}</section>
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
