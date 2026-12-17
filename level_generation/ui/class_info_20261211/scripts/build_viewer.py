"""Builds the class info review page: viewer/index.html and viewer/shots/*.jpg (JPEG copies of captures/*.png, made
with ImageMagick's convert). Every capture of both window sizes is listed with what it shows.

python3 -I build_viewer.py
"""
import html
import json
import subprocess
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
CAPTURES = STUDY / 'captures'
VIEWER = STUDY / 'viewer'
SHOTS = VIEWER / 'shots'
SIZES = ['1920x1080', '1440x1080']

# (group, capture suffix, title, what it shows)
SHOWN = [
    ('Choose Class · Standard', 'standard_choose_barbarian', 'Barbarian',
     'The Barbarian previewed: title row, description, the new Traits block (Rage numbers from class_resources.yml, '
     'the pair rules from class_weapons.yml), then the line\'s table; all three scroll together under the title.'),
    ('Choose Class · Standard', 'standard_choose_barbarian_scrolled', 'Barbarian, scrolled',
     'The same panel scrolled by the wheel: the last trait and the table under it.'),
    ('Choose Class · Standard', 'standard_choose_jarl', 'Jarl',
     'Standard\'s Jarl: the interrupt every 6 s per monster and the stun rule.'),
    ('Choose Class · Standard', 'standard_choose_marksman', 'Marksman',
     'Standard\'s Marksman: no magic at all (scrolls work, wands do not), Precision 15 %, infusion 25 %.'),
    ('Choose Class · Standard', 'standard_choose_summoner', 'Summoner',
     'Standard\'s Summoner: a summon pays its spell points once.'),
    ('Choose Class · MAW', 'maw_choose_barbarian', 'Barbarian',
     'MAW\'s Barbarian: the Standard traits plus the solo run line (the Arms path fills Rage).'),
    ('Choose Class · MAW', 'maw_choose_jarl', 'Jarl',
     'MAW\'s Jarl: the interrupt follows paralysis\'s diminishing returns, two maces paralyse; the solo run line.'),
    ('Choose Class · MAW', 'maw_choose_marksman', 'Marksman',
     'MAW\'s Marksman: Mana Shield the only magic, and the blaster rule on the Bow skill.'),
    ('Choose Class · MAW', 'maw_choose_marksman_scrolled', 'Marksman, scrolled',
     'MAW\'s Marksman scrolled to the end of its traits: the blaster line and the table under it.'),
    ('Choose Class · MAW', 'maw_choose_summoner', 'Summoner',
     'MAW\'s Summoner: a pet keeps its spell points reserved while it lives, as an aura does.'),
    ('In game', 'ingame_00_stats_page', 'Stats page, closed',
     'The character screen before: the name and class at the top left are where the right button is held.'),
    ('In game', 'ingame_01_barbarian', 'Barbarian (Hakon)',
     'Right button held on the name: the class view over the screen, the Barbarian column lit.'),
    ('In game', 'ingame_02_thane', 'Thane (Sigrun)',
     'A promoted Jarl: the line\'s picture and description, then the Thane\'s own paragraph; the Thane column lit.'),
    ('In game', 'ingame_03_marksman', 'Marksman (Ari)',
     'The Marksman: the shortest table, the panel shrinks to its content.'),
    ('In game', 'ingame_04_knight', 'Knight (Kate)',
     'A base class: no traits yet, the same view (description and table).'),
    ('In game', 'ingame_05_archsummoner_skills_page', 'Archsummoner, Skills page',
     'The Skills page has the same header: the Archsummoner, last step of the Summoner line, lit.'),
    ('In game', 'ingame_06_stat_row_popup', 'Stat row, unchanged',
     'Right button on a stat row: the old inspect popup, as before.'),
]

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Class info review</title>
<meta name="claude:search" content="Review page of captures from a fantasy role-playing game: the class selection
screen with a new list of class traits, and a class detail view opened by holding the right mouse button on a
character sheet. Pick a capture and a window size to see it large on a dark green stone backdrop.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fondamento&family=Lora:ital,wght@0,400;0,600;1,400&display=swap"
 rel="stylesheet">
<style>
:root{color-scheme:dark;--bg:#0f1714;--panel:#18231f;--ink:#e5dcc7;--dim:#9fb0a6;--gold:#e4c793;--line:#2d3d36}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Lora,Georgia,serif;overflow-x:clip}
header{padding:20px 20px 8px;max-width:1400px;margin:0 auto}
h1{font:400 40px/1.05 Fondamento,serif;color:var(--gold);margin:0 0 6px}
header p{margin:0;color:var(--dim);max-width:70ch}
main{max-width:1400px;margin:0 auto;padding:8px 20px 40px;display:grid;grid-template-columns:280px minmax(0,1fr);
 gap:20px}
nav h2{font:400 20px Fondamento,serif;color:var(--gold);margin:16px 0 6px}
nav button{display:block;width:100%;text-align:left;background:var(--panel);color:var(--ink);border:1px solid
 var(--line);padding:10px 12px;margin:0 0 6px;font:15px Lora,serif;cursor:pointer;min-height:44px}
nav button[aria-current=true]{border-color:var(--gold);color:var(--gold)}
nav button:focus-visible,.sizes button:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.sizes{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.sizes button{background:var(--panel);color:var(--ink);border:1px solid var(--line);padding:8px 14px;
 font:15px Lora,serif;cursor:pointer;min-height:44px}
.sizes button[aria-pressed=true]{border-color:var(--gold);color:var(--gold)}
figure{margin:0}
figure img{width:100%;height:auto;display:block;border:1px solid var(--line);background:#000}
figcaption{margin-top:10px}
figcaption b{font:400 24px Fondamento,serif;color:var(--gold);display:block}
figcaption a{color:var(--gold)}
.notes{margin-top:24px;border-top:1px solid var(--line);padding-top:12px;color:var(--dim)}
.notes li{margin-bottom:6px}
@media(max-width:820px){main{grid-template-columns:minmax(0,1fr)}nav{order:2}}
</style>
</head>
<body>
<header>
<h1>Class traits and the in-game class view</h1>
<p>Choose Class now lists each layer class's traits with numbers from the rule tables, per ruleset. On the character
screen, holding the right button on the name and class shows the same panel, read-only. Engine-native captures,
1920 × 1080 and 1440 × 1080.</p>
</header>
<main>
<nav id="nav"></nav>
<section>
<div class="sizes" id="sizes"></div>
<figure><img id="shot" alt=""><figcaption id="caption"></figcaption></figure>
<ul class="notes">__NOTES__</ul>
</section>
</main>
<script>
{
const shots = __DATA__;
const sizes = __SIZES__;
let index = 0;
let size = sizes[0];
const nav = document.getElementById('nav');
const img = document.getElementById('shot');
const caption = document.getElementById('caption');
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;',
  "'": '&#39;'}[c]));
let group = '';
let markup = '';
shots.forEach((shot, i) => {
  if (shot.group !== group) {
    group = shot.group;
    markup += '<h2>' + esc(group) + '</h2>';
  }
  markup += '<button data-i="' + i + '">' + esc(shot.title) + '</button>';
});
nav.innerHTML = markup;
document.getElementById('sizes').innerHTML = sizes.map((s) => '<button data-s="' + s + '">' + s.replace('x', ' × ')
  + '</button>').join('');
function show() {
  const shot = shots[index];
  const file = 'shots/' + size + '_' + shot.key + '.jpg';
  img.src = file;
  img.alt = shot.group + ': ' + shot.title + ' at ' + size;
  caption.innerHTML = '<b>' + esc(shot.group) + ' · ' + esc(shot.title) + '</b>' + esc(shot.text)
    + ' <a href="' + file + '" target="_blank" rel="noopener">Full size</a>';
  nav.querySelectorAll('button').forEach((b) => b.setAttribute('aria-current', String(Number(b.dataset.i) === index)));
  document.querySelectorAll('#sizes button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.s === size)));
}
nav.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (b) { index = Number(b.dataset.i); show(); }
});
document.getElementById('sizes').addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (b) { size = b.dataset.s; show(); }
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowDown' || e.key === 'ArrowRight') { index = (index + 1) % shots.length; show(); }
  if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') { index = (index + shots.length - 1) % shots.length; show(); }
});
show();
}
</script>
</body>
</html>
"""

NOTES = [
    'Traits are data: a <code>traits:</code> list on each class of a layer\'s <code>layer.yml</code>, English, '
    'with <code>{placeholders}</code> filled from the bound rule tables (game/rules/ClassTraits.cpp); an entry may '
    'name a ruleset (<code>mmerge</code> or <code>maw</code>). Base and MAW classes have none yet: adding them is a '
    'few YAML lines.',
    'The in-game view is held, not opened: it shows while the right button (a touch screen\'s long press, a pad\'s '
    'X) is held on the name and class of the Stats, Skills or Awards page, and draws nothing while closed.',
    'One drawer for both screens (game/ui/ClassInfoPanel.cpp): Choose Class scrolls it in its column; the character '
    'screen lays it out wide at the same size and shrinks it only when the window is too short.',
    'In game the table lights the character\'s current step and shows no starting-skill marks.',
]


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    data = []
    for group, key, title, text in SHOWN:
        for size in SIZES:
            source = CAPTURES / f'{size}_{key}.png'
            target = SHOTS / f'{size}_{key}.jpg'
            if not source.is_file():
                raise SystemExit(f'missing capture {source}')
            subprocess.run(['convert', str(source), '-quality', '88', str(target)], check=True)
        data.append({'group': group, 'key': key, 'title': title, 'text': text})
    page = PAGE.replace('__DATA__', json.dumps(data, ensure_ascii=False)).replace('__SIZES__', json.dumps(SIZES))
    page = page.replace('__NOTES__', ''.join(f'<li>{note}</li>' for note in NOTES))
    (VIEWER / 'index.html').write_text(page, encoding='utf-8')
    print('wrote', VIEWER / 'index.html', len(data), 'captures x', len(SIZES))


if __name__ == '__main__':
    main()
