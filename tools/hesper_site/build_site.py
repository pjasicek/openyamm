#!/usr/bin/env python3
"""The Hesper guide website ("Hesper Guide"): the Kreegan hive world as OpenYAMM plays it, in the MM9 guide's format.

    python3 tools/hesper_site/build_site.py               # about 1 min the first time: floor plans of the dungeons
    python3 tools/hesper_site/build_site.py --skip-images # reuses plans, map, icon and capture images

Reads the built world in output/hesper_hive/root (worlds/hesper: map_stats, maps and scenes, the map Lua, the world's
common Lua and its HesperData table, data tables, icons) and writes output/hesper_site (data/guide.js as
window.GUIDE, img/, the shared web files of tools/mm9_site/web). See README.md.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
HESPER_ROOT = ROOT / "output/hesper_hive/root"
WORLD = HESPER_ROOT / "worlds/hesper"
ENGINE_ICONS = ROOT / "assets_dev/engine/icons_x2"
OUT = ROOT / "output/hesper_site"
WORK = ROOT / "output/hesper_site_work"
SHOTS = ROOT / "output/hesper_site_shots"
PORTRAITS = ROOT / "output/hesper_site_monsters"
CONFIG = HERE / "site_config.yml"
HAND_POINTS = HERE / "extra_pois.yml"
PAGES = HERE / "pages.yml"
STORY = HERE / "story"
FAQ = HERE / "faq"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The MM6-MM8 books' generator brings the MM9 generator (readers, story and FAQ loaders, items, portraits, shots) and
# the Xeen generator (storey split of indoor plans, point placement, the player-text check); this book reads Hesper.
mm678 = load_module("mm678_site_build", ROOT / "tools/mm678_site/build_site.py")
mm9, xeen = mm678.mm9, mm678.xeen
import dungeon_plans  # noqa: E402  (on the path through the MM6-MM8 generator)
import trainer_places  # noqa: E402
import implants_page  # noqa: E402  (beside this file)

dungeon_plans.WORLDS = HESPER_ROOT / "worlds"
dungeon_plans.WORLD_IDS = ("hesper",)
trainer_places.WORLDS = HESPER_ROOT / "worlds"
trainer_places.WORLD_IDS = ("hesper",)

to_int, read_rows = mm9.to_int, mm678.read_rows
DEV_WORDING_RE = mm678.DEV_WORDING_RE
# A v2 (160-cell) outdoor map's journal image covers +/-40,960 units, north up (lanes/K1.md, tools/minimap.py).
OUTDOOR_HALF = 40960
STATS = ["Might", "Intellect", "Personality", "Endurance", "Accuracy", "Speed", "Luck"]
LIMITS = {"party_daily": "once a day for the party", "member_daily": "once a day per character",
          "member_once": "once per character"}


# ---------------------------------------------------------------------------------------------------------------------
# Readers


def unescape(text: str) -> str:
    return text.replace('\\"', '"').replace("\\n", " ").replace("\\\\", "\\").strip()


def parse_lua_table(text: str):
    """A Lua table literal as build_world.py writes HesperData: strings, numbers, booleans, nested tables, `key =`
    and `[number] =` keys. A table with no keys is a list."""
    tokens = re.findall(r'"(?:[^"\\]|\\.)*"|\[|\]|\{|\}|=|,|-?\d+(?:\.\d+)?(?:e-?\d+)?|[A-Za-z_]\w*', text)
    pos = 0

    def value():
        nonlocal pos
        token = tokens[pos]
        pos += 1
        if token == "{":
            items, keyed = [], {}
            while tokens[pos] != "}":
                if tokens[pos] == "[":
                    key = json.loads(tokens[pos + 1]) if tokens[pos + 1].startswith('"') else int(tokens[pos + 1])
                    pos += 4  # [ key ] =
                    keyed[key] = value()
                elif re.fullmatch(r"[A-Za-z_]\w*", tokens[pos]) and tokens[pos + 1] == "=":
                    key = tokens[pos]
                    pos += 2
                    keyed[key] = value()
                else:
                    items.append(value())
                if tokens[pos] == ",":
                    pos += 1
            pos += 1
            return keyed if keyed else items
        if token.startswith('"'):
            return unescape(token[1:-1])
        if token in ("true", "false"):
            return token == "true"
        if token == "nil":
            return None
        return float(token) if re.search(r"[.e]", token) else int(token)

    return value()


def paid_items(entry: dict) -> list[int]:
    """A Directive's or kill entry's items: what it pays (`items`) and what its boss carries in the map scene
    (`carried`, looted from the corpse; DECISIONS H-106)."""
    return (entry.get("items") or []) + (entry.get("carried") or [])


def load_hesper_data() -> dict:
    text = (WORLD / "events/common/hesper_data.lua").read_text(encoding="utf-8")
    start = text.index("HesperData = {") + len("HesperData = ")
    return parse_lua_table(text[start:])


def load_quest_lines() -> dict[int, str]:
    lines = {}
    for row in read_rows(WORLD / "data_tables/english/quests.txt"):
        if row and row[0].strip().isdigit():
            lines[int(row[0])] = mm678.clean_sentence(row[1])
    return lines


def load_map_stats() -> list[dict]:
    """The world's map rows: id, name, file, refill days, the three encounter slots (family picture, tier odds)."""
    rows = []
    for row in read_rows(WORLD / "data_tables/map_stats.txt"):
        if not row or not row[0].strip().isdigit():
            continue
        row = [c.strip() for c in row] + [""] * 40
        rows.append({"num": int(row[0]), "name": row[1], "file": row[2].lower(), "refill": to_int(row[6]),
                     "slots": [row[16], row[20], row[24]], "counts": [row[19], row[23], row[27]]})
    return rows


def load_scene(stem: str) -> dict:
    return yaml.load((WORLD / "maps" / f"{stem}.scene.yml").read_text(), Loader=yaml.CSafeLoader)


def load_studio(stem: str) -> dict:
    path = WORLD / "maps" / f"{stem}.studio.yml"
    return yaml.safe_load(path.read_text()) if path.exists() else {}


TAG_RE = re.compile(r"^-- evt:(\S+)\s*$")
REG_RE = re.compile(r'^RegisterEvent\((\d+),\s*(?:"((?:[^"\\]|\\.)*)"|nil),\s*(function\(\)|nil)')
MOVE_RE = re.compile(r'evt\.MoveToMap\(([^"]*?)"([^"]+\.(?:blv|odm))"\)', re.I)
TEXT_RE = re.compile(r'(?:evt\.StatusText|evt\.SimpleMessage|Hesper\.say)\((?:tr\()?"((?:[^"\\]|\\.)*)"')
QCHECK_RE = re.compile(r"IsQBitSet\(QBit\((\d+)\)\)")
SUMMON_RE = re.compile(r"evt\.SummonMonsters\((\d+),\s*(\d+),\s*(\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)")
SUMMON_ID_RE = re.compile(r"evt\.SummonMonstersById\((\d+),\s*(\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)")
CASK_RE = re.compile(r"Hesper\.drinkCask\([\"'](\w+)[\"']")
FONT_CALL_RE = re.compile(r"Hesper\.(?:drinkFont\([\"'](\w+)[\"']|(blackIchorPool)\()")


def parse_events(stem: str) -> dict[int, dict]:
    """A map's Lua events: id -> {title, tag (the Studio wiring's `-- evt:` name), body, hint (a name with no click)}."""
    events: dict[int, dict] = {}
    tag, current = "", None
    for line in (WORLD / "events/maps" / f"{stem}.lua").read_text(encoding="utf-8").splitlines():
        match = TAG_RE.match(line)
        if match:
            tag, current = match.group(1), None
            continue
        match = REG_RE.match(line)
        if match:
            current = {"id": int(match.group(1)), "title": unescape(match.group(2) or ""), "tag": tag,
                       "body": "", "hint": match.group(3) == "nil"}
            events[current["id"]] = current
            tag = ""
            continue
        if current is not None:
            current["body"] += line + "\n"
    return events


def font_lines() -> dict[str, dict]:
    """Each Hesper font's limit and the line it says when drunk (hesper_common.lua and hesper_crown.lua)."""
    fonts: dict[str, dict] = {}
    for name in ("hesper_common.lua", "hesper_crown.lua"):
        source = (WORLD / "events/common" / name).read_text(encoding="utf-8")
        for match in re.finditer(r"^\s*(?:Hesper\.FONTS\.)?(\w+) = \{(?:known = \"[^\"]*\", )?limit = \"(\w+)\"(.*?)"
                                 r"(?=^\s*(?:Hesper\.FONTS\.)?\w+ = \{|^\}|^-- |\Z)", source, re.M | re.S):
            key, limit, body = match.groups()
            line = re.search(r'return tr\("((?:[^"\\]|\\.)*)"', body)
            same = re.search(r"drink = Hesper\.FONTS\.(\w+)\.drink", body)
            fonts[key] = {"limit": limit, "line": unescape(line.group(1)) if line else "",
                          "same": same.group(1) if same else "", "gate": ""}
            gate = re.search(r'available = function\(\).*?return tr\("((?:[^"\\]|\\.)*)"', body, re.S)
            if gate:
                fonts[key]["gate"] = unescape(gate.group(1))
    for font in fonts.values():
        if font["same"] and not font["line"]:
            font["line"] = fonts[font["same"]]["line"]
    return fonts


def item_names() -> dict[int, str]:
    """Item names: the engine's catalogue (the Ancients' blasters a Directive pays) and Hesper's own table."""
    names = {}
    for item_id, item in mm678.item_table().items():
        name = item["name"].strip()
        if name and name != "0" and not name.startswith("_"):
            names[item_id] = name
    for row in mm9.read_tsv(WORLD / "data_tables/items.txt"):
        names[to_int(row["Item #"])] = row["Name"]
    return names


# ---------------------------------------------------------------------------------------------------------------------
# Map images


def load_presentation(record: dict, skip_images: bool) -> dict | None:
    """Outdoor maps: the journal map (icons_x2/<stem>.png, +/-40,960, north up). Dungeons: floor plans drawn from the
    BLV, one per storey where storeys lie over one another (the MM6-MM8 books' plan_storeys)."""
    stem = record["id"]
    folder = OUT / "img/maps"
    folder.mkdir(parents=True, exist_ok=True)
    if record["kind"] == "outdoor":
        floors = [(WORLD / "icons_x2" / f"{stem}.png", [-OUTDOOR_HALF, OUTDOOR_HALF, -OUTDOOR_HALF, OUTDOOR_HALF],
                   None)]
    else:
        work = WORK / "plans"
        work.mkdir(parents=True, exist_ok=True)
        floors = mm678.plan_storeys(record["file"], stem, work, skip_images)
    if not floors:
        return None
    presentation = {"bounds": [min(f[1][0] for f in floors), max(f[1][1] for f in floors),
                               min(f[1][2] for f in floors), max(f[1][3] for f in floors)],
                    "flipU": False, "flipV": True, "floors": []}
    biggest = None
    for index, (source, bounds, band) in enumerate(floors):
        name = f"{stem}.webp" if len(floors) == 1 else f"{stem}_{index}.webp"
        target = folder / name
        if skip_images and target.exists():
            with Image.open(target) as image:
                size = image.size
        else:
            with Image.open(source) as image:
                image = image.convert("RGB")
                image.thumbnail((1400, 1400))
                image.save(target, "WEBP", quality=84, method=5)
                size = image.size
        floor = {"w": size[0], "h": size[1], "img": f"img/maps/{name}", "bounds": bounds}
        if band is not None:
            floor["minZ"], floor["maxZ"] = band[0], band[1]
        presentation["floors"].append(floor)
        if biggest is None or size[0] * size[1] > biggest[1]:
            biggest = (source, size[0] * size[1])
    thumb = folder / f"{stem}_thumb.webp"
    if not (skip_images and thumb.exists()):
        with Image.open(biggest[0]) as image:
            image = image.convert("RGB")
            image.thumbnail((320, 320))
            image.save(thumb, "WEBP", quality=80)
    presentation["thumb"] = f"img/maps/{stem}_thumb.webp"
    return presentation


def storey_names(presentation: dict, arrival_z: float | None) -> list[str]:
    """Storeys named from the arrival's: Entry, then Up 1, Down 1 (the MM6-MM8 books' naming)."""
    floors = presentation["floors"]
    if len(floors) == 1:
        return ["Map"]
    entry = xeen.place_point(presentation, 0, 0, arrival_z)[2] if arrival_z is not None else 0
    return ["Entry" if i == entry else (f"Up {i - entry}" if i > entry else f"Down {entry - i}")
            for i in range(len(floors))]


def region_thumb(stem: str, box: list[float], name: str, skip_images: bool) -> str:
    """A region's tile on the travel schematic: its part of the outdoor journal map."""
    target = OUT / "img/maps" / f"region_{name}.webp"
    if not (skip_images and target.exists()):
        with Image.open(WORLD / "icons_x2" / f"{stem}.png") as image:
            w, h = image.size
            x1, y1, x2, y2 = box
            crop = (int((x1 + OUTDOOR_HALF) / (2 * OUTDOOR_HALF) * w), int((OUTDOOR_HALF - y2) / (2 * OUTDOOR_HALF) * h),
                    int((x2 + OUTDOOR_HALF) / (2 * OUTDOOR_HALF) * w), int((OUTDOOR_HALF - y1) / (2 * OUTDOOR_HALF) * h))
            tile = image.convert("RGB").crop(crop)
            tile.thumbnail((320, 320))
            tile.save(target, "WEBP", quality=80)
    return f"img/maps/region_{name}.webp"


# ---------------------------------------------------------------------------------------------------------------------
# Points of interest


def dedupe(pois: list[dict]) -> list[dict]:
    """One point for a door, landmark or exit that several events or faces carry at the same place."""
    kept: list[dict] = []
    for poi in pois:
        if poi["t"] in ("exit", "landmark", "sign", "lever", "door", "secret") and any(
                k["t"] == poi["t"] and k["n"] == poi["n"] and k["f"] == poi["f"] and k.get("map") == poi.get("map")
                and abs(k["_xy"][0] - poi["_xy"][0]) < 1024 and abs(k["_xy"][1] - poi["_xy"][1]) < 1024 for k in kept):
            continue
        kept.append(poi)
    for index, poi in enumerate(kept):
        poi["id"] = f"p{index}"
    return kept


class MapBuilder:
    """One map's points: each placed on its floor image, numbered ids, names unique by reading order."""

    def __init__(self, record: dict, presentation: dict):
        self.record = record
        self.presentation = presentation
        self.pois: list[dict] = []
        self.outdoor = record["kind"] == "outdoor"

    def add(self, kind: str, name: str, x: float, y: float, z: float | None = None, detail: str = "",
            poi_id: str | None = None, **extra) -> dict:
        if self.outdoor:
            u, v = mm9.to_uv(self.presentation, x, y)
            floor = 0
        else:
            u, v, floor = xeen.place_point(self.presentation, x, y, z)
        poi = {"id": poi_id or f"p{len(self.pois)}", "t": kind, "u": u, "v": v, "f": floor, "n": name}
        if detail:
            poi["d"] = detail
        poi.update({k: v for k, v in extra.items() if v not in (None, "", [], {})})
        poi["_xy"] = (x, y)
        self.pois.append(poi)
        return poi


def event_points(record: dict) -> dict[int, list[tuple]]:
    if record["kind"] == "outdoor":
        return {k: [(x, y, None) for x, y in v] for k, v in trainer_places.outdoor_event_points(record["file"]).items()}
    return dungeon_plans.indoor_event_points(record["file"])


def mean_point(hits: list[tuple]) -> tuple:
    group = mm678.cluster_hits(hits)[0]
    zs = [h[2] for h in group if len(h) > 2 and h[2] is not None]
    return (sum(h[0] for h in group) / len(group), sum(h[1] for h in group) / len(group),
            sum(zs) / len(zs) if zs else None)


def texts_of(body: str) -> list[str]:
    return [mm678.clean_sentence(unescape(t)) for t in dict.fromkeys(TEXT_RE.findall(body))]


def say_text(text: str) -> str:
    """A Lua line for the reader: placeholders in words."""
    return re.sub(r"\{stat\}", "a random stat", re.sub(r"\{(\w+)\}", "…", text)).strip()


class Book:
    def __init__(self, config: dict, hand: dict, skip_images: bool):
        self.config = config
        self.hand = hand
        self.skip_images = skip_images
        self.data = load_hesper_data()
        self.lines = load_quest_lines()
        self.names = item_names()
        self.fonts = font_lines()
        self.monsters = mm9.load_monsters(WORLD, "HH")
        self.modifiers = (yaml.safe_load((WORLD / "modifiers.yml").read_text()) or {}).get("monsters") or {}
        self.maw_balance = yaml.safe_load((HESPER_ROOT / "engine/rulesets/maw/worlds/hesper/balance.yml").read_text())
        self.stats = [r for r in load_map_stats() if r["file"] not in config["skip_maps"]]
        self.by_file = {r["file"]: r for r in self.stats}
        self.pictures = {m_id: row for m_id, row in self._pictures().items()}
        self.directive_by_bit = {d["done"]: d for d in self.data["directives"]}
        self.quest_of_monster: dict[int, set[str]] = defaultdict(set)
        self.monster_maps: dict[int, Counter] = defaultdict(Counter)
        self.maps: list[dict] = []
        self.quests: dict[str, dict] = {}
        self.boss_ids = {v for v in self.data["bosses"].values()}
        self._monster_families()

    # -- monsters ------------------------------------------------------------------------------------------------

    def _pictures(self) -> dict[int, str]:
        return {int(row[0]): row[2].strip() for row in read_rows(WORLD / "data_tables/monster_data.txt")
                if row and row[0].strip().isdigit() and len(row) > 2}

    def _monster_families(self) -> None:
        """Family and tier from the picture ("HH Kreegan II B"): the family is named after its first tier. Pods,
        hearts and other numbered rows share their name as family; bosses stay unique."""
        for monster in self.monsters.values():
            # A family's brood mother is its fourth tier ("HH Brood D"; the MM9 reader knows A-C).
            match = re.match(r"HH (\D.*?) D$", self.pictures.get(monster["id"], ""))
            if match and not monster["family"]:
                monster["family"], monster["tier"] = match.group(1), "D"
        first: dict[str, str] = {}
        for monster in sorted(self.monsters.values(), key=lambda m: (m["tier"] or "Z", m["id"])):
            if monster["family"]:
                first.setdefault(monster["family"], monster["name"])
        # Map 2's tiers of a map-1 family that kept the first tier's name ("Corrupted Drone"): named for their map.
        named = Counter(first.values())
        for key, name in first.items():
            if named[name] > 1 and key.endswith(" II"):
                first[key] = f"{name} ({self.config['map2_family_suffix']})"
        for monster in self.monsters.values():
            picture = self.pictures.get(monster["id"], "")
            if monster["family"]:
                monster["family_key"] = monster["family"]
                monster["family"] = first[monster["family"]]
            elif re.search(r" \d+$", picture):
                monster["family"] = monster["name"]
            monster["special"] = self.monster_special(monster)

    def monster_special(self, monster: dict) -> str:
        notes = []
        mods = self.modifiers.get(monster["id"]) or []
        words = self.config["modifier_words"]
        for mod in mods:
            key = mod if isinstance(mod, str) else next(iter(mod))
            args = {} if isinstance(mod, str) else (mod[key] or {})
            text = words.get(key)
            if text:
                notes.append(text.format(radius=args.get("radius", ""), multiplier=args.get("melee_multiplier", ""),
                                         cooldown=args.get("cooldown_seconds", "")))
        drop = (self.data.get("implant_drops") or {}).get("monsters", {}).get(monster["id"])
        if drop:
            notes.append(f"Implant drop: {drop['chance'] * 100:.2f} % per kill".replace(".00 %", " %"))
        hp_x = self.maw_balance.get("bosses", {}).get(monster["id"])
        if hp_x:
            notes.append(f"Under MAW: ×{hp_x} hit points")
        relic = self.boss_relics().get(monster["id"])
        if relic:
            notes.append("Pays " + relic)
        if monster.get("special"):
            notes.append(monster["special"])
        return ". ".join(notes)

    def boss_relics(self) -> dict[int, str]:
        if hasattr(self, "_relics"):
            return self._relics
        relics: dict[int, list[int]] = defaultdict(list)
        for directive in self.data["directives"]:
            for monster in (directive.get("when") or {}).get("killed") or []:
                relics[monster] += paid_items(directive)
        for kill in self.data["kills"]:
            relics[kill["monster"]] += paid_items(kill)
        # Directives a map event completes at a boss's death (End the Brood after the Queen's last scene).
        for key, monster in (self.config.get("directive_bosses") or {}).items():
            directive = next(d for d in self.data["directives"] if d["key"] == key)
            relics[monster] += paid_items(directive)
        self._relics = {m: self.item_list(ids) for m, ids in relics.items() if ids}
        return self._relics

    def item_list(self, ids) -> str:
        counted = Counter(ids)
        implants = self.data.get("implants") or {}
        parts = []
        for item_id, count in counted.items():
            name = self.names.get(item_id, f"item {item_id}")
            label = f"{name} (implant)" if item_id in implants else name
            parts.append(f"{count} × {label}" if count > 1 else label)
        return ", ".join(parts)

    def tier_id(self, family_picture: str, tier: int) -> int | None:
        picture = f"{family_picture} {'ABCD'[tier - 1]}"
        return next((i for i, p in self.pictures.items() if p == picture), None)

    # -- maps ----------------------------------------------------------------------------------------------------

    def build_maps(self) -> None:
        for record in self.stats:
            stem = record["file"].rsplit(".", 1)[0]
            record.update({"id": stem, "kind": "outdoor" if record["file"].endswith(".odm") else "dungeon"})
            presentation = load_presentation(record, self.skip_images)
            if presentation is None:
                print(f"warning: no image for {stem}", file=sys.stderr)
                continue
            studio = load_studio(stem)
            arrival = (studio.get("arrivals") or [{}])[0].get("at")
            presentation["floorNames"] = storey_names(presentation, arrival[2] if arrival else None)
            builder = MapBuilder(record, presentation)
            scene = load_scene(stem)
            self.map_points(builder, scene)
            pois = dedupe(builder.pois)
            self.number_names(pois)
            for poi in pois:
                poi.pop("_xy", None)
            entry = {"id": stem, "name": record["name"], "kind": record["kind"], "region": "",
                     **presentation, "pois": pois}
            if record["kind"] != "outdoor":
                entry["defaultFloor"] = presentation["floorNames"].index("Entry") \
                    if "Entry" in presentation["floorNames"] else 0
            self.maps.append(entry)
            print(f"map {stem}: {len(pois)} points, {len(presentation['floors'])} floor(s)", file=sys.stderr)

    def number_names(self, pois: list[dict]) -> None:
        """Doors, levers and caches sharing a name on a map are numbered in reading order (floor, north to south,
        west to east)."""
        groups: dict[tuple, list[dict]] = defaultdict(list)
        for poi in pois:
            if poi["t"] in self.config["numbered_types"]:
                groups[(poi["t"], poi["n"])].append(poi)
        for (_, name), same in groups.items():
            if len(same) < 2:
                continue
            for index, poi in enumerate(sorted(same, key=lambda p: (p["f"], round(p["v"], 2), p["u"])), 1):
                poi["n"] = f"{name} {index}"

    def quest_of_bit(self, bit: int) -> str | None:
        directive = self.directive_by_bit.get(bit)
        if directive:
            return f"q{directive['done']}"
        for directive in self.data["directives"]:
            if bit in (directive.get("sets") or []):
                return f"q{directive['done']}"
        return None

    def gate_words(self, body: str) -> str:
        """What a click waits for, from the quest bits it checks: "after Raze Ashgate"."""
        words = []
        for bit in dict.fromkeys(int(b) for b in QCHECK_RE.findall(body)):
            key = self.quest_of_bit(bit)
            if key and key in self.quest_titles:
                words.append(self.quest_titles[key])
        return ("after " + " and ".join(words)) if words else ""

    def map_points(self, builder: MapBuilder, scene: dict) -> None:
        record = builder.record
        stem = record["id"]
        events = parse_events(stem)
        points = event_points(record)
        hand = self.hand.get(stem) or {}
        renames = {str(r["event"]): r for r in hand.get("rename") or []}
        config = self.config
        loot = {c["container_id"]: c for c in scene.get("loot_containers") or []}
        outdoor_chests = mm678.chest_contents(scene) if builder.outdoor else {}
        destructibles = {d.get("destroyed_event"): d for d in scene.get("destructibles") or []}
        # Names shown on hover only, gathered by name over all their events (one landmark, or one hazard per cluster).
        hint_hits: dict[str, list[tuple]] = defaultdict(list)
        for event_id, event in events.items():
            if event["hint"] and event["title"] and not str(event_id) in renames:
                hint_hits[event["title"]] += points.get(event_id) or []
        for title, hits in sorted(hint_hits.items()):
            kind = self.hint_kind(title, len(hits), "")
            if kind is None or not hits:
                continue
            reach = {"hazard": 1500}.get(kind)
            for group in (mm678.cluster_hits(hits, reach) if reach else [hits]):
                x, y, z = mean_point(group)
                builder.add(kind, title, x, y, z, config["hazard_names"].get(title, "") if kind == "hazard" else "")
        tag_kinds = [(re.compile(pattern), entry) for pattern, entry in config["tag_kinds"].items()]
        for event_id, event in sorted(events.items()):
            hits = points.get(event_id) or []
            body, title, tag = event["body"], event["title"], event["tag"]
            rename = renames.get(str(event_id)) or {}
            if rename.get("skip") or title.startswith("hook:"):
                continue
            kind, name, detail, extra = None, title, "", {}
            move = MOVE_RE.search(body)
            cask = CASK_RE.search(body)
            font = FONT_CALL_RE.search(body)
            chest = re.search(r"evt\.OpenChest\((\d+)\)", body)
            texts = texts_of(body)
            if "Hesper.archiveVault" in body:
                kind, name, detail = "lectern", title, config["vault_text"]
                extra["quests"] = ["qvault"]
            elif chest:
                index = int(chest.group(1))
                kind = "chest"
                if builder.outdoor:
                    contents = outdoor_chests.get(index, {"fixed": [], "levels": []})
                    levels, fixed, gold = contents["levels"], contents["fixed"], 0
                else:
                    container = loot.get(index) or {}
                    # A chest of fixed items alone (D03's Blaster Shotgun cabinet) is written with level 0: no rolls.
                    levels = [container.get("random_treasure_level", 0)] * (container.get("random_records") or 0) \
                        if container.get("random") and container.get("random_treasure_level") else []
                    fixed = [i.get("item_id", i) if isinstance(i, dict) else i for i in container.get("fixed_items") or []]
                    gold = container.get("gold", 0) or 0
                    if container.get("position"):
                        p = container["position"]
                        hits = [(p["x"], p["y"], p["z"])]
                level = max(levels) if levels else 0
                name = f"{title or 'Chest'}" + (f" L{level}" if level else "")
                parts = []
                if levels:
                    parts.append(f"{len(levels)} random item{'s' if len(levels) > 1 else ''} up to treasure level "
                                 f"{level}")
                if fixed:
                    parts.append(self.item_list(fixed))
                if gold:
                    parts.append(f"{gold:,} gold")
                detail = "; ".join(parts)
                extra["lvl"] = level or None
                if fixed:
                    quests = sorted({q for i in fixed for q in self.quest_of_item.get(i, ())})
                    extra["quests"] = quests
            elif cask:
                kind, name = "cask", f"Ichor cask ({cask.group(1).capitalize()})"
                detail = (f"+4 {cask.group(1).capitalize()} (permanent) for the character who drinks. "
                          + config["cask_note"])
                gate = self.gate_words(body)
                if gate:
                    detail += f" Opens {gate}."
            elif font:
                key = font.group(1) or "black_pool"
                info = self.fonts.get(key, {})
                kind = "bonus"
                name = config["font_names"].get(key) or title or key
                detail = say_text(info.get("line", ""))
                if info.get("limit"):
                    detail += f" ({LIMITS[info['limit']]})."
                gate = self.gate_words(body)
                if gate:
                    detail += f" Opens {gate}."
                if info.get("gate"):
                    detail += " " + info["gate"]
            elif "Hesper.archiveTerminal" in body:
                kind, name, detail = "lectern", title or "Implant Lectern", config["lectern_text"]
                extra["quests"] = ["qarchive"]
            elif "Hesper.armouryReached" in body:
                kind, name = "objective", config["armoury_name"]
                detail = "; ".join(say_text(t) for t in texts[:1])
                extra["quests"] = ["q120004"]
            elif "Hesper.gapGate" in body:
                kind, name = "exit", title or "The jaw gate"
                detail = config["gap_gate_text"]
                extra["map"] = "hh_vharakesh"
            elif "Hesper.toKreegfall" in body:
                kind, name, detail = "exit", title, "Back through the Brimstone Gap to Kreegfall"
                extra["map"] = "hh_kreegfall"
            elif move:
                target = move.group(2).lower().rsplit(".", 1)[0]
                if target == stem:
                    kind = "teleporter"
                    name = title or "Teleporter"
                elif target in {r["file"].rsplit(".", 1)[0] for r in self.stats}:
                    kind = "exit"
                    target_name = self.by_file[move.group(2).lower()]["name"]
                    name = title if re.match(r"(Enter|Descend|The )", title or "") and title != "The crater" \
                        else f"Exit to {target_name}"
                    if title == "The crater":
                        name = f"The crater: up to {target_name}"
                    extra["map"] = target
                    detail = "; ".join(t for t in texts if t)
                else:
                    continue
            elif event_id in destructibles:
                continue  # the destructible's own point (below) carries it
            elif event["hint"]:
                continue  # gathered by name above
            elif any(p.fullmatch(tag) for p, _ in tag_kinds):
                entry = next(e for p, e in tag_kinds if p.fullmatch(tag))
                kind, name, detail = entry["type"], entry.get("name", title), entry.get("detail", "")
                extra["quests"] = entry.get("quests")
            elif title:
                gate = self.gate_words(body)
                if re.search(r"SetDoorState", body):
                    kind = "secret" if title in config["secret_titles"] else \
                        ("lever" if re.search(config["lever_words"], title, re.I) else "door")
                else:
                    kind = "lever" if re.search(config["lever_words"], title, re.I) else "sign"
                detail = "; ".join(say_text(t) for t in texts[:3])
                if gate and kind != "sign":
                    detail = (detail + ". " if detail else "") + f"Opens {gate}."
            if kind is None:
                continue
            if rename:
                kind = rename.get("type", kind)
                name = rename.get("name", name)
                detail = rename.get("detail", detail)
                if rename.get("quests"):
                    extra["quests"] = rename["quests"]
            if not hits:
                continue
            groups = mm678.cluster_hits(hits) if kind in ("door", "lever", "secret") else [hits]
            for group in groups:
                x, y, z = mean_point(group)
                builder.add(kind, name, x, y, z, detail, **extra)
        self.scene_points(builder, scene, destructibles)
        self.hand_points(builder, hand)

    def hint_kind(self, title: str, count: int, tag: str) -> str | None:
        """A name the map shows on hover only: a hazard, a landmark, a lesser sign, or dressing (left out)."""
        config = self.config
        if title in config["hazard_names"]:
            return "hazard"
        if title in config["dressing"]:
            return None
        if title in config["landmarks"] or "lm_" in tag:
            return "landmark"
        if count <= 3:
            return "sign"
        return None

    def scene_points(self, builder: MapBuilder, scene: dict, destructibles: dict) -> None:
        record, config = builder.record, self.config
        stem = record["id"]
        pods = set(self.data["pods"]["monsters"]) | set(self.data["shelf_pods"]["monsters"])
        hearts = set(self.data["hearts"]["monsters"])
        objective_rows = {int(k): v for k, v in config["objective_monsters"].items()}
        hazard_rows = {int(k): v for k, v in config["hazard_monsters"].items()}
        group_quests = {(d["when"]["group_killed"]): f"q{d['done']}" for d in self.data["directives"]
                        if (d.get("when") or {}).get("group_killed") and
                        (d["when"].get("map") or "").lower() == record["file"]}
        for actor in (scene.get("initial_state") or {}).get("actors") or []:
            monster_id = actor["monster_info_id"]
            monster = self.monsters.get(monster_id)
            if monster is None:
                continue
            p = actor["position"]
            self.monster_maps[monster_id][stem] += 1
            quests = sorted(self.quest_of_monster.get(monster_id, set()) | (
                {group_quests[actor.get("group")]} if actor.get("group") in group_quests else set()))
            if monster_id in self.boss_ids:
                builder.add("boss", actor.get("name") or monster["name"], p["x"], p["y"], p["z"],
                            f"Level {monster['level']}, {monster['hp']:,} hit points" +
                            (f". Pays {self.boss_relics()[monster_id]}" if monster_id in self.boss_relics() else ""),
                            mon=monster_id, quests=quests)
            elif monster_id in pods or monster_id in hearts:
                builder.add("objective", monster["name"], p["x"], p["y"], p["z"],
                            config["pod_text"] if monster_id in pods else config["heart_text"],
                            mon=monster_id, quests=quests)
            elif monster_id in objective_rows:
                builder.add("objective", monster["name"], p["x"], p["y"], p["z"], objective_rows[monster_id],
                            mon=monster_id, quests=quests)
            elif monster_id in hazard_rows:
                detail = hazard_rows[monster_id]
                if quests:
                    detail += " " + config["guns_note"]
                builder.add("hazard", monster["name"], p["x"], p["y"], p["z"], detail, mon=monster_id, quests=quests)
            else:
                builder.add("monster", monster["name"], p["x"], p["y"], p["z"], f"Level {monster['level']}",
                            mon=monster_id, quests=quests)
        # Outdoor spawn points: a group of the map's encounter slot (each tier counts in the bestiary).
        for spawn in scene.get("spawns") or []:
            p = spawn["position"]
            if spawn["type_id"] == 3 and 1 <= spawn["index"] <= 3:
                picture = record["slots"][spawn["index"] - 1]
                ids = [i for i in (self.tier_id(picture, t) for t in (1, 2, 3)) if i]
                if not ids:
                    continue
                for monster_id in ids:
                    self.monster_maps[monster_id][stem] += 1
                family = self.monsters[ids[0]]["family"]
                builder.add("monster", f"{family} group", p["x"], p["y"], p["z"],
                            f"{record['counts'][spawn['index'] - 1].strip()} of the {family} family", mon=ids[0])
            elif spawn["type_id"] == 2:
                builder.add("pickup", f"Random item L{spawn['index']}", p["x"], p["y"], p["z"],
                            f"An item of treasure level {spawn['index']} lies here", lvl=spawn["index"])
        # Monsters the map's scripts summon at fixed places (dungeon rooms, waves).
        source = (WORLD / "events/maps" / f"{stem}.lua").read_text(encoding="utf-8")
        for slot, tier, count, x, y, z in SUMMON_RE.findall(source):
            if not 1 <= int(slot) <= 3 or not 1 <= int(tier) <= 3:
                continue
            monster_id = self.tier_id(record["slots"][int(slot) - 1], int(tier))
            if monster_id is None:
                continue
            self.monster_maps[monster_id][stem] += int(count)
            builder.add("monster", self.monsters[monster_id]["name"], int(x), int(y), int(z),
                        f"Level {self.monsters[monster_id]['level']}" + (f", {count}" if int(count) > 1 else ""),
                        mon=monster_id)
        for monster_id, count, x, y, z in SUMMON_ID_RE.findall(source):
            monster_id = int(monster_id)
            if monster_id not in self.monsters:
                continue
            self.monster_maps[monster_id][stem] += int(count)
            kind = "boss" if monster_id in self.boss_ids else "monster"
            builder.add(kind, self.monsters[monster_id]["name"], int(x), int(y), int(z),
                        f"Level {self.monsters[monster_id]['level']}", mon=monster_id,
                        quests=sorted(self.quest_of_monster.get(monster_id, ())) if kind == "boss" else None)
        # Destructibles: Ward Hearts, cradles, vents, anchors, the reactor.
        names = config["destructibles"]
        for destructible in destructibles.values():
            key = re.sub(r"_?\d+$|_(n|s|se|sw|ne|nw|e|w)$", "", destructible["name"])
            entry = names.get(f"{stem}:{key}") or names.get(key)
            if entry is None:
                continue
            x, y, z = destructible["center"]
            builder.add(entry.get("type", "objective"), entry["name"], x, y, z, entry.get("detail", ""),
                        quests=entry.get("quests"))
        # Web beacons on this map (the Web of Worlds table).
        for beacon in self.beacons():
            if beacon["map"] != record["file"]:
                continue
            x, y = beacon["at"]
            builder.add("beacon", beacon["name"], x, y, None, beacon["detail"])

    def beacons(self) -> list[dict]:
        if hasattr(self, "_beacons"):
            return self._beacons
        table = yaml.safe_load((WORLD / "data_tables/web_of_worlds.yml").read_text())
        planet = next(p for p in table["planets"] if p.get("world") == "hesper")
        result = []
        for index, beacon in enumerate(planet["beacons"]):
            map_file = beacon["map"].lower()
            position = beacon.get("position")
            if position is None:
                scene = load_scene(map_file.rsplit(".", 1)[0])
                start = next((e for e in scene.get("entities") or [] if e.get("name") == "party start"), None)
                position = [start["position"]["x"], start["position"]["y"]] if start else [0, 0]
            lit = beacon.get("lit_qbit") or 0
            words = self.config["beacon_lit"].get(lit, "lit from the first landing")
            result.append({"name": beacon["name"].split(" · ")[0], "map": map_file, "at": position[:2],
                           "travel": beacon.get("travel", ""), "lit": words,
                           "detail": f"Web of Worlds gate beacon: Town Portal's Web tab can send the party here once it "
                                     f"is {words}."})
        self._beacons = result
        return result

    def hand_points(self, builder: MapBuilder, hand: dict) -> None:
        for entry in hand.get("add") or []:
            x, y = entry["at"][:2]
            z = entry["at"][2] if len(entry["at"]) > 2 else None
            builder.add(entry["type"], entry["name"], x, y, z, entry.get("detail", ""), quests=entry.get("quests"),
                        map=entry.get("map"))

    # -- quests --------------------------------------------------------------------------------------------------

    def build_quests(self) -> None:
        """One quest per Directive (its journal line), plus the objectives no journal line holds: the bosses whose
        kill pays a graft or marks a dungeon, and the Archive's grafts."""
        config = self.config
        self.quest_titles: dict[str, str] = {}
        self.quest_of_item: dict[int, set[str]] = defaultdict(set)
        for directive in self.data["directives"]:
            key = f"q{directive['done']}"
            self.quest_titles[key] = directive["name"]
            when = directive.get("when") or {}
            for monster in when.get("killed") or []:
                self.quest_of_monster[monster].add(key)
            text = self.lines.get(directive["journal"], "")
            reward = [f"{directive['experience']:,} XP to each member"]
            if paid_items(directive):
                reward.append(self.item_list(paid_items(directive)))
            self.quests[key] = {
                "id": key, "title": directive["name"], "stages": [{"qbit": directive["journal"], "text": text}],
                "givers": [], "handoffs": [], "steps": [],
                "giverText": config["giver_text"], "reward": "; ".join(reward),
                "cat": "side" if directive.get("optional") else "main",
                "group": config["quest_groups"].get(directive["key"], ""),
            }
            chapter = config["chapter_of"].get(directive["key"])
            if not directive.get("optional"):
                if chapter is None:
                    raise SystemExit(f"directive {directive['key']}: no chapter in site_config.yml chapter_of")
                self.quests[key]["chapter"] = chapter
        for monster_id in self.data["pods"]["monsters"]:
            self.quest_of_monster[monster_id].add("q120006")
        for monster_id in self.data["shelf_pods"]["monsters"]:
            self.quest_of_monster[monster_id].add("q120013")
        for monster_id in self.data["hearts"]["monsters"]:
            self.quest_of_monster[monster_id].add("q120026")
        for extra in config["objectives"]:
            key = extra["id"]
            self.quest_titles[key] = extra["title"]
            items = extra.get("items") or []
            if extra.get("monster"):
                kill = next((k for k in self.data["kills"] if k["monster"] == extra["monster"]), None)
                items = items or paid_items(kill or {})
                self.quest_of_monster[extra["monster"]].add(key)
            if extra.get("part_of"):
                self.quest_of_monster[extra["monster"]].add(extra["part_of"])
            self.quests[key] = {
                "id": key, "title": extra["title"], "stages": [], "givers": [], "handoffs": [], "steps": [],
                "giverText": extra.get("giver", config["giver_text"]),
                "reward": "; ".join(x for x in [extra.get("reward", ""), self.item_list(items) if items else ""] if x),
                "cat": "side", "group": extra.get("group", ""),
            }
            for item_id in items:
                self.quest_of_item[item_id].add(key)

    def finish_quests(self) -> None:
        """Steps: the points of each quest on the maps (bosses, pods, hearts, lecterns, chests holding its items)."""
        for map_data in self.maps:
            for poi in map_data["pois"]:
                for key in poi.get("quests", []):
                    if key in self.quests and poi["t"] != "monster":
                        self.quests[key]["steps"].append({"map": map_data["id"], "poi": poi["id"], "name": poi["n"]})
        for quest in self.quests.values():
            quest["steps"] = quest["steps"][:12]


# ---------------------------------------------------------------------------------------------------------------------
# Items, implants, pages


IMPLANT_SOCKETS = ["cranial", "neural", "cardiac", "dermal", "spinal", "optic"]


def build_items(book: Book) -> dict:
    """The world's items (the MM9 generator's reader, Hesper's table and icons), sorted into this book's categories;
    the Kreegan chitin set by its piece counts."""
    data = mm9.build_items(OUT, book.skip_images, world=WORLD, icon_dirs=[WORLD / "icons_x2", ENGINE_ICONS])
    categories = book.config["item_categories"]
    by_equip = book.config["item_equip_category"]
    # DECISIONS H-102: the thirteen boss relics stay in the item table but nothing gives them; the book leaves them out.
    data["items"] = [item for item in data["items"] if item["rarity"] not in ("Artifact", "Relic")]
    for item in data["items"]:
        if item["set"]:
            item["cat"] = "sets"
        elif item["equip"] in by_equip:
            item["cat"] = by_equip[item["equip"]]
        item["set"] = book.config["set_names"].get(item["set"], item["set"])
        item["fx"] = [f for f in item["fx"] if f] + extra_effects(item["id"])
        relic_of = next((book.monsters[m]["name"] for m, text in book.boss_relics().items()
                         if book.names.get(item["id"], "\0") in text), "")
        # A fixed item in a dungeon's chest (D03's Blaster Shotgun, H-105; D08's Blaster Cannon, H-95): the map and the
        # chest it lies in.
        in_chests = [f"{m['name']} ({p['n']})" for m in book.maps for p in m["pois"]
                     if p["t"] == "chest" and item["name"] in re.split(r"; |, ", p.get("d", ""))]
        if relic_of or in_chests:
            item["from"] = ", ".join(([relic_of] if relic_of else []) + in_chests)
    sets = []
    rows = mm9.read_tsv(WORLD / "data_tables/item_sets.txt")
    for row in rows:
        set_id = row["set_id"].split("/")[-1]
        name = book.config["set_names"].get(set_id, set_id)
        sets.append({"id": f"{set_id}_{row['required_piece_count']}", "name": name,
                     "pieces": to_int(row["required_piece_count"]),
                     "fx": [f for f in mm9.effect_lines(row) if f] + extra_effects(None, row),
                     "items": [i["id"] for i in data["items"] if i["set"] == name]})
    data["sets"] = sets
    data["itemCategories"] = [{"id": c, "name": n} for c, n in categories.items()
                              if any(i["cat"] == c for i in data["items"])]
    return data


EXTRA_EFFECTS = {"energy_resistance": "Energy res.", "personal_shield": "Personal shield",
                 "ranged_damage_pct": "Ranged damage %", "melee_damage_pct": "Melee damage %",
                 "spell_damage_pct": "Spell damage %", "energy_damage_taken_pct": "Energy damage taken %"}


def extra_effects(item_id: int | None, row: dict | None = None) -> list[str]:
    """Hesper's item_effects columns the MM9 reader does not know (energy resistance, shields)."""
    if row is None:
        if not hasattr(extra_effects, "rows"):
            extra_effects.rows = {to_int(r["item_id"]): r for r in mm9.read_tsv(WORLD / "data_tables/item_effects.txt")}
        row = extra_effects.rows.get(item_id, {})
    lines = []
    for key, label in EXTRA_EFFECTS.items():
        value = (row.get(key) or "").strip()
        if value and value != "0":
            lines.append(f"{label} {'' if value.startswith('-') else '+'}{value}")
    return lines


def build_implants(book: Book) -> list[dict]:
    """The 13 implants: socket, effect at skill 0 and 50 in both stages (Standard, and MAW where it differs), and
    where each scripted one is found."""
    words = book.config["implant_effects"]
    rows = mm9.read_tsv(WORLD / "data_tables/implants.txt")
    by_item: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        by_item[to_int(row["item_id"])].append(row)
    sources: dict[int, list[str]] = defaultdict(list)
    for key, quest in book.quests.items():
        for item_id in [i for i in (book.config["implant_sources"].get(key) or [])]:
            sources[item_id].append(f"[{quest['title']}](#quest-{key})")
    for directive in book.data["directives"]:
        for item_id in paid_items(directive):
            if item_id in (book.data.get("implants") or {}):
                sources[item_id].append(f"[{directive['name']}](#quest-q{directive['done']})")
    for kill in book.data["kills"]:
        for item_id in paid_items(kill):
            if item_id in (book.data.get("implants") or {}):
                key = next((q["id"] for q in book.config["objectives"] if q.get("monster") == kill["monster"]), None)
                label = book.monsters[kill["monster"]]["name"]
                sources[item_id].append(f"[{label}](#quest-{key})" if key else label)
    implants = []
    for item_id, name in (book.data.get("implants") or {}).items():
        parts = by_item.get(item_id, [])
        if not parts:
            continue
        socket = parts[0]["socket"]
        effects = []
        for row in parts:
            word = words.get(row["effect"], row["effect"])
            if row.get("except"):
                word += f" (except {row['except'].capitalize()})"
            std = [float(row["base_i"]), float(row["per_level_i"]), float(row["base_ii"]), float(row["per_level_ii"])]
            maw = [row.get(k, "") for k in ("maw_base_i", "maw_per_level_i", "maw_base_ii", "maw_per_level_ii")]
            maw = [float(v) for v in maw] if all(v.strip() for v in maw) else None
            effects.append({"what": word, "std": std, "maw": maw if maw and maw != std else None})
        implants.append({"id": item_id, "name": name, "socket": socket.capitalize(), "effects": effects,
                         "evolve": to_int(parts[0].get("evolve_ii") or "250"),
                         "sources": list(dict.fromkeys(sources.get(item_id, [])))})
    implants.sort(key=lambda i: (IMPLANT_SOCKETS.index(i["socket"].lower()), i["name"]))
    return implants


def font_table(book: Book) -> dict:
    rows = []
    for map_data in book.maps:
        for poi in map_data["pois"]:
            if poi["t"] == "bonus":
                rows.append([f"[{poi['n']}](#map-{map_data['id']}-{poi['id']})", map_data["name"], poi.get("d", "")])
    return {"cols": ["Font or well", "Map", "What it does"], "rows": rows}


def cask_table(book: Book) -> dict:
    counts: dict[str, Counter] = defaultdict(Counter)
    for map_data in book.maps:
        for poi in map_data["pois"]:
            if poi["t"] == "cask":
                counts[map_data["id"]][poi["n"].split("(")[1].rstrip(")")] += 1
    rows = []
    for map_data in book.maps:
        if counts[map_data["id"]]:
            c = counts[map_data["id"]]
            rows.append([f"[{map_data['name']}](#map-{map_data['id']})", str(sum(c.values())),
                         ", ".join(f"{n} {s}" for s, n in sorted(c.items()))])
    return {"cols": ["Map", "Casks", "By stat"], "rows": rows}


def boss_table(book: Book) -> dict:
    rows = []
    where = {}
    for map_data in book.maps:
        for poi in map_data["pois"]:
            if poi["t"] == "boss" and poi.get("mon"):
                where.setdefault(poi["mon"], (map_data, poi))
    for monster_id in sorted(where, key=lambda m: book.monsters[m]["level"]):
        monster = book.monsters[monster_id]
        map_data, poi = where[monster_id]
        mods = book.modifiers.get(monster_id) or []
        names = [m if isinstance(m, str) else next(iter(m)) for m in mods]
        traits = ", ".join(book.config["modifier_short"].get(n, "") for n in names if book.config["modifier_short"].get(n))
        rows.append([f"[{monster['name']}](#monster-{monster_id})", str(monster["level"]), f"{monster['hp']:,}",
                     f"[{map_data['name']}](#map-{map_data['id']}-{poi['id']})", traits or "–",
                     book.boss_relics().get(monster_id, "–")])
    return {"cols": ["Boss", "Level", "HP", "Where", "Traits", "Pays"], "rows": rows}


def beacon_table(book: Book) -> dict:
    rows = []
    for beacon in book.beacons():
        stem = beacon["map"].rsplit(".", 1)[0]
        map_data = next((m for m in book.maps if m["id"] == stem), None)
        poi = next((p for p in map_data["pois"] if p["t"] == "beacon" and p["n"] == beacon["name"]), None) \
            if map_data else None
        link = f"[{beacon['name']}](#map-{stem}-{poi['id']})" if poi else beacon["name"]
        rows.append([link, map_data["name"] if map_data else stem, beacon["lit"].capitalize()])
    return {"cols": ["Beacon", "Map", "Lit"], "rows": rows}


def maw_table(book: Book) -> dict:
    balance = yaml.safe_load((HESPER_ROOT / "engine/rulesets/maw/worlds/hesper/balance.yml").read_text())
    rows = []
    for map_file, entry in (balance.get("maps") or {}).items():
        record = book.by_file.get(map_file)
        if record is None:
            continue
        band = entry.get("band") or []
        rows.append([f"[{record['name']}](#map-{record['file'].rsplit('.', 1)[0]})",
                     f"{band[0]}–{band[-1]}" if band else "–", str(entry.get("madness_level", "–"))])
    return {"cols": ["Map", "MAW monster levels", "Beyond Madness level"], "rows": rows}


def build_pages(book: Book, implants: list[dict]) -> list[dict]:
    """The hand-written pages (pages.yml) with their generated tables filled in."""
    tables = {"fonts": font_table(book), "casks": cask_table(book), "bosses": boss_table(book),
              "beacons": beacon_table(book), "maw_bands": maw_table(book)}
    pages = yaml.safe_load(PAGES.read_text())["pages"]
    visuals: dict[str, str] = {}
    for page in pages:
        for section in page["sections"]:
            name = section.get("table")
            if name:
                if name not in tables:
                    raise SystemExit(f"pages.yml {page['id']}: unknown table {name}")
                table = tables[name]
                section["table"] = {"cols": table["cols"], "rows": table["rows"]}
                if table.get("notes"):
                    section["after"] = table["notes"]
            if section.get("visual"):  # the Implants page's pictures (implants_page.py)
                visuals = visuals or implants_page.build(book, implants, OUT, DEV_WORDING_RE)
                section["html"] = visuals[section.pop("visual")]
    return pages


# ---------------------------------------------------------------------------------------------------------------------
# Book assembly


def build_travel(book: Book) -> dict:
    links = []
    for map_data in book.maps:
        for poi in map_data["pois"]:
            if poi["t"] == "exit" and poi.get("map"):
                links.append({"from": map_data["id"], "to": poi["map"], "days": 0})
    unique = {(l["from"], l["to"]): l for l in links}
    extras = [{"title": "Web of Worlds beacons", "intro": book.config["travel_beacons_intro"],
               "rows": [{"label": b["name"], "from": b["map"].rsplit(".", 1)[0], "to": "",
                         "note": b["lit"].capitalize(),
                         "at": [{"map": b["map"].rsplit(".", 1)[0],
                                 "poi": next((p["id"] for m in book.maps if m["id"] == b["map"].rsplit(".", 1)[0]
                                              for p in m["pois"] if p["t"] == "beacon" and p["n"] == b["name"]),
                                             "")}]}
                        for b in book.beacons()]},
              {"title": "Dungeon entrances", "intro": book.config["travel_doors_intro"],
               "rows": [{"label": p["n"], "from": m["id"], "to": p["map"], "note": p.get("d", ""),
                         "at": [{"map": m["id"], "poi": p["id"]}]}
                        for m in book.maps if m["kind"] == "outdoor" for p in m["pois"]
                        if p["t"] == "exit" and p.get("map")]}]
    return {"links": list(unique.values()), "schedules": [], "extras": extras,
            "worldLinks": book.config["world_links"]}


def build_regions(book: Book) -> list[dict]:
    regions = []
    for region in book.config["regions"]:
        entry = {"id": region["id"], "name": region["name"], "hub": region["hub"], "pos": region["pos"],
                 "maps": region["maps"]}
        if region.get("crop"):
            entry["thumb"] = region_thumb(region["hub"], region["crop"], region["id"], book.skip_images)
        regions.append(entry)
    for map_data in book.maps:
        map_data["region"] = next((r["id"] for r in regions if map_data["id"] in r["maps"]), "")
    return regions


def attach_entrance_shots(maps: list[dict]) -> None:
    """capture_shots.py's views of the dungeon doors on the outdoor maps (`<n>-entrance-dNN.png`, made into
    img/shots/<map>-entrance-dNN.webp like the arrivals) on the exit that leads into hh_dNN."""
    for map_data in maps:
        for shot in sorted((OUT / "img/shots").glob(f"{map_data['id']}-entrance-*.webp")):
            target = "hh_" + shot.stem.rsplit("-", 1)[1]
            door = next((p for p in map_data["pois"] if p["t"] == "exit" and p.get("map") == target), None)
            if door is not None:
                door["shot"] = f"img/shots/{shot.name}"


def player_text_faults(data: dict) -> list[str]:
    faults = mm678.developer_wording(data)
    for page in data["pages"]:
        texts = [page["title"], page.get("lead", "")]
        for section in page["sections"]:
            texts += [section.get("h", "")] + section.get("body", []) + section.get("after", [])
            for row in (section.get("table") or {}).get("rows", []):
                texts += row
        for text in texts:
            hit = DEV_WORDING_RE.search(re.sub(r"\]\(#[\w-]+\)", "]", text))
            if hit:
                faults.append(f"page {page['id']}: {hit.group(0)!r}: {text[:120]}")
    for entry in data["faq"]:
        for text in [entry["q"]] + entry["answer"]:
            hit = DEV_WORDING_RE.search(re.sub(r"\]\(#[\w-]+\)", "]", text))
            if hit:
                faults.append(f"faq {entry['id']}: {hit.group(0)!r}: {text[:120]}")
    for key, entry in data["walkthroughs"].items():
        for text in entry.get("steps", []) + entry.get("tips", []) + [entry.get("requires", ""),
                                                                      entry.get("reward", "")]:
            hit = DEV_WORDING_RE.search(text or "")
            if hit:
                faults.append(f"walkthrough {key}: {hit.group(0)!r}: {text[:120]}")
    return faults


LINK_RE = re.compile(r"\]\((#[\w-]+)\)")


def link_faults(data: dict) -> list[str]:
    """Every [text](#route) link in pages and the FAQ opens something that exists."""
    maps = {m["id"]: {p["id"] for p in m["pois"]} for m in data["maps"]}
    quests = {q["id"] for q in data["quests"]}
    monsters = {str(m["id"]) for m in data["monsters"]}
    items = {str(i["id"]) for i in data["items"]}
    pages = {p["id"] for p in data["pages"]}
    cats = {c["id"] for c in data["itemCategories"]} | {"setbonus", "enchants"}
    fixed = {"#home", "#maps", "#travel", "#bestiary", "#faq", "#quests-main", "#quests-side"}

    def ok(href: str) -> bool:
        if href in fixed:
            return True
        head, _, rest = href[1:].partition("-")
        if head == "map":
            stem = next((m for m in sorted(maps, key=len, reverse=True) if rest == m or rest.startswith(m + "-")), None)
            return stem is not None and (rest == stem or rest[len(stem) + 1:] in maps[stem])
        return {"quest": quests, "monster": monsters, "item": items, "page": pages, "items": cats}.get(head, set()) \
            .__contains__(rest)

    texts = []
    for page in data["pages"]:
        for section in page["sections"]:
            texts += [(f"page {page['id']}", t) for t in section.get("body", []) + section.get("after", [])]
            for row in (section.get("table") or {}).get("rows", []):
                texts += [(f"page {page['id']}", t) for t in row]
    for entry in data["faq"]:
        texts += [(f"faq {entry['id']}", t) for t in entry["answer"]]
    for entry in data["walkthroughs"].values():
        if entry.get("shortcut"):
            texts.append((f"walkthrough {entry['quest']}", entry["shortcut"]))
    return [f"{where}: broken link {href}" for where, text in texts for href in LINK_RE.findall(text) if not ok(href)]


def build(skip_images: bool) -> dict:
    config = yaml.safe_load(CONFIG.read_text())
    hand = yaml.safe_load(HAND_POINTS.read_text()) or {}
    book = Book(config, hand, skip_images)
    book.build_quests()
    book.build_maps()
    book.finish_quests()
    regions = build_regions(book)
    monster_list = [m for m in mm9.build_monsters(book.monsters, book.monster_maps)]
    for monster in monster_list:
        monster.pop("family_key", None)
    exclude = set(config.get("monster_portrait_exclude") or [])
    mm9.attach_portraits(monster_list, OUT, skip_images, exclude, PORTRAITS)
    mm9.attach_shots(book.maps, OUT, skip_images, set(config.get("shot_exclude") or []), SHOTS)
    attach_entrance_shots(book.maps)
    quests = book.quests
    monsters_by_id = {m["id"]: m for m in monster_list}
    story, walkthroughs = mm9.load_story(quests, book.maps, config, STORY, order=config["story_order"]) \
        if STORY.is_dir() and any(STORY.glob("*.yml")) else ([], {})
    names = {c["id"]: c["name"] for c in config["chapters"]}
    for chapter in story:
        chapter["title"] = names.get(chapter["id"], chapter["title"])  # the config's chapter names win
    mm9.quest_levels(quests, walkthroughs, book.maps, monsters_by_id, config)
    faq = mm9.load_faq(FAQ) if (FAQ / "faq.yml").exists() else []
    items = build_items(book)
    implants = build_implants(book)
    data = {
        "generated": "",
        "site": config["site"],
        "poiTypes": config["poi_types"],
        "regions": regions,
        "chapters": [{"id": c["id"], "name": c["name"]} for c in config["chapters"]],
        "maps": book.maps,
        "quests": list(quests.values()),
        "teachers": [], "vendors": [], "spellbooks": [], "services": [], "promotions": [],
        "story": story,
        "walkthroughs": walkthroughs,
        "faq": faq,
        "travel": build_travel(book),
        "monsters": monster_list,
        "pages": build_pages(book, implants),
        **items,
    }
    data["site"]["mapCount"] = len(book.maps)
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--skip-images", action="store_true", help="reuse map plans, map, icon and capture images")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    data = build(args.skip_images)
    faults = player_text_faults(data) + mm678.check_references(data) + link_faults(data)
    title = data["site"]["title"]
    mm678.write_site(OUT, "hesper", data, title)
    for folder, target in ((STORY / "img", "img/story"), (FAQ / "img", "img/faq")):
        if folder.is_dir():
            shutil.copytree(folder, OUT / target, dirs_exist_ok=True)
    counts = Counter(q["cat"] for q in data["quests"])
    print(f"hesper: {len(data['maps'])} maps, {sum(len(m['pois']) for m in data['maps'])} points, quests "
          f"{counts['main']} main / {counts['side']} side, {len(data['walkthroughs'])} walkthroughs, "
          f"{len(data['monsters'])} monsters ({sum(1 for m in data['monsters'] if m.get('img'))} portraits), "
          f"{len(data['items'])} items, {len(data['pages'])} pages, {len(data['faq'])} FAQ entries", file=sys.stderr)
    if faults:
        print("\n".join(faults[:80]), file=sys.stderr)
        raise SystemExit(f"{len(faults)} faults: fix the generator, site_config.yml, pages.yml, the story or the FAQ")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
