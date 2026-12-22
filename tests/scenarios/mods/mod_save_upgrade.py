"""Run the Evenmorn adventure across real releases in fresh game processes."""

import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def exercise(work, ruleset):
    scenario = yaml.safe_load((HERE / "content_map_operations.yml").read_text())
    steps = scenario["steps"]
    steps[0]["new_game_flow"]["ruleset"] = ruleset
    fixture = work / "fixture"
    shutil.copytree(HERE / scenario["mods"]["fixture"], fixture)
    scenario["mods"]["fixture"] = fixture.name
    mod = fixture / "fq_ops"
    original = work / "original" / mod.name
    shutil.copytree(mod, original)
    user = work / "user"
    user.mkdir()
    (user / "settings.ini").write_text("[video]\nvsync=true\n")
    saves = user / "saves"
    beach = saves / "beach.oysav"
    temple = saves / "temple.oysav"
    outside = saves / "outside.oysav"
    intermediate = saves / "intermediate.oysav"

    def run(label, actions):
        scenario["steps"] = actions
        script = work / (label + ".yml")
        script.write_text(yaml.safe_dump(scenario, sort_keys=False))
        print(ruleset, label, flush=True)
        result = subprocess.run([ROOT / "tools/heavy.sh", "6", ROOT / "build/game/openyamm",
                                 "--asset-root", ROOT / "assets_dev", "--user-data", user,
                                 "--headless-run-scenario", script, "--scenario-no-color"],
                                cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if result.returncode:
            sys.exit(result.stdout[-5000:])

    def checkpoint(name):
        return next(i for i, step in enumerate(steps) if step.get("save_game", {}).get("name") == name)

    def save(path):
        return {"save_game": {"name": path.stem, "path": str(path)}}

    def load(path, **options):
        return {"load_game": {"path": str(path), **options}}

    half = checkpoint("beach_half")
    looted = checkpoint("beach_looted")
    inside = checkpoint("temple_half")
    leave = {"load_map": {"map": "out09.odm"}}
    enter = {"load_map": {"map": "7d06.blv"}}
    settle = {"advance_runtime": {"seconds": 0.5}}
    run("original", steps[:half] + [save(beach)] + steps[half + 2:inside] + [save(temple), leave, settle, save(outside)])
    digest = hashlib.sha256(beach.read_bytes()).hexdigest()
    backup = saves / f"preupgrade_{digest}.oysav"
    start = steps[:3]
    survivor = steps[half + 2:looted - 2]
    cleared = steps[looted - 1]
    manifest = (mod / "mod.yml").read_text().replace('"1.0.0"', '"1.0.5"').replace('"1.0"', '"1.1"')
    manifest += 'compatible_from: "1.0.0"\n'
    (mod / "mod.yml").write_text(manifest)
    coast = mod / "maps/out09.yml"
    coast.write_text(coast.read_text().replace("Sea Chest", "Raider Chest"))
    (mod / "assets/sounds").mkdir(parents=True)
    with wave.open(str(mod / "assets/sounds/surf.wav"), "wb") as sound:
        sound.setparams((1, 2, 22050, 0, "NONE", ""))
        sound.writeframes(bytes(2048))

    # Neither a shortcut nor a failed backup may replace the live party.
    refused = load(beach, expect_failure=True, expect_status="Confirm the mod update")
    run("unconfirmed", start + [refused, {"assert": {"gold": 100}}])
    assert not backup.exists()
    blocked = backup
    blocked.mkdir()
    other_start = {"new_game_flow": {**start[0]["new_game_flow"], "start_map": "7out01.odm"}}
    run("no_space", [other_start, *start[1:], load(beach, approve_mod_upgrade=True, expect_failure=True,
                                                  expect_status="backup failed"),
                     {"assert": {"gold": 100, "map": "7out01.odm"}}])
    shutil.rmtree(blocked, ignore_errors=True)
    assert not backup.exists()
    Path(str(backup) + ".writing").write_bytes(b"interrupted copy")
    run("update", start + [load(beach, approve_mod_upgrade=True)] + steps[half + 2:looted + 1]
        + [{"load_game": {"name": "beach_looted"}}, cleared, load(outside, approve_mod_upgrade=True),
           save(intermediate)])
    assert backup.read_bytes() == beach.read_bytes()
    assert hashlib.sha256(backup.read_bytes()).hexdigest() == digest

    # Skip a release. The dungeon is rebuilt, the beach keeps its kills and emptied chest.
    (mod / "mod.yml").write_text(manifest.replace("1.0.5", "1.0.7") + "map_state_revisions: {7d06.blv: 2}\n")
    fresh = {"play_lua": {"source": "assert(ground_items(222) == 1)"}}
    run("rebuilt", start + [load(temple, approve_mod_upgrade=True), settle, fresh, leave, settle, cleared,
                            {"play_lua": {"source": "assert(ground_items(2) == 0)"}},
                            load(intermediate, approve_mod_upgrade=True), cleared, enter, settle, fresh,
                            {"lua_event": {"source": "SetValue(MapVar(41), 13)"}}, leave, enter, settle,
                            {"assert": {"state_dump_map_var": {"index": 41, "value": 13}}}])
    shutil.rmtree(mod)
    shutil.copytree(original, mod)
    run("rollback", start + [load(backup)] + survivor)


if __name__ == "__main__":
    for mode in sys.argv[1:] or ["standard", "standard:solo", "maw", "maw:solo"]:
        with tempfile.TemporaryDirectory(prefix="oyamm-upgrade-") as directory:
            exercise(Path(directory), mode)
