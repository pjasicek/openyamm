"""A mod whose released NPC topics move to other numbers (`renumbered` in mod.yml): saves of the old release go on, with
the mod left on and with it taken out between, each start of the game a process of its own.

  python3 tests/scenarios/mods/mod_renumber.py [standard] [maw]
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
# Oren the ferryman (NPC 7111), topics 61111-61113; each ferry takes the party to a map.
FIXTURE = HERE / "fixtures/mr_topic_travel"
MOVE = "renumbered: {npc_topics: [{begin: 61111, end: 61119, to: 60111}]}\n"


def exercise(work, ruleset):
    fixture = work / "fixture"
    shutil.copytree(FIXTURE, fixture)
    mod = fixture / "mr_ferry"
    user = work / "user"
    (user / "saves").mkdir(parents=True)
    (user / "settings.ini").write_text("[video]\nvsync=true\n")
    old, apart, moved = (user / "saves" / f"{name}.oysav" for name in ("old", "apart", "moved"))
    settle = {"advance_runtime": {"seconds": 0.5}}
    start = [{"new_game_flow": {"start_map": "out09.odm", "ruleset": ruleset}},
             {"setup_shortcut": {"kind": "immortal"}}, settle]

    def run(label, steps):
        script = work / f"{label}.yml"
        script.write_text(yaml.safe_dump({
            "id": f"mods.renumber.{label}", "title": label, "world": "mm7", "mode": "faithful", "tags": ["mods"],
            "mods": {"fixture": fixture.name}, "steps": start + steps}, sort_keys=False))
        result = subprocess.run([ROOT / "tools/heavy.sh", "6", ROOT / "build/game/openyamm",
                                 "--asset-root", ROOT / "assets_dev", "--user-data", user,
                                 "--headless-run-scenario", script, "--scenario-no-color"], cwd=work,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=300)
        if result.returncode:
            raise SystemExit(f"{ruleset} {label} failed:\n{result.stdout[-5000:]}")
        print(ruleset, label, "passed", flush=True)
        return result.stdout

    def save(path):
        return {"save_game": {"name": path.stem, "path": str(path)}}

    def load(path, **options):
        return {"load_game": {"path": str(path), **options}}

    # The script gave Oren's first place the Harmondale ferry, so a number left behind would leave it empty.
    speak = [{"lua_event": {"source": "evt.SpeakNPC(7111)"}},
             {"advance_runtime": {"seconds": 1, "present_dialogs": True}}]
    talk = speak + [
        {"assert": {"dialog": {"active": True, "action_label_absent": "Wrong ferry",
                               "action_label_present": "Ferry to Harmondale"}}},
        {"select_topic": {"match_label": "Ferry to Harmondale"}},
        {"advance_runtime": {"seconds": 1, "follow_map_move": True}}, {"assert": {"map": "7out02.odm"}}]
    run("original", [{"lua_event": {"source": "evt.SetNPCTopic(7111, 0, 61112) evt.SetNPCTopic(7111, 1, 0)"}},
                     settle, save(old)])

    def enable(*names):
        (fixture / "enabled.yml").write_text(yaml.safe_dump({"format": 1, "enabled": list(names)}))

    listed = (fixture / "enabled.yml").read_text()
    enable()
    run("without", [load(old, approve_mod_changes=True), settle, save(apart)])
    (fixture / "enabled.yml").write_text(listed)

    for path in mod.rglob("*"):
        if path.is_file():
            path.write_text(path.read_text().replace("6111", "6011"))
    text = (mod / "mod.yml").read_text().replace('version: "1.0.0"', 'version: "1.1.0"') \
        .replace('api: "1.0"', 'api: "1.3"') + 'compatible_from: "1.0.0"\n'
    (mod / "mod.yml").write_text(text)
    run("unsaid", [load(old, approve_mod_upgrade=True, expect_failure=True,
                        expect_status="The update changes records used by this save")])
    (mod / "mod.yml").write_text(text + MOVE)
    output = run("moved", [load(old, approve_mod_upgrade=True), settle, save(moved)] + talk + [load(moved)] + talk)
    assert "NPC topics of the save's mods have new numbers" in output
    run("back", [load(apart, approve_mod_changes=True), settle] + talk)


def main():
    modes = sys.argv[1:] or ["standard", "maw"]
    with tempfile.TemporaryDirectory(prefix="oyamm-renumber-") as directory, ThreadPoolExecutor(2) as pool:
        for mode in modes:
            (Path(directory) / mode).mkdir()
        list(pool.map(lambda mode: exercise(Path(directory) / mode, mode), modes))


if __name__ == "__main__":
    main()
