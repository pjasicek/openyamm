"""Renders the verified baseline (the three lanes' data under baseline/) into HTML pieces for build_page.py.

The lanes own the facts: world/ (space), combat/ (monsters), systems/ (rules and words). Nothing here restates a
number; it only reads the lanes' YAML and Markdown.
"""
import html
import math
import re
from pathlib import Path

import markdown
import yaml

HERE = Path(__file__).resolve().parent
B = HERE / 'baseline'


def esc(text):
    return html.escape(str(text), quote=True).replace('&#x27;', '’')


def load(rel):
    return yaml.safe_load((B / rel).read_text())


def num(value):
    return f'{value:,}' if isinstance(value, (int, float)) else str(value)


# ---------------------------------------------------------------------------------------------------------------
# Markdown documents
# ---------------------------------------------------------------------------------------------------------------
def md_to_html(text):
    text = re.sub(r'\s*\{#[^}]+\}', '', text)                      # heading anchors the lanes wrote
    out = markdown.markdown(text, extensions=['tables', 'fenced_code', 'sane_lists'])
    out = out.replace('<table>', '<div class="tablewrap"><table class="tbl compact">').replace('</table>', '</table></div>')
    out = re.sub(r'<h1>.*?</h1>', '', out, count=1, flags=re.S)
    for a, b in (('h4', 'h6'), ('h3', 'h5'), ('h2', 'h4')):        # demote: the page owns h2 and h3
        out = out.replace(f'<{a}>', f'<{b}>').replace(f'</{a}>', f'</{b}>')
    return out


def md_file(rel):
    return md_to_html((B / rel).read_text())


def md_section(rel, heading_re):
    """One section of a lane document: from the first heading matching heading_re to the next heading of that level."""
    lines = (B / rel).read_text().split('\n')
    start, level = None, None
    for i, line in enumerate(lines):
        m = re.match(r'(#+) ', line)
        if start is None and m and re.search(heading_re, line):
            start, level = i, len(m.group(1))
        elif start is not None and m and len(m.group(1)) <= level:
            return md_to_html('\n'.join(lines[start + 1:i]))
    return md_to_html('\n'.join(lines[start + 1:])) if start is not None else ''


def doc(summary, body, note=''):
    note_html = f' <span class="muted">{esc(note)}</span>' if note else ''
    return f'<details class="doc"><summary>{esc(summary)}{note_html}</summary><div class="docbody">{body}</div></details>'


def md_tables(rel):
    """Every table of a Markdown file as (header, rows) of plain strings."""
    tables, cur = [], None
    for line in (B / rel).read_text().split('\n'):
        if line.startswith('|'):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if cur is None:
                cur = [cells, []]
                tables.append(cur)
            elif not all(re.fullmatch(r':?-+:?', c) for c in cells):
                cur[1].append(cells)
        else:
            cur = None
    return tables


# ---------------------------------------------------------------------------------------------------------------
# Monsters
# ---------------------------------------------------------------------------------------------------------------
MONSTERS = load('combat/monsters.yml')
FAMILIES = MONSTERS['families']
FACTION_OF = {f: name for name, fams in MONSTERS['factions'].items() for f in fams}
FACTION_LABEL = {'gardeners': 'Gardener', 'stock': 'Stock', 'herd': 'Herd', 'banks': 'Bank', 'gleaners': 'Gleaner',
                 'fixtures': 'Fixture'}
WORK_LABEL = {'reskin': 'Reskin', 'new': 'New body', 'attach': 'Reskin with new parts', 'mesh': 'New mesh on an old rig'}


def row_stats():
    """Id -> the derived numbers of ROWS.md."""
    stats = {}
    for head, rows in md_tables('combat/ROWS.md'):
        if head[:2] != ['Id', 'Name']:
            continue
        for r in rows:
            d = dict(zip(head, r))
            d['Name'] = d['Name'].strip('*')
            stats[d['Id']] = d
    return stats


STATS = row_stats()


def who_name(key):
    """'pruners.B' or a boss key -> a display name."""
    if '.' in key:
        fam, tier = key.split('.', 1)
        f = FAMILIES.get(fam, {})
        t = (f.get('tiers') or {}).get(tier)
        if t:
            return t['name']
        return f"{f.get('picture', fam).replace('KR ', '')} {tier}"
    for f in FAMILIES.values():
        for b in f.get('bosses', []) or []:
            if b.get('key') == key:
                return b['name']
    return key.replace('_', ' ')


def bestiary_table():
    rows = []
    for key, f in FAMILIES.items():
        faction = FACTION_OF.get(key, '')
        if faction == 'fixtures':
            continue
        tiers = f.get('tiers') or {}
        names = ' · '.join(f"{t['name']} <span class=\"muted\">L{t['level']}</span>" for t in tiers.values()
                           if 'level' in t)
        bosses = ' · '.join(f"<b>{esc(b['name'])}</b> <span class=\"muted\">L{b['level']}</span>"
                            for b in f.get('bosses', []) or [])
        body = f.get('body', {})
        work = body.get('work', '')
        src = body.get('from', '')
        src_txt = '' if src == 'new' else f" from {esc(str(src).upper() if str(src).startswith('mm') else src)}"
        rows.append(f'<tr data-side="{esc(faction)}" data-body="{esc(work)}">'
                    f'<td><b>{esc(f.get("picture", key).replace("KR ", ""))}</b></td>'
                    f'<td><span class="tag t-{esc(faction)}">{esc(FACTION_LABEL.get(faction, faction))}</span></td>'
                    f'<td>{names}{" · " if names and bosses else ""}{bosses}</td>'
                    f'<td><span class="tag t-{esc(work)}">{esc(WORK_LABEL.get(work, work))}</span>'
                    f'<span class="muted">{src_txt}. {esc(body.get("note", ""))}</span></td></tr>')
    return ('<div class="tablewrap"><table class="tbl" id="beasts"><thead><tr><th>Family</th><th>Side</th>'
            '<th>Rows and levels</th><th>Body</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


def body_counts():
    c = {}
    for key, f in FAMILIES.items():
        if FACTION_OF.get(key) == 'fixtures' or 'body' not in f:
            continue
        w = f['body'].get('work', '?')
        c[w] = c.get(w, 0) + 1
    return c


def boss_rows():
    out = []
    for f in FAMILIES.values():
        for b in f.get('bosses', []) or []:
            s = STATS.get(str(b.get('id')), {})
            out.append((b, s))
    return sorted(out, key=lambda x: x[0].get('level', 0))


def boss_table():
    rows = ''.join(
        f'<tr><td><b>{esc(b["name"])}</b></td><td class="num">{b.get("level", "")}</td>'
        f'<td class="num">{esc(s.get("HP", ""))}</td><td class="num">{esc(s.get("AC", ""))}</td>'
        f'<td>{esc(s.get("Attack 1", ""))}</td><td>{esc(s.get("Spells", ""))}</td>'
        f'<td class="muted">{esc(s.get("Modifiers", ""))}{" · shield" if s.get("Shield") else ""}</td></tr>'
        for b, s in boss_rows())
    return ('<div class="tablewrap"><table class="tbl compact"><thead><tr><th>Boss or marked hunt</th><th>Level</th>'
            '<th>HP</th><th>AC</th><th>Main attack</th><th>Spells</th><th>Traits</th></tr></thead><tbody>'
            + rows + '</tbody></table></div>')


def missiles_list():
    items = ''.join(f'<li><code>{esc(k)}</code></li>' for k in MONSTERS.get('missiles', {}))
    return f'<ul class="chipslist">{items}</ul>'


# ---------------------------------------------------------------------------------------------------------------
# Placement: which monsters where
# ---------------------------------------------------------------------------------------------------------------
PLACEMENT = load('combat/placement.yml')


def group_text(g, slots):
    bits = []
    if g.get('who'):
        bits.append(', '.join(f'{n} {esc(who_name(k))}' for k, n in g['who'].items()))
    if g.get('spawn'):
        sp = g['spawn']
        slot = slots.get(sp.get('slot'), {})
        fam = str(slot.get('family', 'spawn')).replace('KR ', '')
        cnt = slot.get('count', ['', ''])
        bits.append(f'{sp.get("markers", 1)} spawn point{"s" if sp.get("markers", 1) != 1 else ""} of '
                    f'{esc(fam)} ({cnt[0]} to {cnt[1]} each)')
    tags = []
    if g.get('mode') and g['mode'] not in ('placed',):
        tags.append(g['mode'])
    if g.get('three_way'):
        tags.append('three-way')
    tag_html = ''.join(f' <span class="tag t-small">{esc(t)}</span>' for t in tags)
    extra = g.get('when') or g.get('note') or ''
    extra_html = f' <span class="muted">{esc(extra)}</span>' if extra else ''
    return f'<li>{"; ".join(bits) or esc(g.get("id", ""))}{tag_html}{extra_html}</li>'


def placement_table(stem):
    m = PLACEMENT['maps'].get(stem)
    if not m:
        return ''
    slots = {s['slot']: s for s in m.get('slots', [])}
    areas = m.get('areas') or m.get('rooms') or []
    rows = []
    for a in areas:
        name = a.get('area') or a.get('room')
        groups = ''.join(group_text(g, slots) for g in a.get('groups', []))
        note = f'<p class="muted">{esc(a["note"])}</p>' if a.get('note') else ''
        rows.append(f'<tr><td><b>{esc(name)}</b></td><td>{note}<ul class="who">{groups}</ul></td></tr>')
    return ('<div class="tablewrap"><table class="tbl compact"><thead><tr><th>Where</th><th>Who</th></tr></thead>'
            '<tbody>' + ''.join(rows) + '</tbody></table></div>')


def totals():
    """Per-map totals of TOTALS.md, keyed by the map's name as written there."""
    t = md_tables('combat/TOTALS.md')
    per_map = {}
    for head, rows in t:
        if head and head[0] == 'Map' and 'Total' in head:
            for r in rows:
                d = dict(zip(head, r))
                per_map[re.sub(r'\s*\(.*\)$', '', d['Map'].strip('*'))] = d
    return per_map


TOTALS = totals()


def table_html(head, rows, cls='tbl compact'):
    def cell(c):
        c = esc(c)
        return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', c)
    th = ''.join(f'<th>{cell(h)}</th>' for h in head)
    body = ''.join('<tr>' + ''.join(f'<td>{cell(c)}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tablewrap"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def stage_table():
    for head, rows in md_tables('combat/TOTALS.md'):
        if head and head[0] == 'Stage':
            return table_html(head, rows)
    return ''


# ---------------------------------------------------------------------------------------------------------------
# Outdoor maps
# ---------------------------------------------------------------------------------------------------------------
OUTDOOR = load('world/outdoor.yml')
SIDE = int(OUTDOOR['format']['side'])
WALK = [float(v) for v in OUTDOOR['format']['walk']]
WALLS = [float(v) for v in OUTDOOR['format']['wall_line']]
LO, SC = 20.0, 600.0 / (SIDE - 40)      # the sketch shows cells 20 to side - 20


def cv(points):
    """The concept's drawn extras (kore_data.py) are on the 160 grid: move them as K-33 moved the decks."""
    k = (SIDE / 2 - 27.5) / 52.5
    return [[SIDE / 2 + (x - 80) * k, SIDE / 2 + (y - 80) * k] for x, y in points]
CIRCLE_FILL = {'skylight': '#9ad06a', 'hill': '#3f7d35', 'hedge': '#2f5f33', 'frost': '#e3f2fa', 'silos': '#e8dcc0'}
DEFAULT_ZONE = {'rind': '#15223a', 'first': '#6faa4c', 'last': '#c7a04a'}


def sx(v):
    return round((v - LO) * SC, 1)


def poly(points):
    return ' '.join(f'{sx(x)},{sx(y)}' for x, y in points)


def lamp(x, y):
    rays = ''.join(f'<path d="M0,-15 v-7" transform="rotate({a})" stroke="#f2b33d" stroke-width="2.2"/>'
                   for a in range(0, 360, 45))
    return (f'<g transform="translate({x} {y})"><circle r="11" fill="#fff3c4" stroke="#f2b33d" stroke-width="3"/>'
            f'{rays}<title>The lamp, stalled in its dock above the wall between the decks</title></g>')


def map_svg(key, km):
    """key: rind / first / last; km: the concept's map record (colours and drawn extras)."""
    w = OUTDOOR['maps'][key]
    dark = key == 'rind'
    ink, halo = ('#e8f1f6', '#0a1220') if dark else ('#152016', '#f4f1e4')
    wall = '#05070c' if dark else '#cfc7b2'
    colours = {n: c for n, _, c in km['zones']}
    o = [f'<svg class="mapsvg" viewBox="0 0 600 600" role="img" aria-label="Layout of {esc(w["name"])}, north up" '
         f'style="--ink:{ink};--halo:{halo}">', f'<rect width="600" height="600" fill="{wall}"/>',
         f'<rect x="{sx(WALK[0])}" y="{sx(WALK[0])}" width="{(WALK[1] - WALK[0]) * SC}" '
         f'height="{(WALK[1] - WALK[0]) * SC}" fill="{km["ground"]}"/>']
    for z in w['zones']:
        if not z.get('polygon'):
            continue
        c = colours.get(z['name'], DEFAULT_ZONE[key])
        o.append(f'<polygon points="{poly(z["polygon"])}" fill="{c}" opacity=".9" stroke="{halo}" '
                 f'stroke-opacity=".25"><title>{esc(z["name"])}. {esc(z.get("note", ""))}</title></polygon>')
    for wt in w.get('water', []):
        if wt.get('polygon'):
            o.append(f'<polygon points="{poly(wt["polygon"])}" fill="#4d9ad0" stroke="#bfe0f2" stroke-width="1.5">'
                     f'<title>{esc(wt["name"])}</title></polygon>')
    for wt in w.get('water', []):
        if wt.get('line'):
            o.append(f'<polyline points="{poly(wt["line"])}" fill="none" stroke="#4d9ad0" '
                     f'stroke-width="{max(3, wt.get("width_cells", 1.4) * 2.4)}" stroke-linecap="round" '
                     f'stroke-linejoin="round"><title>{esc(wt["name"])}</title></polyline>')
    for ridge in km.get('ridges', []):
        o.append(f'<polyline points="{poly(cv(ridge))}" fill="none" stroke="#dcebf5" stroke-width="9" opacity=".8" '
                 f'stroke-linecap="round" stroke-linejoin="round"/>')
    if km.get('swath'):
        o.append(f'<polyline points="{poly(cv(km["swath"]))}" fill="none" stroke="#efe2b0" stroke-width="15"/>')
    for name, x, y, r, kind in km.get('circles', []):
        (x, y), = cv([[x, y]])
        base = (f'<circle cx="{sx(x)}" cy="{sx(y)}" r="{r * SC}" fill="{CIRCLE_FILL[kind]}" stroke="#f4efe2" '
                f'stroke-width="2.5"><title>{esc(name)}</title></circle>')
        if kind == 'skylight':
            o.append(f'<circle cx="{sx(x)}" cy="{sx(y)}" r="{r * SC + 12}" fill="#f2d98a" opacity=".2"/>' + base
                     + f'<path d="M{sx(x) - 60},{sx(y) + 20} q30,-30 60,-8 t58,-22" fill="none" stroke="#4d9ad0" '
                       f'stroke-width="3" opacity=".8"/><circle cx="{sx(x) + 8}" cy="{sx(y) - 30}" r="9" fill="#3f7d35"/>')
        elif kind == 'hedge':
            o.append(base + ''.join(f'<circle cx="{sx(x)}" cy="{sx(y)}" r="{k}" fill="none" stroke="#86c257" '
                                    f'stroke-width="1.6"/>' for k in (12, 22, 32)))
        elif kind == 'silos':
            o.append(base + ''.join(
                f'<circle cx="{sx(x) + 24 * math.cos(k * 2 * math.pi / 7):.1f}" '
                f'cy="{sx(y) + 24 * math.sin(k * 2 * math.pi / 7):.1f}" r="7" fill="#f7f0dc" stroke="#9a7b3a" '
                f'stroke-width="1.5"/>' for k in range(7)))
        else:
            o.append(base)
    if km.get('ring'):
        x, y, r = km['ring']
        (x, y), = cv([[x, y]])
        o.append(f'<circle cx="{sx(x)}" cy="{sx(y)}" r="{r * SC}" fill="none" stroke="#3a4250" stroke-width="4"/>')
    for road in km.get('roads', []):
        o.append(f'<polyline points="{poly(cv(road))}" fill="none" stroke="{"#3a4250" if dark else "#e3d3a0"}" '
                 f'stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    halts = [s for s in w['sites'] if s['kind'] == 'halt']
    if len(halts) > 2:
        cx = sum(h['cell'][0] for h in halts) / len(halts)
        cy = sum(h['cell'][1] for h in halts) / len(halts)
        loop = sorted(halts, key=lambda h: math.atan2(h['cell'][1] - cy, h['cell'][0] - cx))
        pts = [h['cell'] for h in loop] + [loop[0]['cell']]
        o.append(f'<polyline class="lyr-rail" points="{poly(pts)}" fill="none" stroke="#fbf8ee" stroke-width="2.4" '
                 f'stroke-dasharray="7 4" stroke-linejoin="round"/>')
    if key == 'first':
        o.append(lamp(sx(WALLS[1] + 5.7), sx(SIDE / 2)))
    if key == 'last':
        o.append(lamp(sx(WALLS[0] - 5.7), sx(SIDE / 2)))
    for z in w['zones']:
        if z.get('polygon'):
            px = sum(p[0] for p in z['polygon']) / len(z['polygon'])
            py = max(p[1] for p in z['polygon']) - 2.2
            o.append(f'<text class="zl lyr-zones" x="{sx(px)}" y="{sx(py)}">{esc(z["name"])}</text>')
    zone_names = {z['name'] for z in w['zones']}
    labelled = []
    for z in w['zones']:
        if z.get('polygon'):
            labelled.append((sx(sum(q[0] for q in z['polygon']) / len(z['polygon'])),
                             sx(max(q[1] for q in z['polygon']) - 2.2)))
    for name, x, y, r, kind in km.get('circles', []):
        (x, y), = cv([[x, y]])
        if name in zone_names:
            continue
        dy = r * SC + 13 if kind != 'skylight' else -48
        o.append(f'<text class="zl lyr-zones" x="{sx(x)}" y="{sx(y) + dy}">{esc(name)}</text>')
    for s in w['sites']:
        kind, (x, y), name = s['kind'], s['cell'], s.get('name', '')
        px, py = sx(x), sx(y)
        tip = f'<title>{esc(name or kind)}</title>'
        if kind == 'dungeon':
            o.append(f'<g class="pin"><rect x="{px - 7}" y="{py - 7}" width="14" height="14" rx="2" '
                     f'transform="rotate(45 {px} {py})" fill="#c2271d" stroke="#fff" stroke-width="1.6"/>{tip}</g>')
        elif kind == 'gate':
            o.append(f'<g class="pin"><circle cx="{px}" cy="{py}" r="8" fill="#0b1a24" stroke="#5fe0e6" '
                     f'stroke-width="3.2"/>{tip}</g>')
        elif kind == 'boss':
            o.append(f'<g class="pin"><path d="M{px},{py - 9} l2.6,6 6.4,.6 -4.8,4.3 1.5,6.3 -5.7,-3.4 -5.7,3.4 '
                     f'1.5,-6.3 -4.8,-4.3 6.4,-.6z" fill="#7a2bc4" stroke="#fff" stroke-width="1.3"/>{tip}</g>')
        elif kind == 'halt':
            o.append(f'<g class="lyr-rail"><rect x="{px - 4.5}" y="{py - 4.5}" width="9" height="9" fill="#fbf8ee" '
                     f'stroke="#33402f" stroke-width="1.4"/>{tip}</g>')
        elif kind == 'cradle':
            o.append(f'<circle class="lyr-cradles" cx="{px}" cy="{py}" r="5" fill="#3b2a1a" stroke="#f2b33d" '
                     f'stroke-width="2.4">{tip}</circle>')
        elif kind in ('type_bed', 'typebed', 'type-bed'):
            o.append(f'<circle class="lyr-cradles" cx="{px}" cy="{py}" r="5" fill="#f2b33d" stroke="#3b2a1a" '
                     f'stroke-width="2">{tip}</circle>')
        elif kind == 'bank':
            o.append(f'<path class="lyr-banks" d="M{px},{py - 6} l6,10 h-12z" fill="#f4a9c0" stroke="#5a1f33" '
                     f'stroke-width="1.3">{tip}</path>')
        elif kind == 'leak':
            o.append(f'<path d="M{px - 4},{py - 4} l8,8 M{px + 4},{py - 4} l-8,8" stroke="#5fe0e6" '
                     f'stroke-width="2">{tip}</path>')
        elif kind == 'post':
            o.append(f'<path d="M{px},{py - 6} v12 M{px - 4},{py - 2} h8" stroke="#0e6f77" stroke-width="2">'
                     f'{tip}</path>')
        elif kind in ('beacon', 'beacon_lamp'):
            o.append(f'<g class="pin"><path d="M{px},{py - 8} l7,14 h-14z" fill="#a9d6ff" stroke="#0b1a24" '
                     f'stroke-width="1.5"/>{tip}</g>')
        else:
            o.append(f'<g class="pin"><circle cx="{px}" cy="{py}" r="4" fill="{ink}" stroke="{halo}" '
                     f'stroke-width="1.5"/>{tip}</g>')
        if name and (kind in ('dungeon', 'gate', 'boss') or (kind == 'mark' and key == 'rind')):
            left = x > 104
            lx = px - 60 if left else px + 60
            for _ in range(3):
                if any(abs(lx - a) < 75 and abs(py - b) < 11 for a, b in labelled):
                    py += 12
            labelled.append((lx, py))
            o.append(f'<text class="pl" x="{px - 12 if left else px + 12}" y="{py + 4}" '
                     f'text-anchor="{"end" if left else "start"}">{esc(name)}</text>')
    o.append(f'<g transform="translate(566 46)"><path d="M0,-22 l7,20 h-14z" fill="{ink}" stroke="{halo}" '
             f'stroke-width="1"/><text class="zl" x="0" y="14">N</text></g>')
    o.append(f'<g transform="translate(26 580)"><path d="M0,0 h50 M0,-4 v8 M50,-4 v8" stroke="{ink}" '
             f'stroke-width="2"/><text class="sl" x="58" y="4">10 cells · 5,120 units</text></g>')
    o.append('</svg>')
    return ''.join(o)


def site_counts(key):
    c = {}
    for s in OUTDOOR['maps'][key]['sites']:
        c[s['kind']] = c.get(s['kind'], 0) + 1
    return c


def edges_table(key):
    rows = ''.join(f'<tr><td><b>{esc(e["side"])}</b></td><td>{esc(e["closure"])}</td><td class="muted">'
                   f'{esc(e.get("seen", ""))}</td></tr>' for e in OUTDOOR['maps'][key]['edges'])
    return ('<div class="tablewrap"><table class="tbl compact"><thead><tr><th>Edge</th><th>How it is closed</th>'
            '<th>What the party sees</th></tr></thead><tbody>' + rows + '</tbody></table></div>')


# ---------------------------------------------------------------------------------------------------------------
# Dungeons
# ---------------------------------------------------------------------------------------------------------------
DUNGEONS = load('world/dungeons.yml')
DUNGEON_BY_ID = {d['id']: d for d in DUNGEONS['dungeons']}
KIND_LABEL = {'entry': 'Way in', 'big': 'Big room', 'fight': 'Fight room', 'arena': 'Boss room', 'side': 'Side room',
              'vista': 'View', 'shaft': 'Shaft', 'ramp': 'Ramp', 'platform': 'Platform', 'corridor': 'Corridor',
              'court': 'Court', 'street': 'Street'}


def plan_svg(d):
    rooms = d['rooms']
    core = [r for r in rooms if r['kind'] != 'vista'] or rooms     # a view room is the deck seen through glass
    x0 = min(r['rect'][0] for r in core)
    y0 = min(r['rect'][1] for r in core)
    x1 = max(r['rect'][2] for r in core)
    y1 = max(r['rect'][3] for r in core)
    width = 560
    k = min(width / (x1 - x0), 300 / (y1 - y0))
    w, h = (x1 - x0) * k + 8, (y1 - y0) * k + 30

    def tx(x):
        return round(4 + (x - x0) * k, 1)

    def ty(y):
        return round(4 + (y - y0) * k, 1)

    centre = {r['n']: ((r['rect'][0] + r['rect'][2]) / 2, (r['rect'][1] + r['rect'][3]) / 2) for r in rooms}
    o = [f'<svg class="plan" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" role="img" '
         f'aria-label="Floor plan of {esc(d["name"])}, to scale">']
    for link in d.get('links', []):
        if link['a'] in centre and link['b'] in centre:
            (ax, ay), (bx, by) = centre[link['a']], centre[link['b']]
            o.append(f'<path class="pk" d="M{tx(ax)},{ty(ay)} L{tx(bx)},{ty(by)}"><title>{esc(link.get("kind", "door"))} '
                     f'{link["door"][0]} by {link["door"][1]}</title></path>')
    for r in sorted(rooms, key=lambda r: r.get('z', 0)):
        a, b, c, e = r['rect']
        px, py, pw, ph = tx(a), ty(b), (c - a) * k, (e - b) * k
        cls = f'pr pr-{r["kind"]}'
        tip = (f'<title>{esc(r["name"])}: {num(c - a)} by {num(e - b)}, ceiling {num(r["h"])}. '
               f'{esc(r.get("note", ""))}</title>')
        shape = r.get('shape', 'rect')
        if shape == 'round':
            o.append(f'<ellipse class="{cls}" cx="{px + pw / 2:.1f}" cy="{py + ph / 2:.1f}" rx="{pw / 2:.1f}" '
                     f'ry="{ph / 2:.1f}">{tip}</ellipse>')
        elif shape in ('oct', 'hex'):
            q = min(pw, ph) * (0.29 if shape == 'oct' else 0.25)
            pts = [(px + q, py), (px + pw - q, py), (px + pw, py + q), (px + pw, py + ph - q), (px + pw - q, py + ph),
                   (px + q, py + ph), (px, py + ph - q), (px, py + q)]
            o.append(f'<polygon class="{cls}" points="{" ".join(f"{u:.1f},{v:.1f}" for u, v in pts)}">{tip}</polygon>')
        else:
            o.append(f'<rect class="{cls}" x="{px}" y="{py}" width="{pw:.1f}" height="{ph:.1f}" rx="2">{tip}</rect>')
        o.append(f'<text class="pn" x="{px + pw / 2:.1f}" y="{py + ph / 2 + 3.5:.1f}">{r["n"]}</text>')
    bar = 2048 * k
    o.append(f'<g transform="translate(4 {h - 8:.0f})"><path d="M0,0 h{bar:.1f} M0,-3 v6 M{bar:.1f},-3 v6" class="pk"/>'
             f'<text class="ps" x="{bar + 6:.1f}" y="3.5">2,048 units</text></g>')
    o.append('</svg>')
    return ''.join(o)


def room_table(d):
    rows = ''.join(
        f'<tr><td class="num">{r["n"]}</td><td><b>{esc(r["name"])}</b></td>'
        f'<td><span class="tag t-room-{esc(r["kind"])}">{esc(KIND_LABEL.get(r["kind"], r["kind"]))}</span></td>'
        f'<td class="num">{num(r["rect"][2] - r["rect"][0])} × {num(r["rect"][3] - r["rect"][1])} × {num(r["h"])}</td>'
        f'<td class="muted">{esc(r.get("note", ""))}</td></tr>' for r in d['rooms'])
    return ('<div class="tablewrap"><table class="tbl compact"><thead><tr><th></th><th>Room</th><th></th>'
            '<th>Floor × ceiling</th><th>Note</th></tr></thead><tbody>' + rows + '</tbody></table></div>')


def big_rooms(d):
    big = [r for r in d['rooms'] if r['kind'] in ('big', 'arena')]
    return ' · '.join(f'{esc(r["name"])} <span class="muted">{num(r["rect"][2] - r["rect"][0])} × '
                      f'{num(r["rect"][3] - r["rect"][1])}</span>' for r in big)


def needs_list(d):
    lab = {'exists': 'Exists', 'proof': 'To prove', 'studio': 'Studio work', 'engine': 'Engine work', 'lua': 'Map Lua'}
    return ''.join(f'<li><span class="tag t-need-{esc(n.get("status", ""))}">{esc(lab.get(n.get("status"), n.get("status", "")))}'
                   f'</span> {esc(n["what"])}</li>' for n in d.get('needs', []))


def size_rules():
    r = DUNGEONS['rules']
    return r


# ---------------------------------------------------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------------------------------------------------
ENV = load('world/environment.yml')


def env_table(key):
    rows = ''.join(f'<tr><td><b>{esc(x["name"])}</b></td><td>{esc(x.get("where", ""))}</td>'
                   f'<td class="num">{esc(x.get("count", ""))}</td><td>{esc(x.get("does", ""))}</td></tr>'
                   for x in ENV.get(key, []) if x.get('count') != 0)
    return ('<div class="tablewrap"><table class="tbl compact"><thead><tr><th>What</th><th>Where</th><th>Count</th>'
            '<th>What it does</th></tr></thead><tbody>' + rows + '</tbody></table></div>')


# ---------------------------------------------------------------------------------------------------------------
# Directives and items
# ---------------------------------------------------------------------------------------------------------------
DIRECTIVES = load('systems/directives.yml')
ITEMS = load('systems/items.yml')


def directive_rows(optional):
    rows = []
    for d in DIRECTIVES['directives']:
        if bool(d.get('optional')) != optional:
            continue
        late = ' <span class="tag t-small">built last</span>' if d.get('built') else ''
        rows.append(f'<tr><td><b>{esc(d["name"])}</b>{late}</td><td>{esc(d.get("hint", ""))}</td>'
                    f'<td class="num">{num(d.get("experience", 0))}</td>'
                    f'<td class="muted"><q>{esc(d.get("lantern", ""))}</q></td></tr>')
    return ''.join(rows)


def directive_table(optional):
    return ('<div class="tablewrap"><table class="tbl compact"><thead><tr><th>Directive</th><th>Where it sends the '
            'party</th><th>Experience</th><th>The Lantern, when it is done</th></tr></thead><tbody>'
            + directive_rows(optional) + '</tbody></table></div>')


def directive_totals():
    main = [d for d in DIRECTIVES['directives'] if not d.get('optional')]
    opt = [d for d in DIRECTIVES['directives'] if d.get('optional')]
    return len(main), len(opt), sum(d.get('experience', 0) for d in main), sum(d.get('experience', 0) for d in opt)


def item_groups():
    groups = {'Seeds': [], 'Type seeds': [], 'Living grafts': [], 'The Arborist’s Livery': [], 'Other': []}
    for key, it in ITEMS['items'].items():
        if 'seed' in it:
            groups['Seeds'].append(it)
        elif 'type_seed' in it:
            groups['Type seeds'].append(it)
        elif 'implant' in it:
            groups['Living grafts'].append(it)
        elif 'set' in it:
            groups['The Arborist’s Livery'].append(it)
        else:
            groups['Other'].append(it)
    return groups


def items_html():
    out = []
    for title, items in item_groups().items():
        if not items:
            continue
        rows = ''.join(f'<tr><td><b>{esc(it.get("name", ""))}</b></td><td class="muted">{esc(it.get("notes", ""))}</td></tr>'
                       for it in items)
        out.append(doc(f'{title} ({len(items)})',
                       '<div class="tablewrap"><table class="tbl compact"><tbody>' + rows + '</tbody></table></div>'))
    return ''.join(out)


# ---------------------------------------------------------------------------------------------------------------
# Revision 2: breakables, water, ambushes
# ---------------------------------------------------------------------------------------------------------------
BREAK = load('world/breakables.yml')
BUILT_LABEL = {'indoor': 'Destructible', 'row': 'Fixture row', 'missile': 'Shot down'}


def room_names(key, room):
    d = DUNGEON_BY_ID.get(key)
    if d is None or room is None:
        return str(room or '')
    by_n = {r['n']: r['name'] for r in d['rooms']}
    parts = [x.strip() for x in str(room).split(',')]
    return ', '.join(by_n.get(int(x), x) if x.isdigit() else x for x in parts)


def breakables_table(key):
    items = BREAK['maps'].get(key, {}).get('breakables', [])
    if not items:
        return ''
    rows = ''.join(
        f'<tr><td><b>{esc(x.get("what", ""))}</b></td><td>{esc(x.get("where") or room_names(key, x.get("room")))}</td>'
        f'<td class="num">{esc(x.get("count", ""))}</td><td class="num">{esc(x.get("hp", "")) if x.get("hp") else ""}</td>'
        f'<td>{esc(x.get("does", ""))}</td>'
        f'<td><span class="tag t-built-{esc(x.get("built", ""))}">{esc(BUILT_LABEL.get(x.get("built"), x.get("built", "")))}</span></td></tr>'
        for x in items)
    return ('<div class="tablewrap"><table class="tbl compact"><thead><tr><th>What breaks</th><th>Where</th><th>Count</th>'
            '<th>Hit points</th><th>What breaking it does</th><th>Built as</th></tr></thead><tbody>' + rows
            + '</tbody></table></div>')


def breakables_count(key=None, built=None):
    total = 0
    for k, m in BREAK['maps'].items():
        if key is not None and k != key:
            continue
        for x in m.get('breakables', []):
            if isinstance(x.get('count'), int) and (built is None or x.get('built') == built):
                total += x['count']
    return total


def water_table(key):
    items = BREAK['maps'].get(key, {}).get('water', [])
    if not items:
        return ''
    rows = ''.join(
        f'<tr><td><b>{esc(x.get("name", ""))}</b></td><td class="num">{num(x.get("across", ""))}</td>'
        f'<td class="num">{num(x.get("depth", ""))}</td><td>{esc(x.get("down_there", ""))}</td>'
        f'<td class="muted">{esc(x.get("out", ""))}</td></tr>' for x in items)
    return ('<div class="tablewrap"><table class="tbl compact"><thead><tr><th>Water</th><th>Across</th><th>Depth</th>'
            '<th>What is down there</th><th>The way out</th></tr></thead><tbody>' + rows + '</tbody></table></div>')


def water_maps():
    return [k for k, m in BREAK['maps'].items() if m.get('water')]


def ambush_count(key=None):
    return sum(len(m.get('ambushes', [])) for k, m in BREAK['maps'].items() if key is None or k == key)


def ambush_summary():
    for head, rows in md_tables('combat/AMBUSH_TABLE.md'):
        if head and head[0] == 'Map':
            return table_html(head, rows)
    return ''


def ambush_section(name):
    return md_section('combat/AMBUSH_TABLE.md', r'^## ' + re.escape(name) + r'\s*$')


def ambush_starred():
    """The ambushes the combat lane marked as the ones to remember: (map, title, what the player sees)."""
    out, cur_map, cur = [], '', None
    for line in (B / 'combat/AMBUSH_TABLE.md').read_text().split('\n'):
        if line.startswith('## '):
            cur_map = line[3:].strip()
        elif line.startswith('### '):
            cur = [cur_map, re.sub(r'^\S+\s+', '', line[4:]).replace('\u2605', '').strip(), ''] if '\u2605' in line else None
            if cur:
                out.append(cur)
        elif cur and line.startswith('- **The player sees and hears:**'):
            cur[2] = line.split(':**', 1)[1].strip()
    return out
