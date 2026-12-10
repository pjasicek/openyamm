#!/usr/bin/env python3
"""MM9 hand-ins hidden from a party that did the deed first (dialogue/hand_ins.yml).

MM9 quest items and deeds often set one key on the errand and another without it ("found first": Ludwig's manuscript
gives 16 or 110). This audit finds every RUDE row that needs a key its own NPC's dialogue never gives (a pickup, a kill,
a map script, another NPC), starts a talk with only those keys (and the keys the same script block gives with them),
and walks the dialogue from the first page, taking each row's keys as it goes (a closing row starts the talk again).
A row that is not on the first page, and has no first-page row of the same keys and effects, is reported, unless it
is listed in REVIEWED below with the reason it may stay where it is.

    python3 tools/mm9_import_discovery/audit_rude_hand_ins.py           # exit 1 on a row not reviewed
    python3 tools/mm9_import_discovery/audit_rude_hand_ins.py --all     # the reviewed rows too

A reported row is either a hand-in to bring to the first page (a row in dialogue/hand_ins.yml) or a row to review
here. The key sources it prints are a guide only (literal giveKey/reward calls and world items' set_qbits).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import deque
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
MM9 = ROOT / "assets_dev/worlds/mm9"
JOURNAL_RUDE = 997  # NPC997.rude: the journal, not a person

# (rude, node, slot): why the row may stay off the first page (audit of 2026-12-10).
REVIEWED = {
    **{(2, 10, slot): "Forad's region lore, under his questions" for slot in range(4, 14)},
    (2, 3, 1): "Forad's own story page",
    (3, 7, 2): "clan leader: inside the clan talk the player walks",
    (45, 5, 2): "clan leader: inside the clan talk the player walks",
    (87, 9, 2): "clan leader: inside the clan talk the player walks",
    (87, 8, 3): "clan leader: inside the clan talk the player walks",
    (127, 4, 2): "clan leader: inside the clan talk the player walks",
    (180, 7, 3): "clan leader: inside the clan talk the player walks",
    (180, 5, 3): "clan leader: inside the clan talk the player walks",
    (239, 9, 2): "clan leader: inside the clan talk the player walks",
    (3, 14, 2): "war council: the first page has its own row",
    (45, 40, 2): "war council: the first page has its own row",
    (87, 12, 2): "war council: the first page has its own row",
    (127, 13, 2): "war council: the first page has its own row",
    (180, 17, 2): "war council: the first page has its own row",
    (239, 16, 2): "war council: the first page has its own row",
    (3, 30, 2): "lore question",
    (4, 20, 1): "the diary's page, opened by 'About that book you were looking for.'",
    (4, 20, 2): "the diary's page, opened by 'About that book you were looking for.'",
    (5, 10, 1): "the Thjorad sale page, opened by 'We've got some Thjorad to sell'",
    (5, 10, 2): "the Thjorad sale page, opened by 'We've got some Thjorad to sell'",
    (5, 10, 3): "the Thjorad sale page, opened by 'We've got some Thjorad to sell'",
    (18, 3, 2): "lore question",
    (24, 4, 2): "an answer within the mine talk",
    (25, 2, 2): "an answer within the refinery talk",
    (51, 1, 1): "lore question",
    (51, 1, 3): "lore question",
    (73, 1, 1): "the children's second page, after 'Your pappa is in jail for stealing.'",
    (74, 1, 2): "the children's second page, after 'Your pappa is in jail for stealing.'",
    (75, 1, 2): "the children's second page, after 'Your pappa is in jail for stealing.'",
    (132, 1, 1): "lore question",
    (140, 14, 2): "a bank's service page",
    (190, 15, 1): "the maypole offer, under 'What do you do?'",
    (206, 1, 1): "lore question",
    (206, 1, 2): "lore question",
    (334, 11, 4): "Hanndl: Gungnir is a chest item here and gives no key, so 355 is never set; his click gives 354",
    (362, 1, 3): "lore question",
    (417, 1, 1): "the trial, under 'Hello.'",
    (419, 1, 1): "the prison clerk's interrogation page",
    (419, 1, 3): "the prison clerk's interrogation page",
}

GIVE_KEY = re.compile(r"giveKey\(((?:[^()]|\([^()]*\))*)\)")
REWARD = re.compile(r"\breward\((\d+)")


def parse_row(fields: list[str], source: str) -> dict | None:
    if len(fields) < 30 or not re.fullmatch(r"\d+", fields[0].strip()):
        return None
    ints = [int(x) if re.fullmatch(r"-?\d+", x.strip()) else 0 for x in fields[:30]]
    nxt = ints[5]
    grants = [k for k in ints[15:20] if k > 0]
    removes = [k for k in ints[25:30] if k > 0]
    if nxt < -1 and nxt not in (-10, -11, -14):  # service rows reuse the tail as parameters
        grants, removes = [], []
    return {"rude": ints[0], "node": ints[1], "slot": ints[2], "prompt": fields[3], "next": nxt,
            "req": [ints[i] for i in (6, 8, 10, 12, 14) if ints[i] > 0], "grants": grants,
            "forb": [k for k in ints[20:25] if k > 0], "removes": removes, "source": source}


def load_rows() -> dict[int, list[dict]]:
    """Every RUDE's rows, with promotions.yml's and hand_ins.yml's added rows; a hand-in row is marked with the
    (rude, node, slot) of the row it brings forward (`hides`)."""
    rows: dict[int, list[dict]] = {}

    def add(fields: list[str], source: str, hides: tuple | None = None) -> None:
        row = parse_row(fields, source)
        if row:
            row["hides"] = hides
            rows.setdefault(row["rude"], []).append(row)

    for path in sorted((MM9 / "dialogue/rude").glob("NPC*.rude")):
        if path.name == "NPCNAME.rude":
            continue
        with path.open(encoding="latin-1") as handle:
            for record in csv.reader(handle):
                add(record, path.name)
    promotions = yaml.safe_load((MM9 / "dialogue/promotions.yml").read_text())
    for text in promotions.get("added_rows") or []:
        for record in csv.reader(io.StringIO(text)):
            add(record, "promotions.yml")
    hand_ins = yaml.safe_load((MM9 / "dialogue/hand_ins.yml").read_text())
    for entry in hand_ins.get("hand_ins") or []:
        for record in csv.reader(io.StringIO(entry["row"])):
            add(record, "hand_ins.yml", tuple(entry["hides"]))
    for waiver in promotions.get("waived_required_keys") or []:
        for row in rows.get(waiver["rude"], []):
            row["req"] = [k for k in row["req"] if k != waiver["key"]]
    return rows


def lua_keys(argument: str) -> set[int]:
    argument = re.sub(r"hasKey\(\s*\d+\s*\)", "", argument)
    return {int(n) for n in re.findall(r"\b\d+\b", argument) if n not in ("0", "1")}


def key_sources() -> tuple[dict[int, set[str]], dict[int, set[int]]]:
    """Keys set outside dialogue (where), and the keys each is given with in one script block."""
    sources: dict[int, set[str]] = {}
    given_with: dict[int, set[int]] = {}
    for scene in (MM9 / "maps").glob("*.scene.yml"):
        text = scene.read_text()
        data = json.loads(text) if text.lstrip().startswith("{") else yaml.safe_load(text)
        for item in data.get("world_items") or []:
            for qbit in item.get("set_qbits") or []:
                sources.setdefault(qbit - 90000, set()).add("pickup " + item["source_id"])
    for lua in sorted((MM9 / "events").rglob("*.lua")):
        for block in re.split(r"\n(?=\S)", lua.read_text()):
            keys = {k for m in GIVE_KEY.finditer(block) for k in lua_keys(m.group(1))}
            keys |= {int(m.group(1)) for m in REWARD.finditer(block)}
            for key in keys:
                sources.setdefault(key, set()).add("lua " + lua.stem)
                given_with.setdefault(key, set()).update(keys)
    return sources, given_with


def visible(row: dict, keys: frozenset[int]) -> bool:
    return all(k in keys for k in row["req"]) and not any(k in keys for k in row["forb"])


def depth_to(rows: list[dict], rude: int, targets: list[dict], start_keys: set[int], max_depth: int = 10):
    """Pages walked before one of targets shows (1: the first page), and the prompts chosen on the way."""
    start = (rude, frozenset(start_keys))
    seen = {start}
    queue = deque([(start, 1, [])])
    while queue:
        (node, keys), depth, path = queue.popleft()
        if depth > max_depth:
            continue
        for row in sorted((r for r in rows if r["node"] == node), key=lambda r: r["slot"]):
            if not visible(row, keys):
                continue
            if any(row is target for target in targets):
                return depth, path
            next_keys = (set(keys) | set(row["grants"])) - set(row["removes"])
            state = (row["next"] if row["next"] >= 0 else rude, frozenset(next_keys))
            if state not in seen:
                seen.add(state)
                queue.append((state, depth + 1, path + [row["prompt"]]))
    return None, None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--all", action="store_true", help="also print the reviewed rows")
    args = parser.parse_args()

    rows_by_rude = load_rows()
    sources, given_with = key_sources()
    own = {rude: {k for row in rows for k in row["grants"]} for rude, rows in rows_by_rude.items()}
    found = 0
    for rude, rows in sorted(rows_by_rude.items()):
        if rude >= JOURNAL_RUDE:
            continue
        for row in rows:
            external = [k for k in row["req"] if k not in own[rude]]
            if not external:
                continue
            with_keys = set().union(*(given_with.get(k, set()) for k in external))
            # the row, or the hand_ins.yml row that brings it forward; started with the outside keys alone, with the
            # keys given with them, and with the row's own keys too (the talk that gives them was had before)
            key = (rude, row["node"], row["slot"])
            targets = [row] + [r for r in rows if r["hides"] == key]
            starts = [set(external), set(external) | with_keys, set(row["req"]), set(row["req"]) | with_keys]
            starts += [set(external) | set(t["req"]) for t in targets[1:]]
            results = [depth_to(rows, rude, targets, start) for start in starts]
            results = sorted((r for r in results if r[0] is not None), key=lambda r: r[0])
            depth, path = results[0] if results else (None, None)
            if depth == 1:
                continue
            reason = REVIEWED.get(key)
            if reason and not args.all:
                continue
            found += 0 if reason else 1
            where = {k: sorted(sources.get(k, set())) or ["?"] for k in external}
            print(f"RUDE {rude} node {row['node']} slot {row['slot']} ({row['source']}): {row['prompt']!r}")
            print(f"    needs {row['req']}, not {row['forb']}; set elsewhere: {where}")
            print(f"    found first: " + (f"page {depth} via {path}" if depth else "never shown"))
            if reason:
                print(f"    reviewed: {reason}")
    print(f"{found} row(s) not reviewed")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
