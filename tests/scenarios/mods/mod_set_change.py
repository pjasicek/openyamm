"""Saves that go on with other mods (docs/plans/MOD_ADD_REMOVE_SAVES.md), each start of the game a process of its own:
four mods and a fifth, eight and one less, one swapped, all off and on again, a party inside a removed mod's map, the
refusals, and a modless save beside them that must stay as it is.

  python3 tests/scenarios/mods/mod_set_change.py [standard] [maw] [growing] [emptying] [refusals]
"""

from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIXTURES = HERE / "fixtures"
RESET = "its state was reset"
# fq_ops first: its sea chest is then event 62000 of Evenmorn Island, whatever the others add.
FOUR = ["fq_ops", "bloodmoon_isle", "fc_trader", "fl_watch"]
MEMBERS = [
    {"name": "Ana", "class": "Knight", "level": 5, "skills": [{"name": "Sword", "level": 4, "mastery": 1}],
     "equipment": {}},
    {"name": "Bo", "class": "Knight", "level": 5, "skills": [{"name": "Sword", "level": 4, "mastery": 1}],
     "equipment": {}}]


def lua(source):
    return {"play_lua": {"source": source}}


def grant(item, member=0, count=1):
    return {"grant_item": {"item_id": item, "member_index": member, "count": count}}


def bit(number):
    return {"setup_shortcut": {"kind": "set_qbit", "id": number}}


def map_var(index, value):
    return {"assert": {"state_dump_map_var": {"index": index, "value": value}}}


def drop(item):
    """The party drops one at its feet, on the ground of the map."""
    return {"console": {"line": f"item drop {item}", "expect_contains": f"Dropped item {item}"}}


SETTLE = {"advance_runtime": {"seconds": 0.5}}


def tiny(mods, number, **manifest):
    """A small mod: an item, a quest bit, a lantern on Evenmorn Island, a count of the arrivals there and a daily bell."""
    name = f"tiny_{number}"
    folder = mods / name
    base = 14200 + number * 10
    for part in ("tables", "maps", "scripts"):
        (folder / part).mkdir(parents=True)
    (folder / "mod.yml").write_text(yaml.safe_dump({
        "format": 2, "id": name, "name": f"Tiny {number}", "version": "1.0.0", "api": "1.3", "save_schema": 1,
        "worlds": ["mm7"], "lua_api": {"version": "1.0", "features": {"observers": 2}},
        "idRanges": {"items": {"begin": base, "end": base + 9},
                     "qbits": {"begin": 144000 + number * 10, "end": 144009 + number * 10}},
        "tables": [{"table": "items", "append": "tables/items.yml"}],
        "scripts": [{"file": "scripts/isle.lua", "map": "out09.odm"}],
        "maps": [{"world": "mm7", "file": "out09.odm", "kind": "overlay", "operations": "maps/out09.yml"}],
        **manifest}, sort_keys=False))
    (folder / "tables/items.yml").write_text(yaml.safe_dump([{
        "number": base, "picture": "7item122", "name": f"Tiny Ring {number}", "value": 100, "equip_stat": "Ring",
        "skill_group": "Misc", "identify_difficulty": 0, "unidentified_name": "Ring", "sprite": 185,
        "description": "A ring."}]))
    (folder / "maps/out09.yml").write_text(yaml.safe_dump([{
        "id": "lantern", "add": "decoration", "decoration": "dec07", "at": [9100 + number * 40, -3300, 32]}]))
    (folder / "scripts/isle.lua").write_text(
        'mod.on("map_enter", {}, function(payload)\n'
        '    mod.set("arrivals", mod.get("arrivals", 0) + 1)\nend)\n'
        'mod.on("time_of_day", {hour = 12}, function(payload)\n'
        f'    evt.SetQuestBit({144001 + number * 10})\nend)\n')
    return name


class Game:
    def __init__(self, work, ruleset):
        self.work = work
        self.ruleset = ruleset
        self.fixture = work / "mods"
        self.fixture.mkdir(parents=True)
        self.store = work / "store"
        self.store.mkdir()
        self.user = work / "user"
        self.user.mkdir()
        (self.user / "settings.ini").write_text("[video]\nvsync=true\n")
        self.saves = self.user / "saves"
        sources = {"bloodmoon_isle": ROOT / "examples/mods/bloodmoon_isle/mods/bloodmoon_isle",
                   "fc_trader": FIXTURES / "content_two_mods/fc_trader", "fl_watch": FIXTURES / "content_lua/fl_watch",
                   "fq_ops": FIXTURES / "content_map_operations/fq_ops"}
        for name, source in sources.items():
            shutil.copytree(source, self.store / name)
        for number in range(1, 6):
            tiny(self.store, number)
        tiny(self.store, 6, allow_add_to_save=False)
        tiny(self.store, 7, allow_remove_from_save=False)
        self.log = ""

    def path(self, name):
        return self.saves / f"{name}.oysav"

    def save(self, name):
        return {"save_game": {"name": name, "path": str(self.path(name))}}

    def load(self, name, **options):
        return {"load_game": {"path": str(self.path(name)), **options}}

    def refused(self, name, status, **options):
        return self.load(name, expect_failure=True, expect_status=status, **options)

    def changed(self, name):
        return self.load(name, approve_mod_changes=True)

    # Only the listed mods are in the folder: those that are not are uninstalled, not just off.
    def run(self, label, mods, actions, start="out09.odm"):
        shutil.rmtree(self.fixture)
        self.fixture.mkdir()
        for name in mods:
            shutil.copytree(self.store / name, self.fixture / name)
        (self.fixture / "enabled.yml").write_text(yaml.safe_dump({"format": 1, "enabled": mods}))
        script = self.work / (label + ".yml")
        script.write_text(yaml.safe_dump({
            "id": "mods.mod_set_change." + label, "title": label, "world": "mm7", "mode": "faithful", "tags": ["mods"],
            "mods": {"fixture": self.fixture.name},
            "steps": [{"new_game_flow": {"start_map": start, "ruleset": self.ruleset,
                                         "party": {"gold": 100, "food": 20, "members": MEMBERS}}},
                      {"setup_shortcut": {"kind": "immortal"}}, SETTLE, *actions]}, sort_keys=False))
        result = subprocess.run([ROOT / "tools/heavy.sh", "6", ROOT / "build/game/openyamm",
                                 "--asset-root", ROOT / "assets_dev", "--user-data", self.user,
                                 "--headless-run-scenario", script, "--scenario-no-color"],
                                cwd=self.work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.log = result.stdout
        if result.returncode:
            raise SystemExit(f"{self.ruleset} {label} FAILED\n" + result.stdout[-6000:])
        print(self.ruleset, label, "passed", flush=True)
        return result.stdout

    def digest(self, name):
        return hashlib.sha256(self.path(name).read_bytes()).hexdigest()


# What the four mods' own content looks like once the party has played with it: it must be so after every change of the
# others. The sea chest and one raider of fq_ops, the worn Moonstone Ring, quest bits, variables, a map variable.
PLAYED = [lua("loot_chest(62000)"), {"damage_actor": {"all": True, "monster_ids": [271], "limit": 1, "amount": 100000}},
          {"advance_runtime": {"seconds": 2}}, grant(14101), {"equip_item": {"item_id": 14101, "member_index": 0,
                                                                              "slot": "ring1"}},
          bit(140002), bit(141001), {"lua_event": {"source": "SetValue(MapVar(41), 13)"}}]
KEPT = [SETTLE, {"assert": {"map": "out09.odm", "qbit_set": [140002, 141001],
                            "actor_count": {"monster_id": 271, "min": 1, "max": 1}}},
        {"assert": {"equipped_item": [{"item_id": 14101, "member_index": 0, "slot": "ring1"}]}}, map_var(41, 13),
        lua("loot_chest(62000)\nassert(item_count(101) == 1 and item_count(222) == 1, pack_items())")]


def growing(game):
    """Four mods and a fifth, eight and one less, a swap, and one back."""
    five = FOUR + [tiny_id(1)]
    eight = five + [tiny_id(2), tiny_id(3), tiny_id(4)]
    seven = five + [tiny_id(3), tiny_id(4)]
    swapped = five + [tiny_id(3), tiny_id(5)]
    game.run("four", FOUR, PLAYED + [game.save("four")])
    four = game.digest("four")
    log = game.run("five", five, [
        game.refused("four", "Confirm the change of mods"), {"assert": {"gold": 100, "map": "out09.odm"}},
        game.changed("four"), *KEPT, bit(144010), grant(14210, 1), game.save("five"), game.load("five"), *KEPT])
    assert RESET not in log, log[-4000:]
    assert game.digest("four") == four
    assert (game.saves / f"preupgrade_{four}.oysav").read_bytes() == game.path("four").read_bytes()
    log = game.run("eight", eight, [
        game.changed("five"), *KEPT, lua("assert(item_count(14210) == 1, pack_items())"),
        bit(144020), bit(144030), grant(14220, 0), grant(14220, 1), grant(14230, 1),
        {"equip_item": {"item_id": 14220, "member_index": 1, "slot": "ring1"}},
        grant(14220, 0), drop(14220), lua("assert(ground_items(14220) == 1, ground_items(14220))"),
        lua("assert(take(14220) and held() == 14220)"), game.save("eight"), game.load("eight"), *KEPT[:-1]])
    assert RESET not in log, log[-4000:]
    log = game.run("seven", seven, [
        game.changed("eight"), *KEPT,
        lua("assert(held() == 0 and item_count(14220) == 0 and ground_items(14220) == 0, pack_items())\n"
            "assert(item_count(14210) == 1 and item_count(14230) == 1, pack_items())"),
        {"assert": {"qbit_set": [144010, 144030]}}, game.save("seven"), game.load("seven"), *KEPT])
    assert RESET not in log, log[-4000:]
    log = game.run("swapped", swapped, [game.changed("seven"), *KEPT, grant(14250),
                                        lua("assert(item_count(14220) == 0)"), game.save("swapped")])
    assert RESET not in log, log[-4000:]
    # Tiny 2 back after two changes without it: the worn one, the held one and the dropped one, once.
    log = game.run("back", eight, [
        game.changed("swapped"), *KEPT, {"assert": {"qbit_set": [144020]}},
        lua("assert(item_count(14220) == 4, item_count(14220) .. ' ' .. pack_items())\nassert(item_count(14250) == 0)"),
        game.save("back"), game.load("back"), *KEPT, lua("assert(item_count(14220) == 4, pack_items())")])
    assert RESET not in log, log[-4000:]
    # The other order of the same mods is no change of the set.
    game.run("order", [FOUR[0], FOUR[1], FOUR[3], FOUR[2]] + [tiny_id(1)], [
        game.refused("five", "another order", approve_mod_changes=True)])


def tiny_id(number):
    return f"tiny_{number}"


def emptying(game):
    """All mods off and on again, from Evenmorn Island and from inside a mod's own map."""
    game.run("made", FOUR, PLAYED + [
        game.save("isle"), {"load_map": {"map": "fc_den.blv"}}, SETTLE, drop(995),
        {"lua_event": {"source": "SetValue(MapVar(42), 7)"}}, game.save("den")])
    game.run("none", [], [
        game.refused("den", "Confirm the change of mods"), game.changed("den"), SETTLE,
        # The party left Emerald Isle's rules behind or not: the world's own return map either way.
        # The gem dropped in the den comes along, to the cursor as any given item.
        lua("assert(item_count(14101) == 0 and held() == 995, pack_items())\nassert(stow())"),
        {"assert": {"gold": 100}}, game.save("den_off"), game.load("den_off"), SETTLE,
        game.changed("isle"), SETTLE, {"assert": {"map": "out09.odm", "actor_count": {"monster_id": 271, "max": 0}}},
        game.save("isle_off"), game.load("isle_off")])
    game.run("again", FOUR, [
        game.changed("den_off"), SETTLE, lua("assert(item_count(14101) == 1, pack_items())"),
        {"load_map": {"map": "fc_den.blv"}}, SETTLE, map_var(42, 7),
        lua("assert(ground_items(995) == 0 and item_count(995) == 1, pack_items())"),
        game.changed("isle_off"), SETTLE, {"assert": {"map": "out09.odm", "qbit_set": [140002, 141001]}},
        lua("assert(item_count(14101) == 1, pack_items())")])


def refusals(game):
    """An author's veto, a full pack, and a modless save beside modded ones."""
    game.run("plain", [], [grant(995, 0), game.save("plain"), game.load("plain"),
                           {"lua_event": {"source": "SetValue(MapVar(41), 5)"}}, game.save("plain_var")])
    log = game.run("vetoes", [tiny_id(6), tiny_id(7)], [
        game.refused("plain", "needs a new game", approve_mod_changes=True), game.save("vetoed")])
    log = game.run("vetoed", [tiny_id(6)], [
        game.refused("vetoed", "must stay on", approve_mod_changes=True)])
    log = game.run("first_mod", [tiny_id(1)], [
        game.changed("plain_var"), SETTLE, map_var(41, 5), grant(14210), game.save("one")])
    assert RESET not in log, log[-4000:]
    # No room for the returning ring: it waits, and comes at the next load once there is.
    log = game.run("last_mod", [], [
        game.changed("one"), SETTLE, map_var(41, 5), lua("assert(item_count(14210) == 0)"),
        grant(995, 0, 125), grant(995, 1, 126), game.save("full")])
    assert RESET not in log, log[-4000:]
    # MAW's bags always have some.
    waits = "assert(item_count(14210) == 0, pack_items())\n" if game.ruleset == "standard" else ""
    game.run("no_room", [tiny_id(1)], [
        game.changed("full"), SETTLE, lua(waits + "assert(discard(995))"),
        game.save("room"), game.load("room"), lua("assert(item_count(14210) == 1, pack_items())"),
        game.save("room"), game.load("room"), lua("assert(item_count(14210) == 1, pack_items())")])


def main():
    wanted = set(sys.argv[1:])
    parts = {part.__name__: part for part in (growing, emptying, refusals)}
    jobs = [(parts[name], ruleset) for ruleset in ("standard", "maw") if ruleset in wanted or not wanted - set(parts)
            for name in parts if name in wanted or not wanted & set(parts)]

    with tempfile.TemporaryDirectory(prefix="oyamm-mod-set-") as directory:
        def exercise(job):
            part, ruleset = job
            part(Game(Path(directory) / f"{part.__name__}_{ruleset}", ruleset))

        with ThreadPoolExecutor(3) as pool:
            failures = [future.exception() for future in [pool.submit(exercise, job) for job in jobs]
                        if future.exception()]

    if failures:
        sys.exit("\n\n".join(str(failure) for failure in failures))


if __name__ == "__main__":
    main()
