#!/usr/bin/env python3
"""Builds the Kore concept page (site/index.html) from kore_data.py and converts the paintings to WebP.

    python3 build_page.py            convert new paintings, write site/index.html
"""
import html
import re
import shutil
from pathlib import Path

from PIL import Image

import baseline_render as R
import kore_data as K

HERE = Path(__file__).resolve().parent
SITE = HERE / 'site'
ART = SITE / 'art'
RAW = HERE / 'art' / 'raw'
PROPOSALS = HERE.parent / 'proposals'
PX = {'px_garden_1': 'garden/art/a1_arrival.webp', 'px_garden_2': 'garden/art/a2_firstleaf.webp',
      'px_empyrean_1': 'empyrean/art/a01_arrival.webp', 'px_empyrean_2': 'empyrean/art/a05_bestiary.webp',
      'px_cataclysm_1': 'cataclysm/art/c01_arrival.webp', 'px_cataclysm_2': 'cataclysm/art/c03_meridian.webp'}


def esc(text):
    return html.escape(str(text), quote=True).replace('&#x27;', '’')


def convert_art():
    ART.mkdir(parents=True, exist_ok=True)
    for png in sorted(RAW.glob('*.png')):
        out = ART / (png.stem + '.webp')
        if out.exists() and out.stat().st_mtime >= png.stat().st_mtime:
            continue
        im = Image.open(png).convert('RGB')
        if im.width > 1536:
            im = im.resize((1536, round(im.height * 1536 / im.width)), Image.LANCZOS)
        im.save(out, 'WEBP', quality=80, method=6)
    for name, src in PX.items():
        out = ART / (name + '.webp')
        if not out.exists():
            shutil.copyfile(PROPOSALS / src, out)
    for png in sorted((HERE / 'views' / 'raw').glob('*.png')):
        out = ART / ('v_' + png.stem + '.webp')
        if out.exists() and out.stat().st_mtime >= png.stat().st_mtime:
            continue
        im = Image.open(png).convert('RGB')
        if im.width > 1280:
            im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
        im.save(out, 'WEBP', quality=80, method=6)
    for png in sorted((HERE / 'views' / 'plans').glob('*.png')):
        if png.stem.startswith(('batch_', 'layout_')) or '_v' in png.stem:
            continue                      # the page shows each map's plan, not the one-camera plans
        out = ART / ('vp_' + png.stem + '.webp')
        if out.exists() and out.stat().st_mtime >= png.stat().st_mtime:
            continue
        Image.open(png).convert('RGB').save(out, 'WEBP', quality=84, method=6)
    for shot in sorted((HERE / 'baseline' / 'systems' / 'captures').glob('*.jpg')):
        out = ART / ('cr_' + shot.stem + '.webp')
        if not out.exists() or out.stat().st_mtime < shot.stat().st_mtime:
            Image.open(shot).convert('RGB').save(out, 'WEBP', quality=82, method=6)


def size_of(ident):
    path = ART / (ident + '.webp')
    if path.exists():
        with Image.open(path) as im:
            return im.size
    return (1536, 1024)


def plate(ident, caption=None, cls=''):
    """A painting with its caption. Missing files are skipped so the page builds while art is still running."""
    if not (ART / (ident + '.webp')).exists():
        return ''
    w, h = size_of(ident)
    cap = caption if caption is not None else K.CAPTIONS.get(ident, '')
    figcap = f'<figcaption>{esc(cap)}</figcaption>' if cap else ''
    return (f'<figure class="plate {cls}"><button type="button" class="zoom" data-full="art/{ident}.webp" '
            f'aria-label="Enlarge: {esc(cap or ident)}"><img src="art/{ident}.webp" width="{w}" height="{h}" '
            f'loading="lazy" alt="{esc(cap or ident)}"></button>{figcap}</figure>')


LEGEND = [
    ('<rect x="3" y="3" width="10" height="10" rx="1.5" transform="rotate(45 8 8)" fill="#c2271d" stroke="#fff"/>', 'Dungeon'),
    ('<circle cx="8" cy="8" r="5.5" fill="#0b1a24" stroke="#5fe0e6" stroke-width="2.6"/>', 'Gate or arrival'),
    ('<path d="M8,1 l2,5 5,.5 -3.8,3.4 1.2,5 -4.4,-2.7 -4.4,2.7 1.2,-5 -3.8,-3.4 5,-.5z" fill="#7a2bc4" stroke="#fff"/>', 'Marked boss'),
    ('<circle cx="8" cy="8" r="4.5" fill="#3b2a1a" stroke="#f2b33d" stroke-width="2.2"/>', 'Cradle'),
    ('<path d="M8,2 l6,10 h-12z" fill="#f4a9c0" stroke="#5a1f33"/>', 'Decanting bank'),
    ('<path d="M1,8 h14" stroke="#8a8f84" stroke-width="2.4" stroke-dasharray="5 3"/><rect x="5" y="5" width="6" height="6" fill="#fbf8ee" stroke="#33402f"/>', 'Monorail and halt'),
    ('<circle cx="8" cy="8" r="4.5" fill="#f2b33d" stroke="#3b2a1a" stroke-width="2"/>', 'Type bed'),
    ('<path d="M8,1 l7,13 h-14z" fill="#a9d6ff" stroke="#0b1a24"/>', 'Web beacon'),
    ('<circle cx="8" cy="8" r="5" fill="#fff3c4" stroke="#f2b33d" stroke-width="2.4"/>', 'The lamp'),
]


def legend_html():
    items = ''.join(f'<li><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true">{g}</svg>{esc(t)}</li>'
                    for g, t in LEGEND)
    return f'<ul class="legend">{items}</ul>'


# ---------------------------------------------------------------------------------------------------------------
# Star chart mock-up
# ---------------------------------------------------------------------------------------------------------------
def chart_svg():
    known = [('Enroth', 'Enroth · Antagarich · Jadame', 130, 280, 13), ('Xeen', 'Cloudside · Darkside', 75, 195, 9),
             ('Chedian', '', 90, 365, 9)]
    o = ['<svg class="chart" viewBox="0 0 430 450" role="img" aria-label="Star chart mock-up: Enroth, Xeen and '
         'Chedian on the left, Hesper cleansed, and the second planet in three states">']
    o.append('<rect width="430" height="450" rx="10" fill="#070a12"/>')
    for x, y in ((40, 60), (200, 40), (380, 90), (300, 420), (60, 430), (410, 250), (180, 120), (240, 380),
                 (25, 300), (350, 160), (150, 420), (400, 400)):
        o.append(f'<circle cx="{x}" cy="{y}" r="1" fill="#9db4c4" opacity=".7"/>')
    o.append('<g stroke="#2c4050" stroke-width="1" fill="none"><path d="M130,280 L75,195 M130,280 L90,365 '
             'M75,195 L90,365"/></g>')
    o.append('<path d="M130,280 L275,195" stroke="#a9d6ff" stroke-width="1.6" opacity=".8"/>')
    o.append('<path d="M275,195 L335,325" stroke="#a9d6ff" stroke-width="1.2" opacity=".55" stroke-dasharray="2 4"/>')
    o.append('<g class="course"><path d="M322,322 Q230,345 147,287" fill="none" stroke="#f2b33d" stroke-width="1.8" '
             'stroke-dasharray="6 5"/><path d="M147,287 l10,-3 -4,9z" fill="#f2b33d"/>'
             '<text x="232" y="352" class="ct" fill="#f2b33d" text-anchor="middle">COURSE SET</text></g>')
    for name, sub, x, y, r in known:
        o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ece6da"/>'
                 f'<text x="{x}" y="{y + r + 14}" class="cn" text-anchor="middle">{esc(name)}</text>')
    o.append('<circle cx="275" cy="195" r="20" fill="#4b4750" stroke="#8a8590" stroke-width="1.5"/>'
             '<text x="275" y="232" class="cn" text-anchor="middle">Hesper</text>'
             '<text x="275" y="245" class="ct" text-anchor="middle" fill="#93a4ad">CLEANSED</text>')
    for key, _, _, _, icon, _, _ in K.CHART_STATES:
        r = 9 if key == 'signal' else 19
        o.append(f'<g class="kstate ks-{key}"><clipPath id="clip-{key}"><circle cx="335" cy="325" r="{r}"/></clipPath>'
                 f'<image href="art/{icon}.webp" x="{335 - r * 1.25}" y="{325 - r * 1.25}" width="{r * 2.5}" '
                 f'height="{r * 2.5}" clip-path="url(#clip-{key})"/>'
                 f'<circle cx="335" cy="325" r="{r}" fill="none" stroke="#bfe6f5" stroke-width="1.2"/></g>')
    o.append('</svg>')
    return ''.join(o)


# ---------------------------------------------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------------------------------------------
def dots(n):
    return (f'<span class="dots" role="img" aria-label="{n} of 5">' + '<i class="on"></i>' * n
            + '<i></i>' * (5 - n) + '</span>')


def section(ident, eyebrow, title, body, lead=''):
    lead_html = f'<p class="lead">{lead}</p>' if lead else ''
    return (f'<section id="{ident}"><header class="sh"><p class="eyebrow">{esc(eyebrow)}</p>'
            f'<h2>{esc(title)}</h2>{lead_html}</header>{body}</section>')


MOCKUP_URL = 'https://claude.ai/artifact/ErKzNnLLbzeWtP2Ewz8CjM'


def first_p(html_text):
    m = re.search(r'<p>(.*?)</p>', html_text, re.S)
    return m.group(1) if m else ''


def ambush_total():
    for head, rows in R.md_tables('combat/AMBUSH_TABLE.md'):
        if head and head[0] == 'Map':
            return rows[-1][1].strip('*')
    return R.ambush_count()


def s_hero():
    n_main, n_opt, _, _ = R.directive_totals()
    rows = sum(1 for k in R.STATS)
    cradles = sum(R.site_counts(k).get('cradle', 0) for k in ('first', 'last'))
    stats_data = [(len(R.OUTDOOR['maps']), 'outdoor maps'), (14, 'dungeons, and the arrival'), (rows, 'monster rows'),
                  (R.breakables_count(), 'things to break'), (ambush_total(), 'ambushes'),
                  (cradles, 'Cradles to plant')]
    stats = ''.join(f'<div><b>{n}</b><span>{esc(t)}</span></div>' for n, t in stats_data)
    return f'''<header class="hero">
<p class="eyebrow">Web of Worlds · planet two · verified baseline, 4 December 2026</p>
<h1>{esc(K.NAME)}</h1>
<p class="epithet">{esc(K.EPITHET)}</p>
<p class="tagline">{esc(K.TAGLINE)}</p>
<div class="hero-grid">
<p class="pitch">Signal II is a frozen moon that is not a moon. The party steps out of a gate onto blue ice under a
black sky, follows a glow on the horizon, and looks <em>down</em> through the hull’s great skylight at a spring
morning. Kore is an Ancient nursery ship: the vessel that grew the creatures of the seeded worlds, sealed under its
own frozen air and left alone for a thousand years. One deck is stuck in spring and one in autumn. The machines still
prune anything out of its bed. Hesper was a world that eats. Kore is a world that grows, and it is just as sure the
party should not be there.</p>
<div class="stats">{stats}</div>
</div>
{plate('k01_look_down', cls='wide')}
</header>'''


def s_web():
    facts = ''.join(f'<div><h3>{esc(h)}</h3><p>{esc(p)}</p></div>' for h, p in K.WEB_FACTS)
    canon = ''.join(f'<tr><td>{esc(a)}</td><td><span class="tag t-{esc(k.split()[0])}">{esc(k)}</span></td>'
                    f'<td>{esc(b)}</td></tr>' for a, k, b in K.CANON)
    states = ''.join(
        f'<button type="button" class="chip{" on" if k == "kore" else ""}" data-chart="{k}" '
        f'aria-pressed="{"true" if k == "kore" else "false"}">{esc(lbl)}</button>'
        for k, lbl, *_ in K.CHART_STATES)
    cards = ''.join(
        f'<div class="chart-card{"" if k == "kore" else " is-hidden"}" data-chartcard="{k}">'
        f'<p class="eyebrow">{esc(status)}</p><h3>{esc(name)}</h3><p>{esc(line)}</p></div>'
        for k, _, name, line, _, status, _ in K.CHART_STATES)
    sources = ' · '.join(f'<a href="{u}">{esc(t)}</a>' for t, u in K.SOURCES)
    n_main, n_opt, _, _ = R.directive_totals()
    body = f'''<div class="cols3 facts">{facts}</div>
<div class="chartwrap" data-state="kore">
<div class="chartbox">{chart_svg()}</div>
<div class="chartside">
<h3>On the star chart</h3>
<p>Hesper’s chart already carries a second signal. Kore takes that place and keeps both of its lines. Once the party
has looked down, the signal gets a name and a dashed course line to Enroth. After the ending the line goes out. Kore
opens with the Web itself, so either planet can be first.</p>
<div class="chips" role="group" aria-label="Star chart state">{states}</div>
{cards}
<p class="small">Counters under the name: Almanacs 0 / 3 · Dungeons 0 / 14 · Directives 0 / {n_main + n_opt} ·
Orchard 0 / 14. Today the chart draws and selects one planet with two states; a second planet, a third state and the
course line are a medium piece of UI work.</p>
</div></div>
<h3 class="sub">What is canon and what Kore adds</h3>
<div class="tablewrap"><table class="tbl"><thead><tr><th>From the series</th><th></th><th>What Kore does with it</th>
</tr></thead><tbody>{canon}</tbody></table></div>
<p class="small">Sources: {sources}. The Fandom wiki refused automated reading, so the summary rests on these and on
the games.</p>'''
    return section('web', 'The grand scheme', 'Where a second planet fits in the Web of Worlds', body,
                   'The old universe is science fiction in a fantasy coat, and its best moments are the ones where '
                   'the coat slips. A second planet should be one of those moments.')


def s_proposals():
    cards = []
    for p in K.PROPOSALS:
        imgs = ''.join(plate(a, '') for a in p['art'])
        flag = '<span class="tag t-win">Chosen</span>' if p['winner'] else ''
        cards.append(f'''<article class="prop{" win" if p["winner"] else ""}">
<div class="prop-art">{imgs}</div>
<p class="eyebrow">{esc(p["anchor"])}</p>
<h3>{esc(p["name"])} <span class="thin">{esc(p["epithet"])}</span> {flag}</h3>
<p>{esc(p["pitch"])}</p>
<p><b>Strongest.</b> {esc(p["strong"])}</p>
<p><b>Weakest.</b> {esc(p["weak"])}</p>
</article>''')
    rows = ''.join(f'<tr><td>{esc(c)}</td><td>{dots(a)}</td><td>{dots(b)}</td><td>{dots(d)}</td>'
                   f'<td class="muted">{esc(n)}</td></tr>' for c, a, b, d, n in K.CRITERIA)
    tot = [sum(r[k] for r in K.CRITERIA) for k in (1, 2, 3)]
    grafts = ''.join(f'<li><span class="tag t-from">from {esc(src)}</span><b>{esc(h)}.</b> {esc(t)}</li>'
                     for src, h, t in K.GRAFTS)
    body = f'''<div class="props">{"".join(cards)}</div>
<h3 class="sub">How they compare</h3>
<div class="tablewrap"><table class="tbl score"><thead><tr><th></th><th>Kore</th><th>Phosphor</th><th>Solstice</th>
<th>Why</th></tr></thead><tbody>{rows}
<tr class="total"><td>Total of 35</td><td>{tot[0]}</td><td>{tot[1]}</td><td>{tot[2]}</td><td></td></tr></tbody></table></div>
<p class="note">All three drafts arrived at the same ending on their own: a world stuck at one hour, and a party
whose reward is that time moves again. That agreement decided the core. Kore carries it best because the cause is
a thing the player can see: a lamp on a rail, stalled above a wall.</p>
<h3 class="sub">What Kore takes from the other two</h3>
<ul class="grafts">{grafts}</ul>
<p class="small">The three drafts in full, each with its own paintings:
<code>level_generation/projects/web_world2/proposals/garden</code>, <code>empyrean</code> and <code>cataclysm</code>.</p>'''
    return section('proposals', 'Three proposals, one winner', 'A garden, a heaven and a stopped apocalypse', body,
                   'Three worlds were drafted in parallel, each held to a different pole so they could not '
                   'converge: living and lush, celestial and mechanical, elemental and surreal.')


CHANGED_MOST = [
    ('Fourteen Cradles, one beside every monorail halt', 'The concept scattered 21 with waits of two to five days. '
     'Now a tree bears four fruit and ripens in one day: plant on the way into a dungeon, eat on the way out.'),
    ('No Fly on Kore', 'The party walks, with Fleet Foot in Fly’s place (the engine already has the switch). Handcars '
     'run from the first minute between halts the party has reached, three Web beacons shorten the way back, and '
     'walking into the gate ring takes the party home for nothing.'),
    ('Rooms sized against Hesper', 'Hesper’s 440 rooms were measured: the median fight room is 896 wide. Kore’s '
     'minimum is 1,280, with boss rooms of 3,072 to 4,096. Seven rooms that read as corridors became halls; one '
     'corridor is left on all of Kore.'),
    ('Every monster has numbers', 'All rows sit on Hesper’s own level curves. Five relation groups, capped spawners, '
     'and a rule for what happens when one side kills the other’s boss.'),
    ('The ending', 'A map has one lighting bake, so the lamp cannot cross the sky. The Lantern turns it down in its '
     'dock: it dims at dusk and brightens at dawn. The first night still happens.'),
    ('Bodies checked against the real models', 'Treants have no walk clip, so they are rooted. Griffins keep two '
     'wings. The first hydra has five heads and two burnt stumps. Every body is a file in Kore’s own package: '
     'nothing needs MM9 or Xeen to be mounted.'),
    ('Experience', 'Kills and Directives together pay one party member 98 % of what Hesper pays, stage by stage.'),
    ('Revision 2: two outdoor maps', 'Firstleaf and Lastleaf are the two outdoor maps. The hull is now the arrival, '
     'an indoor map open to the sky, with the look down built the easier indoor way.'),
    ('The second panel: sixteen more rulings', 'Five fresh deciders ruled on every open question and converged '
     '(K-15 to K-30). Outdoor destructibles get their engine work before the second slice. The decks stay at their '
     'size and diving stays indoors. Everything breakable carries one mark, the ship\u2019s own fault tag. Proofs '
     'run first on two throwaway maps. Hesper gets the free way home.'),
    ('Revision 2: breaking, diving, ambushes', 'Breakable geometry on every map, three places to dive, and an '
     'authored ambush table in the manner of Verhoffin Ruins: slabs that drop monsters through the ceiling, walls '
     'that burst, cells that open, water that rises.'),
]


def s_decisions():
    tables = R.md_tables('../DECISIONS.md')
    head, rows = tables[0]
    krows = ''.join(f'<tr><td class="num"><b>{esc(r[0])}</b></td><td><b>{esc(r[2])}</b></td><td>{esc(r[3])}</td>'
                    f'<td class="muted">{esc(r[4])}</td></tr>' for r in rows)
    changed = ''.join(f'<li><b>{esc(h)}.</b> {esc(t)}</li>' for h, t in CHANGED_MOST)
    flags = len(tables[1][1]) if len(tables) > 1 else 0
    body = f'''<div class="cols3">
<div><h3>Two panels of five deciders</h3><p>Independent agents ruled on the open questions, each from one angle:
the player, production, the series, systems and balance, the engine. The second panel also saw each other’s
answers and converged. The majority is recorded with the dissent.</p></div>
<div><h3>Three lanes</h3><p>Combat, world and dungeons, and systems each read the real code and data, fixed what did
not hold and filled in what the concept left open. Nothing was built or run.</p></div>
<div><h3>Two passes, then a revision</h3><p>Each lane read the other two and conformed, in order, so seed counts,
door sizes and boss rooms agree. The user then read the baseline and asked for four more things (rulings K-11 to
K-14: two outdoor maps, breakable geometry, swimming, surprise encounters), and the lanes revised again.</p></div>
</div>
<h3 class="sub">Rulings</h3>
<div class="tablewrap"><table class="tbl"><thead><tr><th></th><th>Topic</th><th>Ruling</th><th>Source</th></tr></thead>
<tbody>{krows}</tbody></table></div>
<h3 class="sub">What the passes changed most</h3>
<ul class="enc changed">{changed}</ul>
{R.doc('Every change to the concept, with its reason: world and dungeons', R.md_file('world/CHANGES.md'))}
{R.doc('Every change to the concept, with its reason: combat', R.md_file('combat/CHANGES.md'))}
{R.doc('Every change to the concept, with its reason: systems', R.md_file('systems/CHANGES.md'))}'''
    return section('decisions', 'From concept to baseline', 'Decided, then checked against the engine', body,
                   'Kore was chosen on 4 December. Everything below this point is the verified baseline: what is '
                   'on each map, how strong it is, what the party can touch, and what has to be built.')


def s_why():
    why = ''.join(f'<div><h3>{esc(h)}</h3><p>{esc(p)}</p></div>' for h, p in K.WHY_GO)
    lines = ''.join(f'<li><span class="where">{esc(w)}</span><q>{esc(t)}</q></li>' for w, t in K.LANTERN_LINES)
    body = f'''<div class="cols3">{why}</div>
<div class="split">
<div><h3 class="sub">No friendly faction, by design</h3>
<p>Nobody on Kore can be talked to. There are two sides and the party belongs to neither: the Gardeners, who prune
whatever is out of place, and the stock, which has had a thousand years to get out of place. They fight each other
wherever they meet. The Lantern is the only voice on the party’s side, and it issues Directives that complete
themselves where they happen, as on Hesper.</p>
<p>After the ending the Gardeners stand down and go back to their work around the party. That is as close to a
friendly faction as Kore gets, and it costs one relations row.</p></div>
<div><h3 class="sub">The Lantern, and the ship</h3><ul class="quotes">{lines}</ul></div>
</div>'''
    return section('why', 'Why', 'Why Kore exists, and why the party goes', body,
                   'Somebody had to grow what the Ancients scattered. And when a world is burnt, somebody has to '
                   'come and replant it.')


def s_look():
    senses = ''.join(f'<div><h3>{esc(h)}</h3><p>{esc(p)}</p></div>' for h, p in K.SENSES)
    sw = ''.join(f'<div class="sw"><i style="background:{c}"></i><div><b>{esc(n)}</b><span>{c} · {esc(u)}</span></div>'
                 f'</div>' for n, c, u in K.PALETTE)
    do = ''.join(f'<li>{esc(x)}</li>' for x in K.DO)
    dont = ''.join(f'<li>{esc(x)}</li>' for x in K.DONT)
    homm = ''.join(f'<tr><td>{esc(a)}</td><td class="muted">{esc(b)}</td><td>{esc(c)}</td></tr>' for a, b, c in K.HOMM)
    body = f'''<div class="cols3">{senses}</div>
<div class="swatches">{sw}</div>
<div class="split"><div><h3 class="sub">Do</h3><ul class="ticks">{do}</ul></div>
<div><h3 class="sub">Leave out</h3><ul class="crosses">{dont}</ul></div></div>
<h3 class="sub">The Heroes towns behind it</h3>
<div class="tablewrap"><table class="tbl"><thead><tr><th>Town</th><th>Its line-up</th><th>On Kore</th></tr></thead>
<tbody>{homm}</tbody></table></div>'''
    return section('look', 'The look', 'A garden with a ceiling', body,
                   'Hesper was dark and lit from below. Kore is bright and lit from one lamp that never moves. What '
                   'keeps it from being one more green fantasy valley is that the sky is visibly built.')


def s_skies():
    held = ''.join(f'''<article class="sky">{plate(s["art"], "")}
<p class="eyebrow">{esc(s["preset"])} · {esc(s["hour"])}</p><h3>{esc(s["name"])}</h3><p>{esc(s["text"])}</p>
<p class="muted"><b>Weather.</b> {esc(s["weather"])}</p></article>''' for s in K.SKIES)
    after = ''.join(f'<article class="sky">{plate(a, "")}<h3>{esc(h)}</h3><p>{esc(t)}</p></article>'
                    for a, h, t in K.AFTER)
    body = f'''<div class="cols3 skies">{held}</div>
<div class="callout"><h3>One lamp, two hours</h3><p>The lamp stalled above the Season Lock, the wall between the two
decks. Seen from Firstleaf it is low in the east: morning. Seen from Lastleaf it is low in the west: late afternoon.
The party walks into the light on one deck and out of it on the other, and the four seasons end up as four places:
winter on the hull, spring and autumn on the decks, and Midsummer where the lamp itself hangs. The game’s clock and
calendar keep running underneath, so rest, buffs and Cradles work as everywhere; only the sky is held. Holding a map
at one hour is a small engine change.</p></div>
<h3 class="sub">After the ending, the year turns</h3>
<div class="cols3 skies">{after}</div>
{R.doc('Held time and light, in full', R.md_section('world/outdoor.md', r'^## Held time'))}
{R.doc('Sky, weather and mist, map by map', R.md_section('world/outdoor.md', r'^## Sky, weather'))}'''
    return section('skies', 'Skies and weather', 'Held at one hour until the party frees it', body)


def extras(key, name):
    """Breakables, water and ambushes of one map, as collapsible tables."""
    out = []
    amb = R.ambush_section(name)
    if amb:
        out.append(R.doc(f'Ambushes: {name}', amb))
    brk = R.breakables_table(key)
    if brk:
        out.append(R.doc(f'Things to break: {name}', brk, f'{R.breakables_count(key)} in all'))
    wat = R.water_table(key)
    if wat:
        out.append(R.doc(f'Where the party swims and dives: {name}', wat))
    return ''.join(out)


def s_arrival(m):
    d = R.DUNGEON_BY_ID['R00']
    enc = ''.join(f'<li><b>{esc(h)}.</b> {esc(t)}</li>' for h, t in m['encounters'])
    arts = [a for a in m['art'] if (ART / (a + '.webp')).exists()]
    gallery = ''.join(plate(a, cls='wide' if k == 0 else '') for k, a in enumerate(arts))
    t = R.TOTALS.get(d['name'], {})
    tally = (f'<p class="route"><b>{esc(t.get("Total", ""))}</b> monsters: {esc(t.get("Gardeners", ""))} Gardeners, '
             f'{esc(t.get("Stock and herd", ""))} stock, {esc(t.get("Bosses", ""))} marked. Kill experience '
             f'{esc(t.get("Kill XP", ""))}.</p>') if t else ''
    atlas = plate(m['atlas'], 'Painted when the Rind was still an outdoor map. The places are the same; the walls '
                              'between them are new.')
    rooms = R.doc('Rooms and sizes', R.room_table(d) + '<ul class="enc needs">' + R.needs_list(d) + '</ul>')
    return f'''<article class="map" id="map-rind" style="--key:{m["colour"]}">
<header class="maphead"><p class="eyebrow">{esc(d["stem"])} · the arrival · {esc(m["season"])} · {esc(m["hour"])} · {esc(m["size"])}</p>
<h3>{esc(m["name"])}</h3><p class="lead">{esc(m["summary"])}</p></header>
<div class="mapgrid">
<figure class="sketch"><div class="planwrap">{R.plan_svg(d)}</div><figcaption>Floor plan to scale, north up. Hover a
room for its size. The view room is the well under the Skylight.</figcaption></figure>
<div class="atlas">{atlas}</div>
</div>
<div class="split">
<div><h4>Layout</h4><p>{esc(m["layout"])}</p>
<p><b>The moment.</b> {esc(d["set_piece"])}</p></div>
<div><h4>What happens here</h4><ul class="enc">{enc}</ul></div>
</div>
{tally}
{rooms}
{R.doc('Which monsters in which court', R.placement_table('kr_rind'))}
{extras('R00', d['name'])}
<div class="gallery">{gallery}</div>
</article>'''


def s_deck(m):
    w = R.OUTDOOR['maps'][m['key']]
    terrain = ''.join(f'<li>{esc(t)}</li>' for t in m['terrain'])
    enc = ''.join(f'<li><b>{esc(h)}.</b> {esc(t)}</li>' for h, t in m['encounters'])
    arts = [a for a in m['art'] if (ART / (a + '.webp')).exists()]
    gallery = ''.join(plate(a, cls='wide' if k == 0 else '') for k, a in enumerate(arts))
    atlas = plate(m['atlas'], 'Painted from the first layout sketch; the halts and Cradles have since moved.')
    t = R.TOTALS.get(w['name'], {})
    counts = R.site_counts(m['key'])
    tally = (f'<p class="route"><b>{esc(t.get("Total", ""))}</b> monsters over a full visit: '
             f'{esc(t.get("Gardeners", ""))} Gardeners, {esc(t.get("Stock and herd", ""))} stock and herd, '
             f'{esc(t.get("Bosses", ""))} marked. Kill experience {esc(t.get("Kill XP", ""))}.</p>') if t else ''
    stem = w['stem'].replace('.odm', '')
    return f'''<article class="map" id="map-{m["key"]}" style="--key:{m["colour"]}">
<header class="maphead"><p class="eyebrow">{esc(w["stem"])} · {esc(m["season"])} · {esc(m["hour"])} · {esc(m["size"])}</p>
<h3>{esc(m["name"])}</h3><p class="lead">{esc(m["summary"])}</p></header>
<div class="mapgrid">
<figure class="sketch">{R.map_svg(m["key"], m)}<figcaption>Layout from the world lane’s data, north up. Hover a pin
for its name. {counts.get("halt", 0)} halts, {counts.get("cradle", 0)} Cradles, {counts.get("bank", 0)} decanting
banks.</figcaption></figure>
<div class="atlas">{atlas}</div>
</div>
{legend_html()}
<div class="split">
<div><h4>Layout</h4><p>{esc(m["layout"])}</p>
<h4>Ground</h4><ul class="chipslist">{terrain}</ul></div>
<div><h4>Out in the open</h4><ul class="enc">{enc}</ul></div>
</div>
{tally}
{R.doc('Which monsters where: ' + m["name"], R.placement_table(stem))}
{extras(m["key"], w["name"])}
{R.doc('How the four edges are closed, and what the party sees there', R.edges_table(m["key"]))}
<div class="gallery">{gallery}</div>
</article>'''


def s_maps():
    arrival = ''.join(s_arrival(m) for m in K.MAPS if m['key'] not in R.OUTDOOR['maps'])
    decks = ''.join(s_deck(m) for m in K.MAPS if m['key'] in R.OUTDOOR['maps'])
    toggles = '''<div class="chips" role="group" aria-label="Sketch layers">
<label class="chip on"><input type="checkbox" checked data-layer="zones"> Area names</label>
<label class="chip on"><input type="checkbox" checked data-layer="cradles"> Cradles</label>
<label class="chip on"><input type="checkbox" checked data-layer="banks"> Decanting banks</label>
<label class="chip on"><input type="checkbox" checked data-layer="rail"> Monorail</label></div>'''
    tr = R.OUTDOOR['travel']
    body = f'''<p class="route"><b>The route is a line.</b> Gate <span>→</span> the Rind <span>→</span> the Lock
<span>→</span> Firstleaf <span>→</span> the Season Lock <span>→</span> Lastleaf <span>→</span> the Sun Rail
<span>→</span> Midsummer. Three Almanacs gate it: Spring’s opens the Season Lock, and all three open the Sun Rail.</p>
<div class="cols3">
<div><h3>Two outdoor maps</h3><p>Firstleaf and Lastleaf, both on a {R.SIDE}-cell grid: walls
{R.num(round((R.WALLS[1] - R.WALLS[0]) * 512))} units apart, {((R.WALK[1] - R.WALK[0]) / 113) ** 2:.2f} times the ground of a 160 map, and still no spot
farther than {(R.WALLS[1] - R.WALLS[0]) / 2:g} cells from a wall, so each deck reads as a room in a ship (K-33). The
format allows up to 256; no {R.SIDE} map has been built yet, so slice 0 builds and bakes one first. The hull is the
arrival: an indoor map open to the sky.</p></div>
<div><h3>On foot, by handcar</h3><p>There is no Fly on Kore: Fly, its scrolls and potions become Fleet Foot for the
whole world. A deck is about {round((R.WALLS[1] - R.WALLS[0]) * 512 / 768)} seconds across at a run and no site is more than {tr["max_cells_to_halt"]} cells
from one of its seven halts. A halt wakes when the party first reaches it; its handcar then carries the party to
any other woken halt.</p></div>
<div><h3>Getting home</h3><p>Three Web beacons: the gate, Firstleaf’s terrace and Lastleaf’s Lock halt. Walking into
the gate ring or a lit beacon lamp sends the party to a finished campaign’s capital, without spell points.</p></div>
</div>
{arrival}
{toggles}{decks}
{R.doc('The outdoor format, checked: bounds, borders, speeds', R.md_section('world/outdoor.md', r'^## The format, checked'))}
{R.doc('The look down: one deck miniature for five views', R.md_section('world/outdoor.md', r'^## The look down'))}
{R.doc('Vegetation and the performance budget', R.md_section('world/outdoor.md', r'^## Vegetation') + R.md_section('world/outdoor.md', r'^## Performance budget'))}
{R.doc('Landmarks: what each is made of', R.md_section('world/outdoor.md', r'^## Landmarks'))}'''
    return section('maps', 'The arrival and two decks', 'Winter outside, spring and autumn within', body,
                   'The hull is the way in; the two decks are the outdoor maps. Same grid as Hesper: 512 units to '
                   'a cell. Every zone, site, room and edge below comes from the world lane’s data.')


def s_verbs():
    rules = R.BREAK['rules']
    starred = ''.join(f'<li><span class="where">{esc(mp)}</span><b>{esc(title)}.</b> {esc(text)}</li>'
                      for mp, title, text in R.ambush_starred())
    dive_maps = [k for k in R.water_maps() if k in R.DUNGEON_BY_ID]
    waters = ''.join(R.doc(f'{R.DUNGEON_BY_ID[k]["name"]}: where the party dives', R.water_table(k)) for k in dive_maps)
    water_names = ', '.join(R.DUNGEON_BY_ID[k]['name'] for k in dive_maps)
    n_all, n_in = R.breakables_count(), R.breakables_count(built='indoor')
    tells = rules.get('tells', {})
    tell_rows = ''
    if isinstance(tells, dict):
        tell_rows = ''.join(f'<tr><td><b>{esc(str(k).capitalize())}</b></td><td>{esc(v)}</td></tr>'
                            for k, v in tells.items())
    fair = rules.get('ambush_fair', '')
    if isinstance(fair, list):
        fair = '<ul class="enc">' + ''.join(f'<li>{esc(x)}</li>' for x in fair) + '</ul>'
    else:
        fair = f'<p>{esc(fair)}</p>'

    def rule_text(key):
        v = rules.get(key, '')
        return ' '.join(v) if isinstance(v, list) else str(v)
    body = f'''<div class="cols3">
<div><h3>Break</h3><p><b>{n_all}</b> breakable things across the seventeen maps: walls, floor and ceiling slabs,
panes, ice, hedges, tubes, drawers, comb cells. They open short cuts and secrets, change fights, and set off
ambushes. {n_in} are indoor destructibles, which the engine fully supports.</p></div>
<div><h3>Dive</h3><p>The party swims and dives in {len(dive_maps)} places: {esc(water_names)}. Breath lasts fifteen
seconds under water. Blows and spells work down there; bows do not.</p></div>
<div><h3>Be ambushed</h3><p><b>{ambush_total()}</b> authored ambushes, in the manner of Verhoffin Ruins: slabs that
drop monsters through the ceiling, walls that burst, cells that open, things that thaw, water that rises. Nearly
all of them are a room’s own monsters started out of sight.</p></div>
</div>
<h3 class="sub">The ones meant to be remembered</h3>
<ul class="quotes starred">{starred}</ul>
<h3 class="sub">Ambushes by map</h3>
{R.ambush_summary()}
<div class="callout"><h3>Fair, every time</h3>{fair}</div>
<div class="tablewrap"><table class="tbl compact"><thead><tr><th>Kind</th><th>Its tell</th></tr></thead>
<tbody>{tell_rows}</tbody></table></div>
{R.doc('The whole ambush table: who waits, what the player sees, why it is fair, how it is scripted', R.md_file('combat/AMBUSH_TABLE.md'))}
<h3 class="sub">Breaking things</h3>
<p>{esc(rule_text("breaking"))}</p>
<p class="note">{esc(rule_text("outdoors"))} This was checked three times against the code, because it had
been taken as already supported: the outdoor path exists but is dormant. The engine work is ruled in (K-15), about
four to five days, before the second slice.</p>
<p class="small">Each map’s breakables are listed under that map and under each dungeon.</p>
<h3 class="sub">Swimming and diving</h3>
<p>{esc(rule_text("swimming"))}</p>
<p class="muted">{esc(rule_text("no_swimming_outdoors"))}</p>
{waters}
{R.doc('Rules for a swimming party, and the monsters in the water', R.md_section('combat/abilities.md', r'^## 9[.]'))}'''
    return section('verbs', 'Break, dive, be ambushed', 'Three things Kore asks of the party that Hesper did not',
                   body, 'Added in the second revision, after the user read the baseline.')


def s_tiles():
    cards = ''.join(f'''<article class="tile">{plate(a, "")}
<h3>{esc(n)}</h3><p class="eyebrow">{esc(where)}</p><p>{esc(text)}</p>
<p class="muted"><b>Uses.</b> {esc(uses)}</p></article>''' for n, a, where, text, uses in K.TILESETS)
    return section('tiles', 'Tile sets', 'Seven sets, each a different material', f'<div class="tiles">{cards}</div>',
                   'Hesper had two families, hive and alloy. Kore\'s dungeons are told apart by what the walls '
                   'are made of.')


def boss_for(name):
    for b, s in R.boss_rows():
        if b['name'].lower() == str(name).lower() or str(name).lower() in b['name'].lower():
            return b, s
    return None, {}


def s_dungeons():
    names = {m['key']: m['name'] for m in K.MAPS}
    concept = {d['id']: d for d in K.DUNGEONS}
    cards = []
    for d in R.DUNGEONS['dungeons']:
        if d['id'] not in concept:
            continue
        k = concept[d['id']]
        size = {'S': 'Small', 'M': 'Medium', 'L': 'Big'}[d['size']]
        b, s = boss_for(d['boss'])
        fight = R.md_section('combat/bosses.md', re.escape(str(d['boss'])))
        boss_line = first_p(fight) or esc(k['bossnote'])
        stat = f' <span class="muted">Level {b["level"]}, {esc(s.get("HP", ""))} HP.</span>' if b else ''
        relic = ''
        if b and (b.get('drops') or {}).get('relic') in R.ITEMS['items']:
            relic = f'<p class="muted"><b>Leaves.</b> {esc(R.ITEMS["items"][b["drops"]["relic"]]["name"])}</p>'
        t = R.TOTALS.get(d['name'], {})
        tally = f'{esc(t.get("Total", ""))} monsters, {esc(t.get("Kill XP", ""))} experience' if t else ''
        late = ' <span class="tag t-small">optional, built last</span>' if d['id'] in ('D07', 'D11') else ''
        arena = d.get('arena', {})
        arena_txt = ''
        if arena.get('clear'):
            arena_txt = (f'<p class="muted"><b>Boss room.</b> {R.num(arena["clear"][0])} by {R.num(arena["clear"][1])} '
                         f'clear, ceiling {R.num(arena.get("ceiling", ""))}. {esc(arena.get("features", ""))}</p>')
        stem = d['stem'].replace('.blv', '')
        cards.append(f'''<article class="dng" data-map="{k["map"]}" data-size="{d["size"]}">
{plate(k["art"], "")}
<div class="dng-body">
<p class="eyebrow"><span class="did">{d["id"]}</span> {esc(names[k["map"]])} · {size} · {esc(d["tiles"])}</p>
<h3>{esc(d["name"])}{late}</h3>
<p>{esc(k["what"])}</p>
<p><b>The moment.</b> {esc(d["set_piece"])}</p>
<p><b>{esc(d["boss"])}.</b> {boss_line}{stat}</p>
{relic}
<div class="planwrap">{R.plan_svg(d)}</div>
<p class="small"><b>Big rooms.</b> {R.big_rooms(d)}{" · " + tally if tally else ""}</p>
{arena_txt}
{R.doc('Rooms and sizes', R.room_table(d) + '<ul class="enc needs">' + R.needs_list(d) + '</ul>')}
{R.doc('Which monsters in which room', R.placement_table(stem))}
{extras(d['id'], d['name'])}
{R.doc('The fight in full', fight) if fight else ''}
</div></article>''')
    n = {key: sum(1 for d in R.DUNGEONS['dungeons'] if d['size'] == key and d['id'] in concept) for key in 'SML'}
    filters = [('all', f'All {len(cards)}')] + [(m['key'], m['name']) for m in K.MAPS] + \
              [('S', f'Small · {n["S"]}'), ('M', f'Medium · {n["M"]}'), ('L', f'Big · {n["L"]}')]
    chips = ''.join(f'<button type="button" class="chip{" on" if key == "all" else ""}" data-dfilter="{key}" '
                    f'aria-pressed="{"true" if key == "all" else "false"}">{esc(t)}</button>' for key, t in filters)
    r = R.DUNGEONS['rules']
    sizes = f'''<div class="tablewrap"><table class="tbl compact sizes"><thead><tr><th></th><th>Hesper, measured (440 rooms)</th>
<th>Kore, minimum</th></tr></thead><tbody>
<tr><td><b>Fight room, shorter side</b></td><td>896 at the median; three in ten are 640 or less</td><td>{R.num(r["fight"]["short"])}, and {r["fight"]["area"] / 1e6:.1f} M of floor</td></tr>
<tr><td><b>Fight room ceiling</b></td><td>640 at the median; half are lower</td><td>{R.num(r["fight"]["height"])} at the least; big rooms far higher</td></tr>
<tr><td><b>Corridor</b></td><td>400 wide, up to 4,576 long; 110 of them</td><td>{R.num(r["corridor"]["width"])} wide, no run longer than {R.num(r["corridor"]["max_run"])}; one on all of Kore</td></tr>
<tr><td><b>Door</b></td><td>256 wide, 288 high at the median</td><td>{R.num(r["door"]["width"])} by {R.num(r["door"]["height"])}; wider wherever a large body passes</td></tr>
<tr><td><b>Boss room, shorter side</b></td><td>1,236 to 2,072 in the small dungeons; 3,456 at the Brood Throne</td><td>{R.num(r["arena"]["S"]["short"])} small, {R.num(r["arena"]["M"]["short"])} medium, {R.num(r["arena"]["L"]["short"])} big</td></tr>
</tbody></table></div>'''
    key = '''<ul class="legend flowkey"><li><i class="fk pr-entry"></i>Way in</li><li><i class="fk pr-big"></i>Big room</li>
<li><i class="fk pr-fight"></i>Fight room</li><li><i class="fk pr-arena"></i>Boss room</li><li><i class="fk pr-side"></i>Side room</li>
<li><i class="fk pr-vista"></i>View</li></ul>'''
    body = f'''<h3 class="sub">Roomier than Hesper, by measurement</h3>
<p>Some of Hesper’s dungeons felt cramped. The world lane measured all of them, found where the feeling comes from
(long narrow corridors, small fight rooms, doors narrower than the monsters) and set Kore’s minimums above
three quarters of Hesper’s rooms. A checker enforces them on all fourteen plans.</p>
{sizes}
{R.doc('Hesper measured, in full', R.md_section('world/dungeons.md', r'^## Hesper measured'))}
{R.doc('Kore’s minimums and the reasons', R.md_section('world/dungeons.md', r'^## Kore.s minimums'))}
{R.doc('Can Map Studio build it?', R.md_section('world/dungeons.md', r'^## Can Map Studio build it'))}
<div class="chips" role="group" aria-label="Filter dungeons">{chips}</div>{key}
<p class="small">Floor plans are drawn to scale from the room list. Stacked rooms overlap in a plan; hover a room
for its size.</p>
<div class="dngs">{"".join(cards)}</div>'''
    return section('dungeons', 'Dungeons', 'Fourteen, and no two built of the same thing', body,
                   'Three small, eight medium, three big. Each has one moment the player will describe to someone '
                   'else, and a boss whose trick is in the room, not in its numbers.')


VIEW_GROUPS = [('decks', 'The decks'), ('rind', 'The Rind, D01 to D03'), ('spring', 'Spring: D04 to D07'),
               ('autumn', 'Autumn: D08 to D12'), ('summer', 'Midsummer: D13, D14')]


def view_group(key):
    if key in ('first', 'last'):
        return 'decks'
    if key in ('rind', 'd01', 'd02', 'd03'):
        return 'rind'
    n = int(key[1:])
    return 'spring' if n <= 7 else 'autumn' if n <= 12 else 'summer'


def s_views():
    import importlib.util
    spec = importlib.util.spec_from_file_location('make_views', HERE / 'views' / 'make_views.py')
    MV = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(MV)
    views = MV.load_views()
    if not views:
        return ''
    by_map = {}
    for v in views:
        by_map.setdefault(v['map'], []).append(v)
    order = sorted(by_map, key=lambda s: (s not in MV.DECKS, MV.map_key(by_map[s][0]) != 'rind',
                                          MV.map_title(s)))
    arts, painted = [], 0
    for stem in order:
        vs = by_map[stem]
        key = MV.map_key(vs[0])
        figs, n = [], 0
        for v in vs:
            ident = 'v_' + v['id']
            if v.get('kind') == 'atlas':
                label, cam = 'Atlas', 'Overhead, north up.'
            else:
                n += 1
                at, yaw, pitch = MV.camera(v)
                where = (f'cell ({at[0]}, {at[1]})' if MV.is_deck(v) else f'room {v.get("room")}, at ({R.num(at[0])}, '
                         f'{R.num(at[1])})')
                label = str(n)
                cam = f'Camera {n}: {where}, eye {R.num(at[2])}, looking {MV.compass(yaw)}.'
            checks = ''.join(f'<li>{esc(c)}</li>' for c in v.get('checks') or [])
            info = (f'<details class="doc"><summary>Camera, must show, how it is built</summary><p class="small">'
                    f'{esc(cam)}</p><ul class="small">{checks}</ul><p class="small"><b>Built.</b> '
                    f'{esc(" ".join(str(v.get("built", "")).split()))}</p></details>')
            if (ART / (ident + '.webp')).exists():
                painted += 1
                fig = plate(ident, f'{label} · {v.get("title", v["id"])}')
            else:
                fig = (f'<figure class="plate"><div class="vmiss">{label} · {esc(v.get("title", v["id"]))}<br>'
                       f'<span class="muted">painting not made yet</span></div></figure>')
            figs.append(f'<div class="vcell">{fig}{info}</div>')
        plan = plate('vp_' + key, 'Every camera of this map, numbered as the paintings') if key else ''
        arts.append(f'''<article class="vmap" data-vgroup="{view_group(key)}">
<h3>{esc(MV.map_title(stem))} <span class="muted small">{len(vs)} views · <code>views/tours/{key}.tour.yml</code></span></h3>
<div class="vgrid"><div class="vcell vplan">{plan}</div>{"".join(figs)}</div></article>''')
    chips = [('all', f'All {len(views)}')] + VIEW_GROUPS
    chip_html = ''.join(f'<button type="button" class="chip{" on" if k == "all" else ""}" data-vfilter="{k}" '
                        f'aria-pressed="{"true" if k == "all" else "false"}">{esc(t)}</button>' for k, t in chips)
    body = f'''<p>On Hesper, what calibrated the built maps best was a painting of each part beside a capture of the
same part from the same camera. Kore has that from the start: every deck and every dungeon has paintings drawn
from the baseline itself (its rooms, heights, sites and light), each from a camera the game can stand at, with a
60-degree lens like the game’s. The cameras go into each map’s tour on its first build and never move; every round
of map work ends with the sheet, painting left and game right. Where one of these and an earlier concept painting
disagree, this one wins.</p>
<p class="small">{painted} of {len(views)} painted. The index the lanes read: <code>kore/views/README.md</code>; the
lists: <code>views/decks.yml</code>, <code>dungeons_a.yml</code>, <code>dungeons_b.yml</code>; the format:
<code>views/SPEC.md</code>.</p>
<div class="chips" role="group" aria-label="Filter views">{chip_html}</div>
{"".join(arts)}'''
    return section('views', 'Intended views', 'What each part should look like, from the camera that judges it', body,
                   'Paintings of every outdoor map and dungeon, drawn from the baseline from cameras in the game.')


def s_bestiary():
    c = R.body_counts()
    chips = ''.join(f'<button type="button" class="chip{" on" if key == "all" else ""}" data-bfilter="{key}" '
                    f'aria-pressed="{"true" if key == "all" else "false"}">{esc(t)}</button>'
                    for key, t in [('all', 'All'), ('gardeners', 'Gardeners'), ('stock', 'Stock'), ('herd', 'Herds'),
                                   ('reskin', f'Reskins · {c.get("reskin", 0)}'),
                                   ('attach', f'New parts · {c.get("attach", 0)}'),
                                   ('mesh', f'New mesh · {c.get("mesh", 0)}'), ('new', f'New bodies · {c.get("new", 0)}')])
    missiles = ''.join(f'<li>{esc(k)}</li>' for k in R.MONSTERS.get('missiles', {}))
    body = f'''<div class="split">
<div><h3 class="sub">Two sides, and the party is neither</h3>
<p><b>The Gardeners</b> are the ship’s tending machines: bone-white shells, verdigris tools, one cyan eye, and a
calm voice. Most are rigid bodies, modelled by hand and animated by turning parts.</p>
<p><b>The stock</b> is what the ship grew: the first of every kind, in the colours it was bred in. Its bosses are
holotypes, the one specimen a species was described from.</p>
<p>They are hostile to each other, and a monster attacks whichever enemy is nearest, so a fight on Kore usually has
three sides. A monster’s kill gives the party no experience but leaves the corpse and its loot; a boss killed by the
other side still completes its Directive and keeps its relic in the corpse.</p>
<p>Three smaller groups round it out: <b>herds</b> that graze and fight only when attacked, <b>decanting banks</b>
that the Gardeners never touch, and <b>gleaners</b>, crows hostile only to a party carrying seeds.</p></div>
<div>{plate('b01_gardeners')}</div></div>
<div class="cols2">{plate('b02_spring_stock')}{plate('b03_autumn_stock')}</div>
<p class="small">The paintings are the first concept. The body audit changed some of them: treants are rooted,
griffins keep two wings, the first hydra has five heads and two burnt stumps.</p>
<div class="chips" role="group" aria-label="Filter bestiary">{chips}</div>
{R.bestiary_table()}
<p class="route"><b>{len(R.STATS)}</b> monster rows in all, on Hesper’s own curves for health, armour, damage and
experience. Bodies: <b>{c.get("reskin", 0)}</b> plain reskins, <b>{c.get("attach", 0)}</b> reskins with new parts,
<b>{c.get("mesh", 0)}</b> new meshes on existing rigs, <b>{c.get("new", 0)}</b> new bodies. Every body is a file in
Kore’s own package, built from the other world’s source, so nothing needs MM9 or Xeen to be mounted.</p>
{R.doc('Every monster row with its numbers', R.md_file('combat/ROWS.md'))}
{R.doc('What each family does, in engine terms', R.md_section('combat/abilities.md', r'^## 3\\. Abilities by family'))}
{R.doc('New projectiles and effects', R.md_section('combat/abilities.md', r'^## 4\\. New projectiles'))}
{R.doc('Three sides: who gets the loot, the experience and the credit', R.md_section('combat/abilities.md', r'^## 6\\. Three sides'))}
{R.doc('Bodies: which reuses are true reskins', R.md_section('combat/abilities.md', r'^## 2\\. Bodies'))}
<h3 class="sub">Bosses and marked hunts</h3>
<div class="cols2">{plate('b04_wardens')}{plate('b05_husbandman')}</div>
{R.boss_table()}
<p class="small">New projectiles: </p><ul class="chipslist">{missiles}</ul>'''
    return section('bestiary', 'Bestiary', 'Beasts in show colours, machines with shears', body,
                   'Which monsters, how strong, and what they do. Where each one stands is under its map and its '
                   'dungeon.')


CAPTURES = [
    ('cr_01_empty', 'An empty Cradle. The hover text names it.'),
    ('cr_02_plant', 'One click: what a Cradle is, and a button for each seed the party carries.'),
    ('cr_04_noseed', 'With no seed, the box still explains what is missing.'),
    ('cr_05_planted', 'Planted. The Lantern says what happens next, once.'),
    ('cr_06_growing', 'A growing tree, clicked: its kind and the time left.'),
    ('cr_07_ripe', 'Ripe.'),
    ('cr_08_eat', 'Who eats: the party by name, with what each has eaten.'),
    ('cr_10_bare', 'Picked bare. The tree stays.'),
    ('cr_11_lantern', 'The Lantern’s list of every Cradle.'),
    ('cr_12_map', 'Cradles on the map. Only ripe ones are pinned, so a pin always means fruit.'),
    ('cr_13_typebed', 'A type bed at a holotype’s halt.'),
]

CRADLE_STEPS = [
    ('Find', 'The ship’s creatures drop seeds. There are exactly 28 in the world, four of each of seven kinds: two '
             'in fixed places and two from the field.'),
    ('Plant', 'Click a Cradle. The game’s own choice box says what a Cradle is and shows a button for each seed the '
              'party carries, with its result. There is one Cradle beside every monorail halt, fourteen in all.'),
    ('Wait', 'One day of game time, everywhere. A click on the growing tree gives its kind and the time left, in '
             'words, since the sky does not show the hour.'),
    ('Eat', 'A ripe tree bears four fruit. Click it and pick who eats: each fruit raises its stat by 5 for good. A '
            'character can take ten of each kind. Fruit is never an item and never spoils.'),
    ('Leave', 'The tree stays. A full orchard is fourteen trees the party chose: 56 fruit, +280 points to share.'),
]

CRADLE_NUMBERS = [
    ('Cradles', '14, one beside every halt. The handcar loop is the harvest loop'),
    ('Seeds', '28. Fourteen are planted and fourteen are spare, so a wrong choice is not final'),
    ('Type seeds', 'One from each of the five holotypes, each with its own bed at that dungeon’s halt. A ripe type '
                   'tree feeds every character once'),
    ('Compared with Hesper', '+280 in all, under what Hesper’s casks give on one visit'),
    ('Engine work', 'Two small Lua calls (member names, map pins) and one medium item: a co-op guest cannot answer '
                    'a map event’s choice box today'),
]

CRADLE_VERDICT = [
    ('A new skill', 'No', 'Hesper has only just added Implants. A second world-only skill would thin both.'),
    ('A new item slot', 'No', 'Kore’s relics fit slots that exist.'),
    ('A title and a picture on the choice box', 'Yes', 'A small engine addition, ruled in: the box says '
                                                       '"Cradle" and shows the bed or the fruit over its buttons.'),
    ('A new screen for Cradles', 'No', 'The deciders ruled 5 to 0 for the game’s existing choice box: it needs no '
                                      'teaching, and a dedicated panel would be a new screen with its own Android '
                                      'layout, co-op handling and translations for one world’s prop.'),
    ('Living grafts', 'Three', 'Implants of Kore’s own, on the Thawed, the White Hart and the Sire only. The kill '
                               'teaches Implants 1, so a party that never went to Hesper can still use them.'),
]


def s_cradles():
    steps = ''.join(f'<li><b>{esc(h)}.</b> {esc(t)}</li>' for h, t in CRADLE_STEPS)
    seeds = ''.join(
        f'<tr><td><i class="seed" style="background:{esc(it["seed"].get("fruit_colour", "#888"))}"></i>{esc(it["name"])}</td>'
        f'<td>{esc(str(it["seed"].get("attribute", "")).capitalize())}</td><td class="muted">{esc(it["seed"].get("tree", ""))}</td></tr>'
        for it in R.item_groups()['Seeds'])
    nums = ''.join(f'<tr><td><b>{esc(a)}</b></td><td>{esc(b)}</td></tr>' for a, b in CRADLE_NUMBERS)
    verdict = ''.join(f'<tr><td><b>{esc(a)}</b></td><td><span class="tag t-v{esc(b[0])}">{esc(b)}</span></td>'
                      f'<td>{esc(c)}</td></tr>' for a, b, c in CRADLE_VERDICT)
    shots = ''.join(plate(a, cap) for a, cap in CAPTURES)
    body = f'''<div class="split">
<div><ol class="steps">{steps}</ol></div>
<div><div class="tablewrap"><table class="tbl compact"><tbody>{nums}</tbody></table></div>
<p>On a world where time has stopped, the party’s own trees are the only things that grow.</p></div></div>
<h3 class="sub">What the player sees, state by state</h3>
<p>These are mock-ups in the game’s real interface at its 1600 by 900 canvas; the world behind the panels is a
concept painting. The <a href="{MOCKUP_URL}">mock-up viewer</a> shows every state live.</p>
<div class="gallery shots">{shots}</div>
<div class="split">
<div>{plate('p02_seeds_fruit')}</div>
<div><div class="tablewrap"><table class="tbl compact"><thead><tr><th>Seed</th><th>Its fruit raises</th><th>The tree</th></tr></thead>
<tbody>{seeds}</tbody></table></div></div></div>
<h3 class="sub">A new skill, slot or screen?</h3>
<div class="tablewrap"><table class="tbl"><tbody>{verdict}</tbody></table></div>
{R.doc('The Cradle rules in full, with every text the player reads', R.md_file('systems/cradles.md'))}
<div class="cols2">{plate('p01_cradle')}{plate('p04_decanting_bank')}</div>'''
    return section('cradles', 'Cradles', 'Plant what they drop. Come back for the fruit.', body,
                   'Kore’s one system, built to be understood in one click.')


def s_environment():
    body = f'''<h3 class="sub">Hazards</h3>
{R.env_table('hazards')}
<h3 class="sub">Wells and buffs</h3>
{R.env_table('wells')}
<h3 class="sub">Things to touch, break and shoot down</h3>
{R.env_table('interactables')}
<div class="cols2">{plate('p03_station')}{plate('p05_kit')}</div>
{R.doc('The rules every hazard follows (warnings, timers, saving)', R.md_section('world/environment.md', r'^## '))}'''
    return section('environment', 'Environment', 'What the world does to the party, and what the party can do back',
                   body, 'Every hazard that can hit hard warns for at least two seconds. Buffs replace each other '
                         'and do not stack.')


def s_lantern():
    lt = '../lanes/L_lantern_triggers.md'
    samples = ''
    for head, rows in R.md_tables(lt):
        if head and head[0] == 'Kind' and 'Sample' in head:
            si = head.index('Sample')
            samples = ''.join(f'<li><span class="where">{esc(r[0])}</span><q>{esc(r[si])}</q></li>' for r in rows)
    body = f'''<div class="split">
<div><p>The Lantern is the party’s only voice on Kore, and on Hesper the user set what that voice is: ironic, dry,
a companion that has seen too much, never cringe. Kore keeps her and gives her more to react to. She speaks on
events, as on Hesper: arrivals, the first time into a dungeon, a Directive done, a boss dead. And now and then she
reacts to what happens to the party: a ceiling that turns out to be occupied, a wall that bursts, a dive that
runs long, two sides of monsters fighting each other.</p>
<p>Three things keep it from wearing thin. She is occasional: every reaction has a limit, a few variants and a
cooldown. She never explains a surprise before it happens, and the first time she is caught out too. And the ship
has a second voice of its own, flat and without humour, for the Gardeners’ announcements.</p>
<p class="route"><b>217</b> clips are planned, about 33,300 of the 45,000 ElevenLabs credits set aside for voice.
The real lines are written by three writers who then agree line by line, as on Hesper.</p></div>
<div><h3 class="sub">Samples, for tone only</h3><ul class="quotes">{samples}</ul></div>
</div>
{R.doc('The talk rules: what keeps her occasional', R.md_section(lt, r'^## 2[.]'))}
{R.doc('What she knows, state by state', R.md_section(lt, r'^## 3[.]'))}
{R.doc('Every trigger: when it fires, its limit and its variants', R.md_section(lt, r'^## 4[.]'))}
{R.doc('The count, against the voice budget', R.md_section(lt, r'^## 5[.]'))}'''
    return section('lantern', 'The Lantern', 'Dry, occasional, and caught out as often as the party', body,
                   'Ruling K-32: her humour is written in, with lines on events and now and then on surprises.')


def s_plan():
    lanes = R.md_section('../PLAN.md', r'^## 6[.]')
    docs = ''.join(R.doc(f'Lane {k}: {name}', R.md_file(f'../lanes/{k}.md'))
                   for k, name in (('E', 'Engine and Map Studio'), ('W', 'World data and scripts'), ('T', 'Look'),
                                   ('P', 'Models'), ('C', 'Creatures'), ('O', 'Outdoor maps'), ('D', 'Indoor maps'),
                                   ('L', 'The Lantern and audio'))
                   if (R.B / f'../lanes/{k}.md').exists())
    body = f'''<div class="tablewrap"><table class="tbl compact"><thead><tr><th>Budget</th><th>Cap</th><th>Split</th></tr></thead>
<tbody>
<tr><td><b>Meshy</b></td><td class="num">5,000</td><td>Creatures 2,300 · models 1,900 · the orchestrator’s reserve 800</td></tr>
<tr><td><b>ElevenLabs</b></td><td class="num">90,000</td><td>Voice 45,000 · music 24,000 · sound effects 5,000 · ambience 4,000 · reserve 12,000</td></tr>
<tr><td><b>Codex images</b></td><td class="num">no limit</td><td>Every lane</td></tr>
</tbody></table></div>
<h3 class="sub">Eight lanes</h3>
{lanes}
<h3 class="sub">Six waves, each closed by a gate</h3>
{R.md_section('../PLAN.md', r'^## 8[.]')}
{R.doc('The orchestrator’s plan in full', R.md_file('../PLAN.md'))}
{docs}'''
    return section('plan', 'The production plan', 'One orchestrator, eight lanes, six waves', body,
                   'Written for agents to follow: one complete document for the orchestrator and one for each '
                   'lane, with the budgets the user granted. Nothing has started.')


def s_directives():
    n_main, n_opt, x_main, x_opt = R.directive_totals()
    loot = ''.join(f'<div><p class="eyebrow">{esc(k)}</p><h3>{esc(n)}</h3><p>{esc(t)}</p></div>' for n, k, t in K.LOOT)
    body = f'''<p class="route"><b>{n_main}</b> on the main line paying {x_main / 1e6:.2f} M experience, and
<b>{n_opt}</b> optional paying {x_opt / 1e6:.2f} M. Each completes itself where it happens, pays at once, and ends
with the Lantern naming the next place.</p>
{R.directive_table(False)}
<h3 class="sub">Optional</h3>
{R.directive_table(True)}
<h3 class="sub" id="loot">What the party carries out</h3>
<div class="cols3">{loot}</div>
<div class="cols2">{plate('p06_loot')}<div>{R.items_html()}</div></div>
<h3 class="sub">How hard, against Hesper</h3>
<p>Kore is for parties that have finished a main story, like Hesper. For one member of a party of four, kills and
Directives together pay almost exactly what Hesper pays at each stage. Kore has fewer and larger fights; the
Directives carry more of the reward.</p>
{R.stage_table()}
{R.doc('Monsters and kill experience, map by map, beside Hesper', R.md_file('combat/TOTALS.md'))}
{R.doc('The difficulty curve, bolster and MAW', R.md_file('combat/difficulty.md'))}
{R.doc('The first hour as a player, and the whole critical path', R.md_section('systems/progression.md', r'^## 1\\.') + R.md_section('systems/progression.md', r'^## 2\\.'))}
{R.doc('Where a player can get lost or stuck, and the fix', R.md_section('systems/progression.md', r'^## 3\\.'))}
{R.doc('Travel, the star chart and the Lantern on two planets', R.md_section('systems/progression.md', r'^## 4\\.') + R.md_section('systems/progression.md', r'^## 6\\.') + R.md_section('systems/progression.md', r'^## 7\\.'))}
{R.doc('Co-op and MAW, system by system', R.md_section('systems/progression.md', r'^## 10\\.'))}'''
    return section('directives', 'Directives', 'What the Lantern asks, and what it pays', body)


def s_finale():
    steps = ''.join(f'<li>{esc(t)}</li>' for t in K.FINALE)
    body = f'''<div class="split"><div><ol class="steps">{steps}</ol>
<p>Afterwards both decks run a day and a night. The Gardeners are neutral and go back to pruning the stock, which
stays hostile. The star chart reads <em>lying fallow</em>. Enroth never learns what did not arrive.</p></div>
<div>{plate('s04_night_garden')}</div></div>
{R.doc('The Husbandman, in full', R.md_section('combat/bosses.md', r'The Husbandman'))}'''
    return section('finale', 'The ending', 'Turn the year', body)


def engine_rows():
    rows = []
    for lane, label in (('world', 'World'), ('combat', 'Combat'), ('systems', 'Systems')):
        for head, body in R.md_tables(f'{lane}/ENGINE_WORK.md'):
            if 'Size' not in head or head[0] not in ('#', 'Id'):
                continue
            si = head.index('Size')
            for r in body:
                what = re.sub(r'[*`]', '', r[1])
                if 'ithdrawn' in what or r[si].strip() in ('-', '0', ''):
                    continue
                rows.append((r[0], what.split('. ')[0].rstrip('.'), r[si], label))
    return rows


def s_engine():
    rows = engine_rows()
    size_tag = {'S': 't-exists', 'M': 't-small', 'L': 't-new'}
    trs = ''.join(f'<tr><td class="num"><b>{esc(i)}</b></td><td>{esc(w)}</td>'
                  f'<td><span class="tag {size_tag.get(s.strip()[:1], "t-small")}">{esc(s)}</span></td>'
                  f'<td class="muted">{esc(lane)}</td></tr>' for i, w, s, lane in rows)
    n_s = sum(1 for r in rows if r[2].strip().startswith('S'))
    n_m = sum(1 for r in rows if r[2].strip().startswith('M'))
    n_l = sum(1 for r in rows if r[2].strip().startswith('L'))
    body = f'''<p class="route"><b>{n_s}</b> small items (data or a few lines), <b>{n_m}</b> medium (a contained
feature), <b>{n_l}</b> large. Everything else Kore needs was found in the engine as it is, with the file that shows
it.</p>
<div class="tablewrap"><table class="tbl compact"><thead><tr><th></th><th>Item</th><th>Size</th><th>Lane</th></tr></thead>
<tbody>{trs}</tbody></table></div>
{R.doc('Engine work in full: world and dungeons', R.md_file('world/ENGINE_WORK.md'))}
{R.doc('Engine work in full: combat', R.md_file('combat/ENGINE_WORK.md'))}
{R.doc('Engine work in full: systems', R.md_file('systems/ENGINE_WORK.md'))}'''
    return section('engine', 'Engine', 'What has to be added, and what was found already there', body,
                   'The concept guessed at what the engine could do. The lanes read the code. Several guesses were '
                   'wrong in both directions.')


SLICES = [
    ('0 · Proofs', 'Two throwaway Map Studio maps',
     'Thirteen proofs, each with its fallback: glass over the deck miniature, the ceiling drop in both its forms '
     '(also in turn-based mode), a swimming monster, the held hour, a hanging fixture, an unseen-box row, and frame '
     'rate on four vegetation patches. Every fallback changes room geometry or tree counts, so they are settled '
     'before a real map is generated. Art lanes run beside it.'),
    ('1 · The way in', 'The Rind · the Lock · the Cold Stacks · the west third of Firstleaf · the Glasshouse',
     'From a finished save: Web of Worlds, Kore, look down, read the manifest, plant a seed, kill the Pale Lady, go '
     'home. Carries the Lantern\u2019s shared library, the two-planet star chart, the way home on Hesper too, the '
     'Cradle loop in co-op, and the first ambushes and breakables. The outdoor-destructibles engine work runs '
     'beside it as its own lane.'),
    ('2 · Spring', 'The rest of Firstleaf · the Apiary · Heartwood · the Rimeworks',
     'The first deck with real outdoor destructibles. Two Almanacs taken. The Season Lock opens.'),
    ('3 · Autumn', 'Lastleaf · the Granary · the Sunken Terraces · the Rot · the Threshing Hall',
     'Third Almanac. Tillers, the Regard, the Sire, and the diving dungeon with its rising water.'),
    ('4 · Midsummer', 'The Sun Rail · Midsummer · the turned year',
     'The after-ending skies and weather for both decks, the night garden, the star chart\u2019s last state.'),
    ('5 · The optional two, and balance', 'The Aviary · the Byre · all of Kore',
     'Built last and still cuttable. Then the balance pass against finished MM6, MM7 and MM8 parties, Standard and '
     'MAW, and Kore\u2019s herbs as reagents.'),
]


def s_build():
    new = ''.join(
        f'<tr><td><b>{esc(f.get("picture", k).replace("KR ", ""))}</b></td>'
        f'<td><span class="tag t-{esc(f["body"]["work"])}">{esc(R.WORK_LABEL.get(f["body"]["work"]))}</span></td>'
        f'<td class="muted">{esc(f["body"].get("note", ""))}</td></tr>'
        for k, f in R.FAMILIES.items()
        if R.FACTION_OF.get(k) != 'fixtures' and f.get('body', {}).get('work') in ('new', 'mesh'))
    prod = ''.join(f'<tr><td><b>{esc(a)}</b></td><td>{esc(b)}</td></tr>' for a, b in K.PRODUCTION if a != 'Creatures')
    slices = ''.join(f'<li><b>{esc(a)}.</b> <span class="muted">{esc(b)}.</span> {esc(c)}</li>' for a, b, c in SLICES)
    opens = ''.join(f'<li><b>{esc(a)}.</b> {esc(b)}</li>' for a, b in K.STILL_OPEN)
    body = f'''<div class="split"><div><h3 class="sub">What has to be made</h3>
<div class="tablewrap"><table class="tbl compact"><tbody>{prod}</tbody></table></div></div>
<div><h3 class="sub">Bodies that are new work</h3>
<div class="tablewrap"><table class="tbl compact"><tbody>{new}</tbody></table></div></div></div>
<h3 class="sub">Build order</h3><ul class="enc">{slices}</ul>
{R.doc('Slice 0 in full: the two proof maps and the thirteen proofs', R.md_file('world/SLICE_0.md')) if (R.B / 'world/SLICE_0.md').exists() else ''}
<h3 class="sub">Budgets, granted</h3>
<p>Nothing has been spent on Kore beyond Codex images. The systems lane estimated Kore lane by lane at Hesper’s own
rates; the user then granted more than was asked, with the Lantern’s larger script in mind (K-31).</p>
<div class="tablewrap"><table class="tbl compact"><thead><tr><th></th><th>Hesper spent</th><th>Kore, estimated</th>
<th>Granted</th></tr></thead><tbody>
<tr><td><b>Meshy</b> (3D models)</td><td class="num">2,135</td><td class="num">2,330</td><td class="num"><b>5,000</b></td></tr>
<tr><td><b>ElevenLabs</b> (voice, music, sound)</td><td class="num">32,443</td><td class="num">38,000 before the larger script</td><td class="num"><b>90,000</b></td></tr>
<tr><td><b>Codex images</b></td><td class="num"></td><td class="num"></td><td class="num"><b>no limit</b></td></tr>
</tbody></table></div>
{R.doc('The budget request in full, lane by lane', R.md_section('systems/BUILD_ORDER.md', r'^## 2[.]')) if (R.B / 'systems/BUILD_ORDER.md').exists() else ''}
{R.doc('The build order in full, step by step', R.md_section('systems/BUILD_ORDER.md', r'^## 1[.]')) if (R.B / 'systems/BUILD_ORDER.md').exists() else ''}
<h3 class="sub">Still open</h3>
<ul class="enc">{opens}</ul>
{R.doc('Second-pass review: world and dungeons', R.md_file('world/REVIEW.md')) if (R.B / 'world/REVIEW.md').exists() else ''}
{R.doc('Second-pass review: combat', R.md_file('combat/REVIEW.md')) if (R.B / 'combat/REVIEW.md').exists() else ''}
{R.doc('Second-pass review: systems', R.md_file('systems/REVIEW.md')) if (R.B / 'systems/REVIEW.md').exists() else ''}
<p class="small">Names and ids: world id <code>kore</code>, files <code>kr_*</code>; the ranges are in the systems
lane’s <code>progression.md</code>, section 11.</p>'''
    return section('build', 'Building it', 'Proofs first, then five slices', body)


REPO = HERE.parents[3]
AUDIO_SRC = REPO / 'output' / 'kore' / 'review' / 'L' / 'audio'


def gate_image(src):
    """A review sheet from output/kore/review as site/art/g_<name>.webp (1600 wide at most)."""
    path = REPO / src
    ident = 'g_' + re.sub(r'[^a-z0-9_]+', '_', path.stem.lower())
    out = ART / (ident + '.webp')
    if path.exists() and (not out.exists() or out.stat().st_mtime < path.stat().st_mtime):
        im = Image.open(path).convert('RGB')
        if im.width > 1600:
            im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        im.save(out, 'WEBP', quality=78, method=6)
    return ident


def gate_audio(name):
    src = AUDIO_SRC / name
    dst = SITE / 'audio' / name
    if src.exists() and not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    return f'audio/{name}' if dst.exists() else ''


def gate_voice(v):
    heads = ''.join(f'<th>{esc(c[0])}</th>' for c in v['candidates'])
    vrows = []
    for key, words in v['lines']:
        cells = ''
        for c in v['candidates']:
            src = gate_audio(f'vo_test_s_{c[0].lower()}_kr_ship_{key}_v1.mp3')
            cells += f'<td><audio controls preload="none" src="{src}"></audio></td>'
        vrows.append(f'<tr><td>&ldquo;{esc(words)}&rdquo;</td>{cells}</tr>')
    who = ''.join(f'<li><b>{esc(c[0])}</b>: {esc(c[1])}</li>' for c in v['candidates'])
    lan = ''.join(f'<li><audio controls preload="none" src="{gate_audio(f)}"></audio> {esc(words)}</li>'
                  for f, words in v.get('lantern', []))
    return (f'<h4>{esc(v["title"])}</h4><p>{esc(v["text"])}</p><ul class="small">{who}</ul>'
            f'<div class="scroll"><table class="tbl compact voice"><thead><tr><th>Line</th>{heads}</tr></thead>'
            f'<tbody>{"".join(vrows)}</tbody></table></div><h4>The Lantern</h4><ul class="vlist">{lan}</ul>')


def gate_block(g):
    rows = ''.join(f'<tr><td><b>{esc(p[0])}</b></td><td>{esc(p[1])}</td><td><code>{esc(p[2])}</code></td>'
                   f'<td>{esc(p[3])}</td></tr>' for p in g.get('proofs', []))
    out = [f'<article class="gate"><h3>{esc(g["title"])} <span class="muted small">{esc(g.get("date", ""))}</span>'
           f'</h3><p><b>{esc(g.get("verdict", ""))}</b></p>']
    if rows:
        out.append('<div class="scroll"><table class="tbl compact"><thead><tr><th>Proof</th><th>What</th><th>Map</th>'
                   f'<th>Result</th></tr></thead><tbody>{rows}</tbody></table></div>')
    if g.get('decisions'):
        out.append('<h4>Settled on the way</h4><ul>' + ''.join(f'<li>{esc(d)}</li>' for d in g['decisions'])
                   + '</ul>')
    if g.get('voice'):
        out.append(gate_voice(g['voice']))
    if g.get('gallery'):
        out.append('<h4>Captures beside their targets</h4><div class="gallery">'
                   + ''.join(plate(gate_image(s), c) for s, c in g['gallery']) + '</div>')
    nxt = g.get('wave_next')
    if nxt:
        out.append(f'<h4>{esc(nxt.get("title", ""))}</h4><p>{esc(nxt.get("text", ""))}</p><div class="gallery">'
                   + ''.join(plate(gate_image(s), c) for s, c in nxt.get('gallery', [])) + '</div>')
    out.append('</article>')
    return '\n'.join(out)


def s_production():
    import yaml
    data = yaml.safe_load((HERE / 'orchestrator' / 'gates.yml').read_text())
    status = (HERE / 'STATUS.md').read_text() if (HERE / 'STATUS.md').exists() else ''
    m = re.search(r'\*\*Spending\*\*([^\n]*)', status)
    spend = esc('Spending' + m.group(1).replace('`', '')) if m else ''
    body = ('<p>Production started on 2026-12-05: an orchestrator and eight lane workers, in waves closed by gates '
            '(<code>kore/PLAN.md</code>). Each gate shows the game beside its intended views, what fell back, what '
            'was settled and what was spent. The state of every lane is in <code>kore/STATUS.md</code>.</p>'
            f'<p class="small">{spend}</p>' + ''.join(gate_block(g) for g in reversed(data.get('gates', []))))
    return section('production', 'Production', 'What is built, gate by gate', body,
                   'The first gate is closed: every proof passes, and wave 1 already plays end to end.')


NAV = [('production', 'Production'), ('web', 'The Web'), ('proposals', 'Three proposals'), ('decisions', 'Baseline'), ('why', 'Why'),
       ('look', 'The look'), ('skies', 'Skies'), ('maps', 'Maps'), ('tiles', 'Tile sets'), ('dungeons', 'Dungeons'),
       ('views', 'Views'), ('verbs', 'Break, dive, ambush'), ('bestiary', 'Bestiary'), ('cradles', 'Cradles'),
       ('environment', 'Environment'),
       ('lantern', 'The Lantern'), ('directives', 'Directives'), ('finale', 'Ending'), ('engine', 'Engine'),
       ('build', 'Build'), ('plan', 'Plan')]


def page():
    nav = ''.join(f'<a href="#{k}">{esc(t)}</a>' for k, t in NAV)
    css = (HERE / 'page.css').read_text()
    js = (HERE / 'page.js').read_text()
    parts = [s_hero(), s_production(), s_web(), s_proposals(), s_decisions(), s_why(), s_look(), s_skies(), s_maps(), s_tiles(),
             s_dungeons(), s_views(), s_verbs(), s_bestiary(), s_cradles(), s_environment(), s_lantern(), s_directives(),
             s_finale(), s_engine(),
             s_build(), s_plan()]
    return f'''<title>Kore: The Garden Under the Ice</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400..700;1,9..144,400..600&family=IBM+Plex+Mono:wght@400;500&family=Public+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap">
<style>
{css}
</style>
<nav class="top" aria-label="Sections"><div class="navin"><a class="brand" href="#top">Kore</a>{nav}</div></nav>
<main id="top">
{"".join(parts)}
<footer class="foot"><p>Concept tables: <code>level_generation/projects/web_world2/kore/kore_data.py</code> · the
baseline: <code>kore/baseline/world</code>, <code>combat</code> and <code>systems</code> · rulings:
<code>kore/DECISIONS.md</code> · this page: <code>kore/build_page.py</code>. Paintings by Codex image generation from
written briefs. Production captures come from Kore's private game root; nothing ships until the user says so.</p></footer>
</main>
<dialog id="lightbox" aria-label="Enlarged painting"><button type="button" id="lb-close" aria-label="Close">Close</button>
<img id="lb-img" alt=""></dialog>
<script>
{js}
</script>
'''


if __name__ == '__main__':
    convert_art()
    out = SITE / 'index.html'
    out.write_text(page())
    files = sorted(ART.glob('*.webp'))
    print(f'{out} {out.stat().st_size // 1024} KB, {len(files)} images, '
          f'{sum(f.stat().st_size for f in files) // 1024} KB of art')
