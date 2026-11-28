"""Lane K3's dungeon plans: room and link data, checks, the to-scale drawing and the PLAN.md tables.

A plan (maps/<key>/plan.py) lists rooms (outline in whole map units, x east, y north, floor and ceiling as absolute z)
and links between them. `run(plan)`:

- checks every wall link the way the Studio builds an opening: the two rooms have parallel facing walls with a gap of
  1-512 units and a shared stretch at least as long as the opening's width; rooms whose heights overlap must not
  overlap on the plan; every room is reached from the start;
- writes plan.svg and plan.png (rooms by floor band, numbers, doors, stairs, the critical path, secrets dashed);
- rewrites the generated tables in PLAN.md between the `<!-- rooms -->` and `<!-- links -->` markers.

Opt-in keys of a plan (lane K3b, map 2; plans without them draw exactly as before):
- `panels`: [(label, zmin, zmax), ...]: draw one plan per floor range, side by side at one scale (stacked levels of a
  tower or deck dungeon). A room is drawn in every panel its floor range touches.
- `panel_columns`: panels per row (default 2).
- `bands`: the plan's own floor-height colour bands, in the form of BANDS.

The builder writes gen.py from plan.py's numbers; the plan is not a Studio file.
"""
import html
import math
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ngon, rect  # noqa: E402,F401  (re-exported for the plans)

LINK_KINDS = {
    # kind: (label, colour, dashed)
    'open': ('opening', '#b9a58a', False),
    'door': ('door', '#e0a040', False),
    'iris': ('iris door', '#d0508a', False),
    'sealed': ('sealed until the boss dies', '#ff4a3a', False),
    'gate': ('gate (lever or event)', '#ffb000', False),
    'secret': ('secret door', '#8fd0ff', True),
    'drop': ('hole in the floor (one way down)', '#c080ff', False),
    'ladder': ('ladder', '#80e0a0', False),
    'exit': ('exit to Kreegfall', '#ffffff', False),
}

BANDS = [  # (lowest floor of the band, fill, label)
    (-99999, '#1f2b48', 'below -1000'),
    (-1000, '#24406a', '-1000 to -601'),
    (-600, '#2f5d7c', '-600 to -201'),
    (-200, '#5b5148', '-200 to 191 (ground)'),
    (192, '#7a5a3a', '192 to 575'),
    (576, '#9a6a2a', '576 and up'),
]


class Room:
    def __init__(self, num, rid, name, outline, floor, ceiling, theme, contents='', kind='room', slope=None,
                 to=None, path=None, width=None, notes='', features=(), spec=None, label_at=None):
        self.num, self.id, self.name = num, rid, name
        self.outline = outline
        self.floor, self.ceiling, self.theme = floor, ceiling, theme
        self.contents, self.kind, self.notes = contents, kind, notes
        self.slope = slope            # compass side the floor runs to ('n', 's', 'e', 'w') or 'path'
        self.to = to                  # floor height at that side
        self.path, self.width = path, width
        self.spec = spec
        if label_at is not None:
            self.label_at = label_at
        self.features = list(features)   # (kind, points): level, liquid, catwalk, flight, pillar, prop

    @property
    def low(self):
        return min(self.floor, self.to if self.to is not None else self.floor)

    @property
    def high_floor(self):
        return max(self.floor, self.to if self.to is not None else self.floor)


class Link:
    def __init__(self, a, b, kind='open', width=256, critical=False, note='', along=None):
        self.a, self.b, self.kind, self.width = a, b, kind, width
        self.critical, self.note, self.along = critical, note, along
        self.at = None


def path_outline(points, width):
    """Outline (counter-clockwise) of a corridor along `points`, `width` wide, with mitred bends."""
    h = width / 2.0

    def offset(sign):
        out = []
        n = len(points)
        for i in range(n):
            if i == 0 or i == n - 1:
                p, q = (points[0], points[1]) if i == 0 else (points[-2], points[-1])
                dx, dy = q[0] - p[0], q[1] - p[1]
                ln = math.hypot(dx, dy)
                nx, ny = -dy / ln * sign, dx / ln * sign
                base = points[i]
                out.append([round(base[0] + nx * h), round(base[1] + ny * h)])
                continue
            p0, p1, p2 = points[i - 1], points[i], points[i + 1]
            d0 = (p1[0] - p0[0], p1[1] - p0[1])
            d1 = (p2[0] - p1[0], p2[1] - p1[1])
            l0, l1 = math.hypot(*d0), math.hypot(*d1)
            n0 = (-d0[1] / l0 * sign, d0[0] / l0 * sign)
            n1 = (-d1[1] / l1 * sign, d1[0] / l1 * sign)
            m = (n0[0] + n1[0], n0[1] + n1[1])
            ml = math.hypot(*m)
            m = (m[0] / ml, m[1] / ml)
            k = h / (m[0] * n0[0] + m[1] * n0[1])
            out.append([round(p1[0] + m[0] * k), round(p1[1] + m[1] * k)])
        return out

    left = offset(1)
    right = offset(-1)
    poly = right + left[::-1]
    if area(poly) < 0:
        poly = poly[::-1]
    return poly


def clip(poly, axis, value, keep='lt'):
    """The part of a convex or simple polygon on one side of x = value (axis 0) or y = value (axis 1)."""
    def ins(p):
        return p[axis] <= value if keep == 'lt' else p[axis] >= value
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if ins(a):
            out.append(list(a))
        if ins(a) != ins(b):
            t = (value - a[axis]) / (b[axis] - a[axis])
            q = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]
            q[axis] = value
            out.append([round(q[0]), round(q[1])])
    return out


def area(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        a += x0 * y1 - x1 * y0
    return a / 2.0


def centroid(poly):
    a = area(poly)
    if abs(a) < 1e-6:
        return sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
    cx = cy = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        c = x0 * y1 - x1 * y0
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    return cx / (6 * a), cy / (6 * a)


def inside(pt, poly):
    x, y = pt
    c = False
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def facing(pa, pb, max_gap=512):
    """The longest pair of parallel facing walls of two counter-clockwise outlines: (overlap, gap, midpoint,
    normal of A's wall) or None."""
    best = None
    for i in range(len(pa)):
        a0, a1 = pa[i], pa[(i + 1) % len(pa)]
        tx, ty = a1[0] - a0[0], a1[1] - a0[1]
        la = math.hypot(tx, ty)
        if la == 0:
            continue
        tx, ty = tx / la, ty / la
        nx, ny = ty, -tx
        for j in range(len(pb)):
            b0, b1 = pb[j], pb[(j + 1) % len(pb)]
            ux, uy = b1[0] - b0[0], b1[1] - b0[1]
            lb = math.hypot(ux, uy)
            if lb == 0:
                continue
            ux, uy = ux / lb, uy / lb
            if ux * tx + uy * ty > -0.9998:
                continue
            gap = (b0[0] - a0[0]) * nx + (b0[1] - a0[1]) * ny
            if not (0.5 < gap <= max_gap):
                continue
            s0 = 0.0
            s1 = la
            t0 = (b0[0] - a0[0]) * tx + (b0[1] - a0[1]) * ty
            t1 = (b1[0] - a0[0]) * tx + (b1[1] - a0[1]) * ty
            lo, hi = max(s0, min(t0, t1)), min(s1, max(t0, t1))
            ov = hi - lo
            if ov <= 0:
                continue
            mid = (lo + hi) / 2
            mx, my = a0[0] + tx * mid + nx * gap / 2, a0[1] + ty * mid + ny * gap / 2
            if best is None or ov > best[0]:
                best = (ov, gap, (mx, my), (nx, ny), (tx, ty))
    return best


def bbox(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def polys_overlap(pa, pb):
    ax0, ay0, ax1, ay1 = bbox(pa)
    bx0, by0, bx1, by1 = bbox(pb)
    x0, y0, x1, y1 = max(ax0, bx0), max(ay0, by0), min(ax1, bx1), min(ay1, by1)
    if x0 >= x1 or y0 >= y1:
        return False
    step = 32
    y = y0 + step / 2
    while y < y1:
        x = x0 + step / 2
        while x < x1:
            if inside((x, y), pa) and inside((x, y), pb):
                return True
            x += step
        y += step
    return False


def check(plan):
    rooms = {r.id: r for r in plan['rooms']}
    errors = []
    for r in plan['rooms']:
        if r.path:
            r.outline = path_outline(r.path, r.width)
        if area(r.outline) <= 0:
            errors.append(f'{r.id}: outline is not counter-clockwise')
        if r.ceiling <= r.high_floor:
            errors.append(f'{r.id}: ceiling {r.ceiling} not above floor {r.high_floor}')
    for ln in plan['links']:
        a, b = rooms.get(ln.a), rooms.get(ln.b)
        if a is None or b is None:
            errors.append(f'link {ln.a}-{ln.b}: unknown room')
            continue
        if ln.kind in ('drop', 'ladder'):
            if ln.kind == 'drop' and not polys_overlap(a.outline, b.outline):
                errors.append(f'drop {ln.a}->{ln.b}: rooms do not overlap on the plan')
            ln.at = centroid(a.outline) if ln.kind == 'drop' else None
            if ln.kind == 'ladder':
                f = facing(a.outline, b.outline)
                ln.at = f[2] if f else centroid(b.outline)
            continue
        if ln.kind == 'exit':
            continue
        f = facing(a.outline, b.outline)
        if f is None:
            errors.append(f'link {ln.a}-{ln.b}: no parallel facing walls within 512')
            continue
        w = ln.width if isinstance(ln.width, (int, float)) else 0
        if f[0] + 0.5 < w:
            errors.append(f'link {ln.a}-{ln.b}: shared wall {f[0]:.0f} shorter than the opening {w}')
        ln.at = f[2]
        ln.normal = f[3]
        ln.tangent = f[4]
        ln.gap = f[1]
    rl = plan['rooms']
    for i in range(len(rl)):
        for j in range(i + 1, len(rl)):
            a, b = rl[i], rl[j]
            if a.ceiling <= b.low or b.ceiling <= a.low:
                continue
            if polys_overlap(a.outline, b.outline):
                errors.append(f'{a.id} and {b.id} overlap on the plan at overlapping heights')
    # reachability from the start room (secret and sealed links count)
    adj = {r.id: set() for r in rl}
    for ln in plan['links']:
        if ln.a in adj and ln.b in adj:
            adj[ln.a].add(ln.b)
            if ln.kind != 'drop':
                adj[ln.b].add(ln.a)
    seen, todo = set(), [plan['start']]
    while todo:
        k = todo.pop()
        if k in seen:
            continue
        seen.add(k)
        todo.extend(adj[k] - seen)
    for r in rl:
        if r.id not in seen:
            errors.append(f'{r.id} is not reached from {plan["start"]}')
    return errors


def band(z, bands=BANDS):
    out = bands[0]
    for b in bands:
        if z >= b[0]:
            out = b
    return out


def svg(plan, scale):
    rl = plan['rooms']
    bands = plan.get('bands', BANDS)
    pts = [p for r in rl for p in r.outline]
    if plan.get('_extent'):
        x0, y0, x1, y1 = plan['_extent']
    else:
        x0, y0 = min(p[0] for p in pts) - 500, min(p[1] for p in pts) - 700
        x1, y1 = max(p[0] for p in pts) + 500, max(p[1] for p in pts) + 400
    if scale is None:
        scale = min(0.16, 1500.0 / (x1 - x0), 1500.0 / (y1 - y0))
    head = 64
    W = max((x1 - x0) * scale, 900)
    pad = (W - (x1 - x0) * scale) / 2
    H = (y1 - y0) * scale + head
    legend_h = 140 if plan.get('_legend', True) else 0
    H_total = H + legend_h

    def X(x):
        return (x - x0) * scale + pad

    def Y(y):
        return (y1 - y) * scale + head

    def P(poly):
        return ' '.join(f'{X(p[0]):.1f},{Y(p[1]):.1f}' for p in poly)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H_total:.0f}" width="{W:.0f}" '
           f'height="{H_total:.0f}" font-family="DejaVu Sans, Arial, sans-serif">',
           f'<rect width="100%" height="100%" fill="#121014"/>']
    g = 512
    gx = math.floor(x0 / g) * g
    while gx <= x1:
        out.append(f'<line x1="{X(gx):.1f}" y1="{head}" x2="{X(gx):.1f}" y2="{H:.1f}" stroke="#221e24" stroke-width="1"/>')
        gx += g
    gy = math.floor(y0 / g) * g
    while gy <= y1:
        out.append(f'<line x1="0" y1="{Y(gy):.1f}" x2="{W:.1f}" y2="{Y(gy):.1f}" stroke="#221e24" stroke-width="1"/>')
        gy += g
    order = sorted(rl, key=lambda r: r.floor)
    for r in order:
        fill = band(r.floor, bands)[1]
        dash = ' stroke-dasharray="7 5"' if r.kind == 'secret' else ''
        stroke = '#8fd0ff' if r.kind == 'secret' else ('#ff6a3a' if r.kind == 'boss' else '#d8c8b0')
        sw = 2.6 if r.kind == 'boss' else 1.4
        op = 0.55 if r.kind == 'over' else 0.92
        out.append(f'<polygon points="{P(r.outline)}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" '
                   f'stroke-width="{sw}"{dash}><title>{html.escape(f"{r.num} {r.name}")}</title></polygon>')
        if r.slope and r.slope != 'path':
            bx0, by0, bx1, by1 = bbox(r.outline)
            n = 7
            for k in range(1, n):
                if r.slope in ('n', 's'):
                    yy = by0 + (by1 - by0) * k / n
                    out.append(f'<line x1="{X(bx0) + 2:.1f}" y1="{Y(yy):.1f}" x2="{X(bx1) - 2:.1f}" y2="{Y(yy):.1f}" '
                               f'stroke="#e8dcc8" stroke-opacity="0.45" stroke-width="1"/>')
                else:
                    xx = bx0 + (bx1 - bx0) * k / n
                    out.append(f'<line x1="{X(xx):.1f}" y1="{Y(by0) - 2:.1f}" x2="{X(xx):.1f}" y2="{Y(by1) + 2:.1f}" '
                               f'stroke="#e8dcc8" stroke-opacity="0.45" stroke-width="1"/>')
            up = r.slope if r.to > r.floor else {'n': 's', 's': 'n', 'e': 'w', 'w': 'e'}[r.slope]
            cx, cy = centroid(r.outline)
            dx, dy = {'n': (0, 1), 's': (0, -1), 'e': (1, 0), 'w': (-1, 0)}[up]
            L = min(bx1 - bx0, by1 - by0, 500) * 0.45 if up in ('e', 'w') else min(by1 - by0, 700) * 0.35
            out.append(f'<line x1="{X(cx - dx * L):.1f}" y1="{Y(cy - dy * L):.1f}" x2="{X(cx + dx * L):.1f}" '
                       f'y2="{Y(cy + dy * L):.1f}" stroke="#ffe0a0" stroke-width="2" marker-end="url(#up)"/>')
    feat_style = {'level': ('none', '#f4ead8', '5 3', 1.2), 'liquid': ('#ff6a2a', '#ff8a4a', '', 0.8),
                  'tar': ('#050405', '#6a6070', '', 0.8), 'acid': ('#6ad040', '#8af060', '', 0.8),
                  'catwalk': ('#d8c8a0', '#f4ead8', '', 0.8), 'pillar': ('#0d0b0e', '#a89880', '', 1.0),
                  'sky': ('none', '#ff9a9a', '2 3', 1.5), 'prop': ('#ffd060', '#ffd060', '', 1.0),
                  'ground': ('#3a3440', '#f4ead8', '5 3', 1.0)}
    for r in order:
        for kind, fp in r.features:
            if kind == 'flight':
                (ax, ay), (bx, by) = fp
                out.append(f'<line x1="{X(ax):.1f}" y1="{Y(ay):.1f}" x2="{X(bx):.1f}" y2="{Y(by):.1f}" '
                           f'stroke="#ffe0a0" stroke-width="5" stroke-dasharray="2 2" marker-end="url(#up)"/>')
                continue
            if kind == 'spot':
                for (sx, sy) in fp:
                    out.append(f'<circle cx="{X(sx):.1f}" cy="{Y(sy):.1f}" r="4" fill="#9af070" stroke="#121014"/>')
                continue
            fill, stroke, dash, op = feat_style[kind]
            d = f' stroke-dasharray="{dash}"' if dash else ''
            fo = f' fill-opacity="{0.55 if kind in ("liquid", "acid") else op}"' if fill != 'none' else ''
            out.append(f'<polygon points="{P(fp)}" fill="{fill}"{fo} stroke="{stroke}" stroke-width="1.2"{d}/>')
    for r in order:
        if r.kind in ('boss', 'secret') and r.features:
            dash = ' stroke-dasharray="7 5"' if r.kind == 'secret' else ''
            col = '#8fd0ff' if r.kind == 'secret' else '#ff6a3a'
            out.append(f'<polygon points="{P(r.outline)}" fill="none" stroke="{col}" stroke-width="2.6"{dash}/>')
    out.insert(2, '<defs><marker id="up" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" '
                  'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#ffe0a0"/></marker>'
                  '<marker id="crit" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" '
                  'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#ff5a2a"/></marker></defs>')
    rooms = {r.id: r for r in rl}
    # critical path: through room centres and link points in order
    crit = plan.get('critical', [])
    runs = crit if crit and isinstance(crit[0], (list, tuple)) else [crit]
    for crit in runs:
        if not crit:
            continue
        pts_c = []
        for i, rid in enumerate(crit):
            rm = rooms[rid]
            if rm.path:
                seq = rm.path
                if pts_c and math.dist(pts_c[-1], seq[-1]) < math.dist(pts_c[-1], seq[0]):
                    seq = seq[::-1]
                pts_c.extend(tuple(p) for p in seq)
            else:
                pts_c.append(centroid(rm.outline))
            if i + 1 < len(crit):
                ln = next((l for l in plan['links'] if {l.a, l.b} == {rid, crit[i + 1]}), None)
                if ln is not None and ln.at is not None:
                    pts_c.append(ln.at)
        d = ' '.join(f'{X(p[0]):.1f},{Y(p[1]):.1f}' for p in pts_c)
        out.append(f'<polyline points="{d}" fill="none" stroke="#ff5a2a" stroke-width="4" stroke-opacity="0.85" '
                   f'stroke-linejoin="round"/>')
    for ln in plan['links']:
        if ln.at is None:
            continue
        label, col, dashed = LINK_KINDS[ln.kind]
        x, y = ln.at
        if ln.kind == 'drop':
            out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="7" fill="none" stroke="{col}" stroke-width="3"/>'
                       f'<line x1="{X(x) - 5:.1f}" y1="{Y(y) - 5:.1f}" x2="{X(x) + 5:.1f}" y2="{Y(y) + 5:.1f}" '
                       f'stroke="{col}" stroke-width="2"/>')
            continue
        if ln.kind == 'ladder':
            out.append(f'<rect x="{X(x) - 5:.1f}" y="{Y(y) - 5:.1f}" width="10" height="10" fill="{col}"/>')
            continue
        tx, ty = ln.tangent
        w = ln.width if isinstance(ln.width, (int, float)) else 256
        hx, hy = tx * w / 2, ty * w / 2
        dash = ' stroke-dasharray="4 3"' if dashed else ''
        sw = 5 if ln.kind != 'open' else 4
        out.append(f'<line x1="{X(x - hx):.1f}" y1="{Y(y - hy):.1f}" x2="{X(x + hx):.1f}" y2="{Y(y + hy):.1f}" '
                   f'stroke="{col}" stroke-width="{sw}"{dash}><title>{html.escape(label)}</title></line>')
    if plan.get('exit'):
        rid, (x, y) = plan['exit']
        out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="9" fill="#ffffff"/>'
                   f'<text x="{X(x) + 12:.1f}" y="{Y(y) + 4:.1f}" fill="#ffffff" font-size="12">exit</text>')
    for r in rl:
        cx, cy = r.label_at if hasattr(r, 'label_at') else centroid(r.outline)
        rr = 10 if r.num < 10 else 12
        out.append(f'<circle cx="{X(cx):.1f}" cy="{Y(cy):.1f}" r="{rr}" fill="#121014" fill-opacity="0.85" '
                   f'stroke="#e8dcc8" stroke-width="1"/>'
                   f'<text x="{X(cx):.1f}" y="{Y(cy) + 4:.1f}" fill="#f4ead8" font-size="11" text-anchor="middle" '
                   f'font-weight="bold">{r.num}</text>')
    # scale bar and north
    sb = 1024
    out.append(f'<line x1="20" y1="{H - 24:.1f}" x2="{20 + sb * scale:.1f}" y2="{H - 24:.1f}" stroke="#f4ead8" '
               f'stroke-width="3"/><text x="20" y="{H - 32:.1f}" fill="#f4ead8" font-size="12">1024 units '
               f'(grid 512)</text>')
    out.append(f'<text x="{W - 30:.1f}" y="{head + 22}" fill="#f4ead8" font-size="16" text-anchor="middle">N</text>'
               f'<line x1="{W - 30:.1f}" y1="{head + 54}" x2="{W - 30:.1f}" y2="{head + 30}" stroke="#f4ead8" '
               f'stroke-width="2" marker-end="url(#up)"/>')
    out.append(f'<rect x="0" y="0" width="{W:.1f}" height="{head}" fill="#19161b"/>')
    out.append(f'<text x="20" y="28" fill="#f4ead8" font-size="18" font-weight="bold">'
               f'{html.escape(plan["title"])}</text>')
    out.append(f'<text x="20" y="48" fill="#bfb2a0" font-size="12">{html.escape(plan["subtitle"])}</text>')
    # legend
    if not legend_h:
        out.append('</svg>')
        return '\n'.join(out)
    ly = H + 16
    out.append(f'<rect x="0" y="{H:.1f}" width="{W:.1f}" height="{legend_h}" fill="#19161b"/>')
    x = 20
    out.append(f'<text x="{x}" y="{ly + 4}" fill="#f4ead8" font-size="12" font-weight="bold">Floor height</text>')
    used = sorted({band(r.floor, bands) for r in plan.get('_band_rooms', rl)}, key=lambda b: b[0])
    for i, b in enumerate(used):
        yy = ly + 16 + i * 18
        out.append(f'<rect x="{x}" y="{yy}" width="22" height="12" fill="{b[1]}" stroke="#d8c8b0" stroke-width="1"/>'
                   f'<text x="{x + 30}" y="{yy + 10}" fill="#d8c8b0" font-size="11">{b[2]}</text>')
    x = 230
    out.append(f'<text x="{x}" y="{ly + 4}" fill="#f4ead8" font-size="12" font-weight="bold">Links</text>')
    kinds = [k for k in LINK_KINDS if any(l.kind == k for l in plan.get('_legend_links', plan['links']))]
    for i, k in enumerate(kinds):
        label, col, dashed = LINK_KINDS[k]
        yy = ly + 16 + (i % 5) * 18
        xx = x + (i // 5) * 170
        dash = ' stroke-dasharray="4 3"' if dashed else ''
        out.append(f'<line x1="{xx}" y1="{yy + 6}" x2="{xx + 22}" y2="{yy + 6}" stroke="{col}" stroke-width="5"{dash}/>'
                   f'<text x="{xx + 30}" y="{yy + 10}" fill="#d8c8b0" font-size="11">{label}</text>')
    x = 620
    items = [('<line x1="{x}" y1="{y}" x2="{x2}" y2="{y}" stroke="#ff5a2a" stroke-width="4"/>', 'critical path'),
             ('<rect x="{x}" y="{y0}" width="22" height="12" fill="none" stroke="#8fd0ff" stroke-dasharray="5 3"/>',
              'secret room'),
             ('<rect x="{x}" y="{y0}" width="22" height="12" fill="none" stroke="#ff6a3a" stroke-width="2.5"/>',
              'boss room'),
             ('<line x1="{x}" y1="{y}" x2="{x2}" y2="{y}" stroke="#ffe0a0" stroke-width="2" marker-end="url(#up)"/>',
              'stair or ramp, arrow points up'),
             ('<rect x="{x}" y="{y0}" width="22" height="12" fill="none" stroke="#f4ead8" stroke-dasharray="5 3"/>',
              'level (terrace, ledge, sunken bed)'),
             ('<rect x="{x}" y="{y0}" width="7" height="12" fill="#ff6a2a"/><rect x="{x2m}" y="{y0}" width="7" '
              'height="12" fill="#050405" stroke="#6a6070"/><rect x="{x3m}" y="{y0}" width="7" height="12" '
              'fill="#d8c8a0"/>', 'ichor or lava, tar, catwalk or bridge')]
    out.append(f'<text x="{x}" y="{ly + 4}" fill="#f4ead8" font-size="12" font-weight="bold">Marks</text>')
    for i, (tpl, label) in enumerate(items):
        yy = ly + 16 + i * 18
        out.append(tpl.format(x=x, y=yy + 6, x2=x + 22, y0=yy, x2m=x + 8, x3m=x + 16) +
                   f'<text x="{x + 30}" y="{yy + 10}" fill="#d8c8b0" font-size="11">{label}</text>')
    out.append('</svg>')
    return '\n'.join(out)


def svg_panels(plan, scale):
    """One plan per floor range (`plan['panels']`), all at one scale and extent, `panel_columns` to a row; the legend
    under the last panel. Links and the critical path are drawn in each panel that holds one of their rooms."""
    import re
    rl = plan['rooms']
    pts = [p for r in rl for p in r.outline]
    ext = (min(p[0] for p in pts) - 500, min(p[1] for p in pts) - 700,
           max(p[0] for p in pts) + 500, max(p[1] for p in pts) + 400)
    if scale is None:
        scale = min(0.12, 1000.0 / (ext[2] - ext[0]), 1000.0 / (ext[3] - ext[1]))
    panels = plan['panels']
    crit = plan.get('critical', [])
    subs = []
    for i, (label, zmin, zmax) in enumerate(panels):
        ids = {r.id for r in rl if r.low <= zmax and r.high_floor >= zmin}
        runs = []
        for whole in (crit if crit and isinstance(crit[0], (list, tuple)) else [crit]):
            cur = []
            for rid in whole:
                if rid in ids:
                    cur.append(rid)
                elif cur:
                    runs.append(cur)
                    cur = []
            if cur:
                runs.append(cur)
        sub = dict(plan)
        sub['rooms'] = [r for r in rl if r.id in ids]
        sub['links'] = [ln for ln in plan['links'] if ln.a in ids or ln.b in ids]
        sub['critical'] = runs
        sub['exit'] = plan['exit'] if plan.get('exit') and plan['exit'][0] in ids else None
        sub['title'] = label
        sub['subtitle'] = f'Floors {zmin} to {zmax} · {len(sub["rooms"])} rooms'
        sub['_extent'] = ext
        sub['_legend'] = i == len(panels) - 1
        sub['_band_rooms'] = rl
        sub['_legend_links'] = plan['links']
        subs.append(svg(sub, scale))
    cols = plan.get('panel_columns', 2)
    head = 56
    sizes = [tuple(int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', s).groups()) for s in subs]
    col_w = max(w for w, _ in sizes)
    rows = [sizes[k:k + cols] for k in range(0, len(sizes), cols)]
    row_h = [max(h for _, h in row) for row in rows]
    W = col_w * min(cols, len(subs)) + 12 * (min(cols, len(subs)) - 1)
    H = head + sum(row_h) + 12 * (len(rows) - 1)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'font-family="DejaVu Sans, Arial, sans-serif">', '<rect width="100%" height="100%" fill="#0b0a0c"/>',
           f'<text x="20" y="30" fill="#f4ead8" font-size="20" font-weight="bold">{html.escape(plan["title"])}</text>',
           f'<text x="20" y="48" fill="#bfb2a0" font-size="12">{html.escape(plan["subtitle"])}</text>']
    y = head
    k = 0
    for ri, row in enumerate(rows):
        x = 0
        for _ in row:
            body = subs[k].replace('<svg xmlns="http://www.w3.org/2000/svg" ', f'<svg x="{x}" y="{y}" ', 1)
            out.append(body)
            x += col_w + 12
            k += 1
        y += row_h[ri] + 12
    out.append('</svg>')
    return '\n'.join(out)


def fmt_size(r):
    x0, y0, x1, y1 = bbox(r.outline)
    shape = r.shape if hasattr(r, 'shape') else ''
    s = f'{x1 - x0} × {y1 - y0}'
    return f'{s} {shape}'.strip()


def heights(r):
    if r.to is not None and r.to != r.floor:
        f = f'{r.floor} → {r.to} ({r.slope})' if r.slope != 'path' else f'{r.floor} → {r.to} (along path)'
    else:
        f = str(r.floor)
    return f, str(r.ceiling)


def rooms_table(plan):
    rows = ['| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |',
            '| ---: | --- | --- | --- | --- | --- | --- | --- |']
    for r in plan['rooms']:
        f, c = heights(r)
        name = r.name + (' *(secret)*' if r.kind == 'secret' else '') + (' **(boss)**' if r.kind == 'boss' else '')
        rows.append(f'| {r.num} | `{r.id}` | {name} | {fmt_size(r)} | {f} | {c} | {r.theme} | {r.contents} |')
    return '\n'.join(rows)


def outlines_table(plan):
    rows = ['| # | Outline points (x, y), counter-clockwise, or the build call |', '| ---: | --- |']
    for r in plan['rooms']:
        spec = getattr(r, 'spec', None) or ('path ' + str(r.path) + f', width {r.width}' if r.path else
                                             str([list(p) for p in r.outline]))
        rows.append(f'| {r.num} | `{spec}` |')
    return '\n'.join(rows)


def links_table(plan):
    rooms = {r.id: r for r in plan['rooms']}
    rows = ['| From | To | Kind | Width | Where (x, y) | Note |', '| --- | --- | --- | ---: | --- | --- |']
    for ln in plan['links']:
        a, b = rooms[ln.a], rooms[ln.b]
        where = f'{ln.at[0]:.0f}, {ln.at[1]:.0f}' if ln.at else ''
        crit = ' **critical**' if ln.critical else ''
        rows.append(f'| {a.num} {a.name} | {b.num} {b.name} | {LINK_KINDS[ln.kind][0]}{crit} | {ln.width} | {where} '
                    f'| {ln.note} |')
    return '\n'.join(rows)


def replace_between(text, tag, body):
    a, b = f'<!-- {tag} -->', f'<!-- /{tag} -->'
    if a not in text or b not in text:
        return text
    i, j = text.index(a) + len(a), text.index(b)
    return text[:i] + '\n' + body + '\n' + text[j:]


def stats(plan):
    rl = plan['rooms']
    pts = [p for r in rl for p in r.outline]
    w = max(p[0] for p in pts) - min(p[0] for p in pts)
    h = max(p[1] for p in pts) - min(p[1] for p in pts)
    floor_area = sum(area(r.outline) for r in rl)
    floors = sorted({r.floor for r in rl} | {r.to for r in rl if r.to is not None})
    return {'rooms': len(rl), 'width': w, 'depth': h, 'floor_area': floor_area, 'floors': floors,
            'links': len(plan['links']), 'secrets': sum(1 for r in rl if r.kind == 'secret')}


def run(plan, here, scale=None):
    errors = check(plan)
    st = stats(plan)
    print(f"{plan['title']}: {st['rooms']} rooms, {st['links']} links, footprint {st['width']} x {st['depth']}, "
          f"floor area {st['floor_area'] / 1e6:.1f}M, floors {st['floors']}")
    for e in errors:
        print('  ERROR', e)
    s = svg_panels(plan, scale) if plan.get('panels') else svg(plan, scale)
    with open(os.path.join(here, 'plan.svg'), 'w') as f:
        f.write(s)
    png = os.path.join(here, 'plan.png')
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    if chrome:
        import re
        m = re.search(r'width="(\d+)" height="(\d+)"', s)
        w, h = int(m.group(1)), int(m.group(2))
        page = os.path.join(here, '.plan_render.html')
        with open(page, 'w') as f:
            f.write(f'<html><body style="margin:0;background:#121014">{s}</body></html>')
        subprocess.run([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
                        f'--screenshot={png}', f'--window-size={w},{h}', 'file://' + page],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        os.remove(page)
    md = os.path.join(here, 'PLAN.md')
    if os.path.exists(md):
        with open(md) as f:
            text = f.read()
        text = replace_between(text, 'rooms', rooms_table(plan))
        text = replace_between(text, 'outlines', outlines_table(plan))
        text = replace_between(text, 'links', links_table(plan))
        summary = (f"{st['rooms']} rooms ({st['secrets']} secret), {st['links']} links; footprint "
                   f"{st['width']:,} × {st['depth']:,} units; floor area {st['floor_area'] / 1e6:.1f} million "
                   f"square units; floor heights {', '.join(str(z) for z in st['floors'])}.")
        text = replace_between(text, 'stats', summary)
        with open(md, 'w') as f:
            f.write(text)
    return errors
