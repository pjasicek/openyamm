"""The Implants page's pictures (pages.yml `visual: sockets | evolution | implants | adrenaline | drops`): HTML the
shared front end puts under a section's paragraphs (a page section's `html`), styled by the `.imp` rules in
tools/mm9_site/web/style.css.

Numbers come from the built world (implants.txt, HesperData.implants and implant_drops, the MAW balance file); the
two in-game pictures are crops kept beside this file (implants/: sockets.webp from the Implants view with all six
sockets filled, inspect.webp from an implant's inspect window, both cut from the 2026-11-26 implant review captures in
output/hesper_hive/review/implants/ki2). Icons: the implant masters of the Hesper art when present, else the world's
icons_x2; caste thumbnails from the bestiary portraits. Every link is checked against the book and every text against
the player-wording rule.
"""

from __future__ import annotations

import html
import re
import shutil
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CAPTURES = HERE / "implants"
MASTERS = ROOT / "level_generation/projects/hesper_hive/art/ui/finished"

SOCKETS = ["cranial", "neural", "cardiac", "dermal", "spinal", "optic"]
# Ring centres in sockets.webp (322 x 530), in per cent of its size.
SOCKET_PINS = {"cranial": (50.6, 14.5), "optic": (80.4, 19.1), "cardiac": (50.0, 45.5), "dermal": (18.0, 53.2),
               "neural": (81.4, 53.2), "spinal": (50.0, 74.7)}
# The drop chart's rows: a Kreegfall caste and its Vharakesh kin.
DROP_ROWS = [("Kreegan", ["Kreegan Drudge", "Brimstone Trooper"]), ("Pyre-Gogs", ["Pyre-Gog", "Brimstone Magog"]),
             ("Pit Lords", ["Pit Lord", "Crown Pit Lord"]), ("Lancers", ["Lancer"]), ("Harrowers", ["Harrower"]),
             ("Nobles", ["Noble"])]
FAR_REGIONS = {"shelf", "crown"}  # Vharakesh and its dungeons
LINK_MD = re.compile(r"\[([^\]]+)\]\(#quest-([\w-]+)\)")

esc = html.escape


def num(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


class Page:
    def __init__(self, book, implants: list[dict], out: Path, dev_re: re.Pattern):
        self.book, self.implants, self.out, self.dev_re = book, implants, out, dev_re
        self.links: list[str] = []
        self.by_socket = {s: [i for i in implants if i["socket"].lower() == s] for s in SOCKETS}
        self.drops = book.data.get("implant_drops") or {}
        self.img = out / "img/implants"
        self.img.mkdir(parents=True, exist_ok=True)
        self.map_names = {m["id"]: m["name"] for m in book.maps}
        self.map_regions = {m["id"]: m.get("region", "") for m in book.maps}
        self.icons = self._icons()

    # Links and images -------------------------------------------------------------------------------------------

    def a(self, route: str, label: str, cls: str = "") -> str:
        self.links.append(route)
        attr = f' class="{cls}"' if cls else ""
        return f'<a href="#{route}"{attr}>{esc(label)}</a>'

    def jump(self, target: str, inner: str, cls: str = "") -> str:
        """An in-page link (the front end scrolls to data-jump)."""
        attr = f' class="{cls}"' if cls else ""
        return f'<a href="#page-implants" data-jump="{target}"{attr}>{inner}</a>'

    def _icons(self) -> dict[int, str]:
        pictures = {}
        for line in (self.book_world() / "data_tables/items.txt").read_text(encoding="utf-8").splitlines()[2:]:
            cells = line.split("\t")
            if len(cells) > 1 and cells[0].isdigit():
                pictures[int(cells[0])] = cells[1]
        icons = {}
        for implant in self.implants:
            picture = pictures.get(implant["id"], "")
            source = MASTERS / f"{picture}_master.png"
            if not source.exists():
                source = self.book_world() / f"icons_x2/{picture}.png"
            rel = f"img/implants/{implant['id']}.webp"
            if source.exists():
                if not (self.out / rel).exists() or not self.book.skip_images:
                    icon = Image.open(source).convert("RGBA")
                    icon.thumbnail((144, 144), Image.LANCZOS)
                    icon.save(self.out / rel, "WEBP", quality=88, method=6)
                icons[implant["id"]] = rel
        return icons

    def book_world(self) -> Path:
        return ROOT / "output/hesper_hive/root/worlds/hesper"

    def capture(self, name: str) -> str | None:
        source = CAPTURES / name
        if not source.exists():
            return None
        shutil.copy2(source, self.img / name)
        return f"img/implants/{name}"

    def caste_thumb(self, monster_id: int) -> str | None:
        rel = f"img/implants/caste_{monster_id}.webp"
        if (self.out / rel).exists() and self.book.skip_images:
            return rel
        for source in (ROOT / f"output/hesper_site_monsters/{monster_id}.png",
                       self.out / f"img/monsters/{monster_id}.webp"):
            if source.exists():
                image = Image.open(source).convert("RGB")
                w, h = image.size
                image = image.crop((int(w * .30), int(h * .06), int(w * .70), int(h * .94)))
                image.thumbnail((96, 160), Image.LANCZOS)
                image.save(self.out / rel, "WEBP", quality=82, method=6)
                return rel
        return None

    def icon(self, implant: dict, cls: str = "imp-icon") -> str:
        src = self.icons.get(implant["id"])
        return f'<img class="{cls}" src="{src}" alt="" loading="lazy">' if src else f'<span class="{cls}"></span>'

    # Sources ----------------------------------------------------------------------------------------------------

    def sources(self, implant: dict) -> list[str]:
        """Each scripted source: its quest, the map point and the quest's level."""
        out = []
        for text in implant["sources"]:
            hit = LINK_MD.search(text)
            if not hit:
                out.append(esc(text))
                continue
            label, key = hit.groups()
            quest = self.book.quests.get(key) or {}
            parts = [self.a(f"quest-{key}", label)]
            step = next(iter(quest.get("steps") or []), None)
            if step:
                parts.append(self.a(f"map-{step['map']}-{step['poi']}", self.map_names.get(step["map"], step["map"]),
                                    "imp-map"))
            level = (quest.get("level") or {}).get("rec")
            if level:
                parts.append(f'<span class="level-badge" title="Recommended level">L{level}</span>')
            out.append(" ".join(parts))
        return out

    def socket_odds(self, socket: str) -> int:
        """1 in N: a random drop picks the socket evenly, then the implant evenly within it."""
        groups = self.drops.get("sockets") or []
        ids = {i["id"] for i in self.by_socket[socket]}
        group = next((g for g in groups if ids & set(g)), list(ids))
        return len(groups or SOCKETS) * max(len(group), 1)

    # Sections ---------------------------------------------------------------------------------------------------

    def sockets(self) -> str:
        shot = self.capture("sockets.webp")
        pins = "".join(f'<span class="imp-pin imp-s-{s}" style="left:{x}%;top:{y}%">{n}</span>'
                       for n, s in enumerate(SOCKETS, 1) for x, y in [SOCKET_PINS[s]])
        figure = (f'<figure class="imp-body"><div class="imp-body-img"><img src="{shot}" width="322" height="530" '
                  f'alt="The Implants view with all six sockets filled">{pins}</div>'
                  f'<figcaption>In game: the Implants view, all six sockets filled.</figcaption></figure>'
                  ) if shot else ""
        rows = []
        for n, socket in enumerate(SOCKETS, 1):
            items = self.by_socket[socket]
            icons = "".join(self.icon(i, "imp-mini") for i in items)
            names = ", ".join(esc(i["name"]) for i in items)
            rows.append(f'<li class="imp-s-{socket}">' + self.jump(
                f"imp-{socket}", f'<span class="imp-num">{n}</span><span class="imp-sock-name">{socket.capitalize()}'
                f'</span><span class="imp-sock-icons">{icons}</span><span class="imp-sock-list">{names}</span>',
                "imp-sock") + "</li>")
        return f'<div class="imp imp-sockets">{figure}<ol class="imp-sock-legend">{"".join(rows)}</ol></div>'

    def evolution(self) -> str:
        standard = self.implants[0]["evolve"] if self.implants else 250
        factor = self.maw_evolve_factor()
        maw = round(standard * factor)
        heart = next((i for i in self.implants if i["name"] == "Kreegan Heart"), self.implants[0])
        std = heart["effects"][0]["std"]
        at25 = (num(std[0] + std[1] * 25), num(std[2] + std[3] * 25))
        tracks = "".join(
            f'<div class="imp-evo-row"><span class="imp-evo-rule">{rule}</span><div class="imp-evo-bar">'
            f'<span style="width:{kills / maw * 100:.1f}%"><b>{kills:,} kills</b></span></div></div>'
            for rule, kills in (("Standard", standard), ("MAW", maw)))
        stage = (lambda tag, text: f'<div class="imp-evo-stage{" two" if tag == "II" else ""}">{self.icon(heart)}'
                 f'<span class="imp-tag">{tag}</span><span>{text}</span></div>')
        facts = ["<b>1</b> for each monster the party kills, in any world", "<b>10</b> for a Hesper boss",
                 "Counts only in a socket, on a member who is alive", "The count stays with the implant when moved"]
        shot = self.capture("inspect.webp")
        figure = (f'<figure class="imp-inspect"><img src="{shot}" width="718" height="514" loading="lazy" '
                  f'alt="Kreegan Heart I in the inspect window: kills 100 of 250 to II"><figcaption>In game: '
                  f'right-click an implant for its count. Kreegan Heart at skill 25: +{at25[0]} % now, '
                  f'+{at25[1]} % at stage II.</figcaption></figure>') if shot else ""
        return (f'<div class="imp imp-evo"><div class="imp-evo-main"><div class="imp-evo-flow">'
                f'{stage("I", "Found")}<div class="imp-evo-tracks">{tracks}</div>'
                f'{stage("II", "Evolved: about twice the effect")}</div>'
                f'<ul class="imp-facts">{"".join(f"<li>{f}</li>" for f in facts)}</ul></div>{figure}</div>')

    def maw_evolve_factor(self) -> float:
        path = ROOT / "output/hesper_hive/root/engine/rulesets/maw/worlds/hesper/balance.yml"
        balance = yaml.safe_load(path.read_text()) or {}
        return float((balance.get("implants") or {}).get("evolve_factor", 1.0))

    def bar(self, tag: str, base: float, per: float, scale: float, negative: bool = False) -> str:
        top = base + per * 50
        lo, hi = abs(base) / scale * 100, abs(top) / scale * 100
        sign = "−" if negative else "+"
        return (f'<div class="imp-bar-row{" two" if tag == "II" else ""}{" neg" if negative else ""}">'
                f'<span class="imp-tag">{tag}</span><div class="imp-bar"><span class="imp-grow" '
                f'style="width:{hi:.1f}%"></span><span class="imp-base" style="width:{lo:.1f}%"></span></div>'
                f'<span class="imp-val">{sign}{num(abs(base))} → <b>{sign}{num(abs(top))} %</b></span></div>')

    def card_scale(self) -> float:
        """One scale for every card: the largest gain any implant reaches (stage II at skill 50)."""
        return max(e["std"][2] + e["std"][3] * 50 for i in self.implants for e in i["effects"])

    def card(self, implant: dict) -> str:
        gains = [e for e in implant["effects"] if e["std"][0] >= 0]
        costs = [e for e in implant["effects"] if e["std"][0] < 0]
        effects = []
        for effect in gains:
            what, _, note = effect["what"].partition(" (")
            std = effect["std"]
            scale = self.card_scale()
            effects.append(f'<div class="imp-effect"><div class="imp-what">{esc(what)}'
                           f'{f" <small>({esc(note)}</small>" if note else ""}</div>'
                           f'{self.bar("I", std[0], std[1], scale)}{self.bar("II", std[2], std[3], scale)}</div>')
        if costs:
            names = " and ".join(esc(e["what"].replace(" (except Speed)", "").lower()) for e in costs)
            effects.append(f'<p class="imp-cost">Costs {names}: ' + self.jump("imp-adrenaline", "the trade-off")
                           + "</p>")
        where = self.sources(implant)
        found = "".join(f"<li>{w}</li>" for w in where)
        desc = re.sub(r"\s*\((?:\w+) implant\.\)\s*$", "", self.book_item_desc(implant["id"]))
        return (f'<article class="imp-card"><div class="imp-card-head">{self.icon(implant)}<div>'
                f'{self.a("item-" + str(implant["id"]), implant["name"], "imp-name")}'
                f'<p class="imp-flavor">{esc(desc)}</p></div></div>{"".join(effects)}'
                f'<div class="imp-where"><span class="imp-where-l">Found</span><ul>{found}'
                f'<li class="muted">or a random drop, 1 in {self.socket_odds(implant["socket"].lower())}</li>'
                f'</ul></div></article>')

    def book_item_desc(self, item_id: int) -> str:
        if not hasattr(self, "_descs"):
            self._descs = {}
            for line in (self.book_world() / "data_tables/items.txt").read_text(encoding="utf-8").splitlines()[2:]:
                cells = line.split("\t")
                if len(cells) > 16 and cells[0].isdigit():
                    self._descs[int(cells[0])] = cells[16].strip().strip('"')
        return self._descs.get(item_id, "")

    def cards(self) -> str:
        groups = []
        for socket in SOCKETS:
            items = self.by_socket[socket]
            if not items:
                continue
            count = f"{len(items)} implant{'s' if len(items) > 1 else ''}"
            groups.append(f'<section class="imp-group imp-s-{socket}" id="imp-{socket}"><h3><span class="imp-dot">'
                          f'</span>{socket.capitalize()} socket <span class="muted">{count}</span></h3>'
                          f'<div class="imp-cards">'
                          f'{"".join(self.card(i) for i in items)}</div></section>')
        key = ('<div class="imp-key"><span class="imp-bar-key"><span class="imp-bar"><span class="imp-grow" '
               'style="width:100%"></span><span class="imp-base" style="width:20%"></span></span></span>'
               '<span><b>Solid:</b> with no skill points. <b>Light:</b> what skill 50 adds.</span>'
               '<span><span class="imp-tag">I</span> found <span class="imp-tag two-key">II</span> evolved</span>'
               '</div>')
        return f'<div class="imp imp-list">{key}{"".join(groups)}</div>'

    def adrenaline(self) -> str:
        """The gland that trades stats for speed: each ruleset's two stages at skill 50, costs left, speed right."""
        gland = next((i for i in self.implants if any(e["std"][0] < 0 for e in i["effects"])), None)
        if gland is None:
            return ""
        speed = next(e for e in gland["effects"] if e["std"][0] >= 0)
        costs = [e for e in gland["effects"] if e["std"][0] < 0]

        def line(cls: str, lo: float, hi: float, label: str) -> str:
            end = "left" if cls == "up" else "right"  # the value sits past the bar's end
            return (f'<div class="imp-adr-bar {cls}"><span class="imp-track"><span class="imp-grow" '
                    f'style="width:{hi * 1.4:.1f}%"></span><span class="imp-base" style="width:{lo * 1.4:.1f}%">'
                    f'</span><i style="{end}:calc({hi * 1.4:.1f}% + 6px)">{label}</i></span></div>')

        def pct1(value: float) -> str:
            return f"{value:.1f}".rstrip("0").rstrip(".")

        rows = []
        for rule in ("Standard", "MAW"):
            for stage, b, p in (("I", 0, 1), ("II", 2, 3)):
                def values(effect):
                    return effect["maw"] if rule == "MAW" and effect["maw"] else effect["std"]
                left = []
                for k, effect in enumerate(costs):
                    v = values(effect)
                    lo, hi = abs(v[b]), abs(v[b] + v[p] * 50)
                    left.append(line(f"c{k}", lo, hi, f"−{pct1(hi)} %" if hi else "none"))
                v = values(speed)
                right = line("up", v[b], v[b] + v[p] * 50, f"−{pct1(v[b] + v[p] * 50)} %")
                two = " two" if stage == "II" else ""
                rows.append(f'<div class="imp-adr-row"><span class="imp-adr-rule">{rule} <span class="imp-tag{two}">'
                            f'{stage}</span></span><div class="imp-adr-left">{"".join(left)}</div>'
                            f'<div class="imp-adr-right">{right}</div></div>')
        legend = "".join(f'<span class="c{k}">{esc(e["what"].replace(" (except Speed)", ", not Speed"))}</span>'
                         for k, e in enumerate(costs)) + '<span class="up">Recovery time</span>'
        return (f'<div class="imp imp-adr" id="imp-adrenaline"><div class="imp-adr-title">{self.icon(gland)}<div>'
                f'{self.a("item-" + str(gland["id"]), gland["name"], "imp-name")}<p class="muted">At skill 50. '
                f'The solid part is the cost or gain with no skill points.</p></div></div>'
                f'<div class="imp-adr-head"><span></span><span>Costs</span><span>Speed</span></div>{"".join(rows)}'
                f'<div class="imp-adr-legend">{legend}</div></div>')

    def drop_chart(self) -> str:
        rows_by_family: dict[str, list[dict]] = {}
        for monster_id, row in (self.drops.get("monsters") or {}).items():
            monster = self.book.monsters.get(monster_id)
            if monster is None or monster_id not in self.book.monster_maps:
                continue  # a caste tier no map places
            family = monster.get("family") or monster["name"]
            rows_by_family.setdefault(family, []).append(
                {"id": monster_id, "name": monster["name"], "level": monster["level"], "chance": row["chance"],
                 "far": all(self.map_regions.get(m) in FAR_REGIONS for m in self.book.monster_maps[monster_id])})
        rows, used = [], set()
        for label, families in DROP_ROWS + [(f, [f]) for f in sorted(rows_by_family)]:
            members = [m for f in families if f not in used for m in rows_by_family.get(f, [])]
            used.update(families)
            if members:
                rows.append((label, sorted(members, key=lambda m: m["level"])))
        everyone = [m for _, members in rows for m in members]
        if not everyone:
            return ""
        low = min(m["level"] for m in everyone)
        high = max(m["level"] for m in everyone)
        span = max(high - low, 1)
        x = (lambda level: (level - low) / span * 100)  # the axis runs from the lowest caste to the highest
        chance = (lambda m: m["chance"] * 100)
        ticks = "".join(f'<span style="left:{x(level):.1f}%">{level}</span>' for level in range(low, high + 1, 10))
        by_level = {m["level"]: chance(m) for m in everyone}
        slope = (by_level[high] - by_level[low]) / span
        pct_ticks = "".join(f'<span style="left:{x(level):.1f}%">{num(by_level[low] + slope * (level - low))} %</span>'
                            for level in range(low, high + 1, 20))
        body = []
        for label, members in rows:
            thumb = self.caste_thumb(members[0]["id"])
            img = f'<img src="{thumb}" alt="" loading="lazy">' if thumb else ""
            dots = "".join(
                f'<span class="imp-dot-m{" far" if m["far"] else ""}{" up" if k % 2 else ""}" '
                f'style="left:{x(m["level"]):.1f}%" title="{esc(m["name"])}: level {m["level"]}, '
                f'{num(chance(m))} % a kill">{self.a("monster-" + str(m["id"]), m["name"])}</span>'
                for k, m in enumerate(members))
            body.append(f'<div class="imp-drop-row"><div class="imp-drop-label">{img}<span>{esc(label)}</span></div>'
                        f'<div class="imp-drop-track">{dots}</div></div>')
        cap, after = self.drops.get("cap", 0), self.drops.get("after_cap", 1)
        quarter = {0.25: "a quarter", 0.5: "half"}.get(after, f"{num(after * 100)} %")
        tiles = [(f"{num(by_level[low])} %", f"a kill at level {low}"),
                 (f"+{num(slope)} %", "a kill for each level above"),
                 (f"{num(by_level[high])} %", f"at level {high}, the highest caste"),
                 (f"× {num(after)}", f"after {cap} random implants: {quarter} of these")]
        tiles_html = "".join(f'<div class="imp-tile"><b>{v}</b><span>{esc(t)}</span></div>' for v, t in tiles)
        legend = ('<div class="imp-drop-legend"><span class="near">Kreegfall and its dungeons</span>'
                  '<span class="far">Vharakesh and its dungeons</span></div>')
        return (f'<div class="imp imp-drops"><div class="imp-tiles">{tiles_html}</div>{legend}'
                f'<div class="imp-drop-wrap">'
                f'<div class="imp-drop-chart"><div class="imp-drop-axis top"><span class="imp-axis-name">Chance a kill'
                f'</span>{pct_ticks}</div>{"".join(body)}<div class="imp-drop-axis"><span class="imp-axis-name">'
                f'Monster level</span>{ticks}</div></div></div></div>')

    # Checks -----------------------------------------------------------------------------------------------------

    def check(self, visuals: dict[str, str]) -> list[str]:
        faults = []
        for name, text in visuals.items():
            plain = re.sub(r"<[^>]+>", " ", text)
            hit = self.dev_re.search(html.unescape(plain))
            if hit:
                faults.append(f"page implants visual {name}: {hit.group(0)!r}")
        maps = {m["id"]: {p["id"] for p in m["pois"]} for m in self.book.maps}
        ids = {str(i["id"]) for i in self.implants}
        for route in self.links:
            head, _, rest = route.partition("-")
            ok = {"quest": lambda r: r in self.book.quests,
                  "item": lambda r: r in ids,
                  "monster": lambda r: r.isdigit() and int(r) in self.book.monster_maps,
                  "map": lambda r: any(r == m or (r.startswith(m + "-") and r[len(m) + 1:] in pois)
                                       for m, pois in maps.items())}.get(head, lambda r: False)(rest)
            if not ok:
                faults.append(f"page implants: broken link #{route}")
        return faults


def build(book, implants: list[dict], out: Path, dev_re: re.Pattern) -> dict[str, str]:
    """The pictures by pages.yml `visual` name; stops on wording or links that fail the book's checks."""
    page = Page(book, implants, out, dev_re)
    visuals = {"sockets": page.sockets(), "evolution": page.evolution(), "implants": page.cards(),
               "adrenaline": page.adrenaline(), "drops": page.drop_chart()}
    faults = page.check(visuals)
    if faults:
        raise SystemExit("\n".join(faults))
    return visuals
