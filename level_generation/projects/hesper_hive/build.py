#!/usr/bin/env python3
"""Build the Hesper world package, assets_dev/worlds/hesper, and its engine rows (lane W; PLAN.md section 2; since
2026-11-27 assets_dev, DECISIONS H-104, which replaced H-1's output/hesper_hive/root package).

    python3 build.py                    world tables (world/tools/build_world.py), package copy, engine rows, no maps
    python3 build.py --maps             also build and install every map project that exists (maps/<key>/project.yml)
    python3 build.py --models --maps    cook accepted Hesper models from assets_source and rebuild the maps
    python3 build.py --maps cinder d01  only these
    python3 build.py --check            say what would change; write nothing (exit 1 on a difference)

The source of truth stays here (world/, art/, maps/, the sounds' install.yml files). A build writes the package into
assets_dev/worlds/hesper and Hesper's opt-in rows into assets_dev/engine (engine_contributions: the icon package
line, the terrain library rows, the texture frame rows, the projectile effect bindings of Hesper's objects, MAW's
Hesper files); every write is a temporary file and a
rename. Package sync tracks only the files it supplies (worlds/hesper/.package_files); maps, bakes and models are
installed into the package by oymap, the bake tools and tools/install_model.py.

output/hesper_hive/root stays for the lanes' commands: every entry links to assets_dev (engine, campaigns,
languages, the six worlds), so --asset-root output/hesper_hive/root and --asset-root assets_dev load the same files.
Game runs: build-hesper/game/openyamm (else build/game/openyamm) --asset-root output/hesper_hive/root.

Map builds take the map's lock (output/hesper_hive/locks/<stem>.lock, the one map lanes hold around edit, build and
install) and one of the three heavy slots (tools/slot.sh, cap 8). Hesper declares its own map ids (world.yml
idRanges.maps), so `oymap install --root` writes only into worlds/hesper and never an engine table; the build checks
that before every install and that the engine's map tables are unchanged after it.
"""
import argparse
import fcntl
import filecmp
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
ASSETS = REPO / "assets_dev"
OUTPUT = REPO / "output/hesper_hive"
ROOT = OUTPUT / "root"
WORLD_SOURCE = HERE / "world"
# The world package (lane HR, DECISIONS H-104): assets_dev, as Xeen's. The root links it.
WORLD = ASSETS / "worlds/hesper"
LOCKS = OUTPUT / "locks"
MAP_KEYS = ["cinder", "kreegfall", "d01", "d02", "d03", "d04", "d05", "d06", "d07",
            # Map 2's dungeons (lanes V-D1 d08-d11, V-D2 d12-d14; MAP2_PLAN.md); a key without a project is skipped.
            "d08", "d09", "d10", "d11", "d12", "d13", "d14",
            # Map 2's outdoor map (lane V-O).
            "vharakesh"]
LINKED_TOP = ["engine", "campaigns", "languages"]
LINKED_WORLDS = ["mm6", "mm7", "mm8", "mm9", "xeen", "hesper"]
ART = HERE / "art"
# Package parts that are authoring material, never mounted.
NOT_PACKAGED = {"source", "tools", "__pycache__"}
PACKAGE_LIST = WORLD / ".package_files"
# The engine tables an install could write for a world without its own map ids (it must never happen here).
ENGINE_MAP_TABLES = ["map_stats.txt", "bolster_maps.txt", "outdoor_travels.txt", "continent_settings.txt",
                     "map_navigation.txt"]


def studio_binary():
    for candidate in ("openyamm-studio/build-hesper/oymap", "openyamm-studio/build-xeen/oymap",
                      "openyamm-studio/build/oymap"):
        path = REPO / candidate
        if path.exists():
            return path
    raise SystemExit("no oymap binary (openyamm-studio/build-hesper, build-xeen or build)")


def write_atomically(path, content, check, changes):
    """Write a text file through a temporary file and a rename: assets_dev files share inodes with output/ mirrors."""
    if path.is_file() and not path.is_symlink() and path.read_text() == content:
        return
    changes.append(f"write {path.relative_to(REPO)}")
    if not check:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".hesper.tmp")
        temporary.write_text(content)
        temporary.chmod(0o644)
        temporary.replace(path)


def engine_contributions(check):
    """Hesper's opt-in rows in assets_dev/engine (lane HR, DECISIONS H-104): the engine reads none of these from a
    world. Each is Hesper's alone and never changes what MM6-MM9 or Xeen read. MAW's `ruleset.yml worlds:` line and the
    terrain layers' cooked files are not written here (the line by hand, the layers by tools/terrain_materials.py cook)."""
    changes = []
    engine = ASSETS / "engine"
    # The icon package policy: one line, after the other worlds'.
    policy = engine / "icon_packages.txt"
    lines = policy.read_text().splitlines()
    if "worlds/hesper x2" not in lines:
        write_atomically(policy, "\n".join(lines).rstrip() + "\nworlds/hesper x2\n", check, changes)
    # The terrain library: Hesper's rows (art/terrain/library_hesper.yml, hh_terrain.py write), in the format
    # tools/terrain_materials.py prepare writes the file in (it keeps rows it did not prepare).
    library_path = engine / "terrain_materials/library.yml"
    library = yaml.safe_load(library_path.read_text())
    rows = yaml.safe_load((ART / "terrain/library_hesper.yml").read_text())["materials"]
    if any(library["materials"].get(name) != row for name, row in rows.items()):
        library["materials"].update(rows)
        library["materials"] = dict(sorted(library["materials"].items()))
        header = "".join(line + "\n" for line in library_path.read_text().splitlines() if line.startswith("#"))
        content = header + yaml.safe_dump(library, sort_keys=False, default_flow_style=None, width=118)
        write_atomically(library_path, content, check, changes)
    # The texture frame table: Hesper's animated faces (the Demon Gate vortex) after the stock rows, so every stored
    # frame-table index of the other worlds' faces keeps its row. A row already there is replaced where it stands.
    frames_path = engine / "data_tables/texture_frame_data.txt"
    hesper_rows = [line for line in (ART / "texture_frames_hesper.txt").read_text().splitlines()
                   if line and not line.startswith("#")]
    by_name = {row.split("\t")[0].lower(): row for row in hesper_rows}
    table = frames_path.read_text().splitlines()
    present = {line.split("\t")[0].lower() for line in table}
    table = [by_name.get(line.split("\t")[0].lower(), line) for line in table]
    table += [row for row in hesper_rows if row.split("\t")[0].lower() not in present]
    write_atomically(frames_path, "\n".join(table) + "\n", check, changes)
    # Projectile effects bound to Hesper's object names (lane CV): the `objects` block closing the engine's binding
    # file, from the marker line to the end (the engine reads object bindings only beside its effect library).
    bindings_path = engine / "effects/projectiles.yml"
    bindings = yaml.safe_load((WORLD_SOURCE / "source/effect_bindings.yml").read_text())["objects"]
    current = bindings_path.read_text()
    marker = "# Hesper's object bindings"
    stock = current[:current.index(marker)] if marker in current else current
    if "\nobjects:" in stock:
        raise SystemExit(f"{bindings_path} has an `objects` block of its own; merge Hesper's by hand")
    block = [marker + " (lane CV): written by level_generation/projects/hesper_hive/build.py from its",
             "# world/source/effect_bindings.yml; edit that file, not this block.", "objects:"]
    for name, binding in bindings.items():
        block.append(f"  {name}:")
        for key, value in binding.items():
            if isinstance(value, dict):
                value = "{" + ", ".join(f"{k}: {list(v) if isinstance(v, list) else v}" for k, v in value.items()) + "}"
            block.append(f"    {key}: {value}")
    write_atomically(bindings_path, stock.rstrip("\n") + "\n" + "\n".join(block) + "\n", check, changes)
    # MAW's Hesper balance (DECISIONS H-43) and item bases (lane KL), beside MAW's MM9 and Xeen files.
    maw = engine / "rulesets/maw/worlds/hesper"
    write_atomically(maw / "balance.yml", (WORLD_SOURCE / "source/maw_balance.yml").read_text(), check, changes)
    write_atomically(maw / "item_bases.yml", (WORLD_SOURCE / "source/maw_item_bases.yml").read_text(), check, changes)
    return changes


def ensure_links(check):
    """The root links the engine, campaigns, languages and every world, Hesper too, to assets_dev."""
    changes = []
    wanted = [(ROOT / name, ASSETS / name) for name in LINKED_TOP]
    wanted += [(ROOT / "worlds" / name, ASSETS / "worlds" / name) for name in LINKED_WORLDS]
    for link, target in wanted:
        if link.is_symlink() and Path(os.readlink(link)) == target:
            continue
        if link.exists() and not link.is_symlink():
            raise SystemExit(f"{link} is a real folder; the root links {link.name} to assets_dev (move it by hand)")
        changes.append(f"link {link.relative_to(OUTPUT)} -> {target.relative_to(REPO)}")
        if not check:
            link.parent.mkdir(parents=True, exist_ok=True)
            temporary = link.with_name(link.name + ".tmp")
            temporary.unlink(missing_ok=True)
            temporary.symlink_to(target, target_is_directory=target.is_dir())
            temporary.replace(link)
    return changes


def package_files():
    files = {}
    for path in sorted(WORLD_SOURCE.rglob("*")):
        relative = path.relative_to(WORLD_SOURCE)
        if path.is_dir() or relative.parts[0] in NOT_PACKAGED or "__pycache__" in relative.parts:
            continue
        if path.suffix in (".md", ".lock", ".tmp") or path.name.startswith("."):
            continue
        files[relative] = path
    for source, destination in [
        (ART / "textures/work/runtime/worlds/hesper", Path(".")),
        (ART / "sky/work/cooked/engine/rendering/sky", Path("rendering/sky")),
        (ART / "ui/install", Path(".")),
    ]:
        if not source.is_dir():
            raise SystemExit(f"missing art delivery {source}; see art/*/INDEX.md")
        for path in sorted(source.rglob("*")):
            if path.is_file():
                files[destination / path.relative_to(source)] = path
    files[Path("rendering/sky/sky.yml")] = ART / "sky/sky.yml"
    # The Web of Worlds' Lantern library both planets run (Kore's lane W, K-22): until lane E's S-5 a world's
    # world_common.lua, which the engine loads before hesper_common.lua.
    files[Path("events/common/world_common.lua")] = REPO / "level_generation/projects/web_world2/shared/web_guide.lua"
    # The world's own liquids file (lane HR): the engine reads it for Hesper's maps before engine/liquids/liquids.yml.
    files[Path("liquids/liquids.yml")] = ART / "liquids_hesper.yml"
    files[Path("terrain_materials/world.yml")] = ART / "terrain/world.yml"
    for manifest in sorted((REPO / "level_generation/sounds").glob("hh_*/install.yml")):
        data = yaml.safe_load(manifest.read_text())
        for entry in data.get("sounds", []):
            name = entry["name"]
            files[Path("audio/hesper") / (name + ".wav")] = manifest.parent / entry["file"]
        for entry in data.get("music", []):
            name = Path("music") / (str(entry["track"]) + ".mp3")
            if name in files:
                raise SystemExit(f"{manifest}: duplicate Hesper music track {entry['track']}")
            files[name] = manifest.parent / entry["file"]
    return files


def sync_package(check):
    """Copy world/ into worlds/hesper; remove what an earlier copy put there and world/ no longer has."""
    changes = []
    files = package_files()
    previous = set(PACKAGE_LIST.read_text().split("\n")) - {""} if PACKAGE_LIST.exists() else set()
    for relative, source in files.items():
        target = WORLD / relative
        if target.exists() and filecmp.cmp(source, target, shallow=False):
            continue
        changes.append(f"copy {relative}")
        if not check:
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(target.name + ".tmp")
            shutil.copyfile(source, temporary)
            temporary.chmod(0o644)
            temporary.replace(target)
    current = {relative.as_posix() for relative in files}
    for stale in sorted(previous - current):
        target = WORLD / stale
        if target.exists():
            changes.append(f"remove {stale}")
            if not check:
                target.unlink()
    if not check:
        PACKAGE_LIST.write_text("\n".join(sorted(current)) + "\n")
    return changes


def build_world_tables(check):
    command = [sys.executable, str(WORLD_SOURCE / "tools/build_world.py")] + (["--check"] if check else [])
    result = subprocess.run(command)
    if result.returncode not in (0, 1) or (result.returncode == 1 and not check):
        raise SystemExit("world/tools/build_world.py failed")
    return result.returncode == 1


def engine_table_hashes():
    hashes = {}
    for name in ENGINE_MAP_TABLES:
        path = ASSETS / "engine/data_tables" / name
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
    return hashes


def install_map(key, studio):
    project = HERE / "maps" / key
    manifest = yaml.safe_load((project / "project.yml").read_text()) or {}
    stem = manifest.get("id") or f"hh_{key}"
    world = yaml.safe_load((WORLD / "world.yml").read_text()) or {}
    if "maps" not in (world.get("idRanges") or {}) or manifest.get("world") != "hesper":
        raise SystemExit(f"{key}: the root's world.yml must declare idRanges.maps and the project world: hesper "
                         "(else oymap install would write engine tables through the assets_dev link)")
    built = OUTPUT / "O/build" if key == "cinder" else OUTPUT / "W/builds" / key
    LOCKS.mkdir(parents=True, exist_ok=True)
    with open(LOCKS / f"{stem}.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        def compile_map():
            subprocess.run([studio, "validate", project, "--assets", ROOT], check=True)
            subprocess.run([HERE / "tools/slot.sh", "8", studio, "build", project, "--assets", ROOT, "--out", built],
                           check=True)

        if key in ("cinder", "kreegfall", "vharakesh"):
            subprocess.run([sys.executable, project / "gen.py"], check=True)
            subprocess.run([studio, "fmt", project], check=True)
        compile_map()
        if key in ("kreegfall", "vharakesh"):
            # Lane K9 (and V-O): the casks' Lua names their decorations' cogs, which the first build writes to ids.lock.yml.
            wiring = project / "sketch.yml"
            previous = wiring.read_bytes()
            subprocess.run([sys.executable, project / "gen.py"], check=True)
            subprocess.run([studio, "fmt", project], check=True)
            if wiring.read_bytes() != previous:
                compile_map()
        if key == "cinder":
            # Spawn locations use the Studio export's ground heights. A changed heightfield needs new event wiring.
            wiring = project / "sketch.yml"
            previous = wiring.read_bytes()
            subprocess.run([sys.executable, project / "tools/heights.py", built / (stem + ".odm")], check=True)
            subprocess.run([sys.executable, project / "gen.py"], check=True)
            subprocess.run([studio, "fmt", project], check=True)
            if wiring.read_bytes() != previous:
                compile_map()
        before = engine_table_hashes()
        subprocess.run([studio, "install", project, "--root", ROOT, "--build", built], check=True)
        if key == "kreegfall":
            subprocess.run([HERE / "tools/slot.sh", "4", sys.executable, project / "tools/materials.py", "--assets", ROOT,
                            "--preview", OUTPUT / "K9/ground.png"], check=True)
        if key == "vharakesh":
            subprocess.run([HERE / "tools/slot.sh", "4", sys.executable, project / "tools/materials.py", "--assets", ROOT,
                            "--preview", OUTPUT / "V-O/ground.png"], check=True)
        if key == "cinder":
            subprocess.run([sys.executable, project / "tools/gen_playtests.py"], check=True)
            subprocess.run([HERE / "tools/slot.sh", "4", sys.executable, project / "tools/materials.py", "--assets", ROOT,
                            "--preview", OUTPUT / "O/ground.png"], check=True)
        changed = [name for name, digest in engine_table_hashes().items() if before[name] != digest]
        if changed:
            raise SystemExit(f"{key}: assets_dev/engine/data_tables changed during the install: {changed}. "
                             "Stop and tell the orchestrator (assets_dev must not carry Hesper rows).")
    print(f"installed {key} ({stem})")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", action="store_true", help="cook accepted Hesper models and ground items from assets_source")
    parser.add_argument("--maps", nargs="*", help="build and install these map projects (all that exist if none)")
    parser.add_argument("--check", action="store_true", help="say what would change; write nothing")
    args = parser.parse_args()
    if not args.check:
        WORLD.mkdir(parents=True, exist_ok=True)
    LOCKS.mkdir(parents=True, exist_ok=True)
    with (LOCKS / "package.lock").open("a") as package_lock:
        fcntl.flock(package_lock, fcntl.LOCK_SH if args.check else fcntl.LOCK_EX)
        tables_differ = build_world_tables(args.check)
        changes = engine_contributions(args.check) + ensure_links(args.check) + sync_package(args.check)
    for change in changes:
        print(("would " if args.check else "") + change)
    if args.check:
        sys.exit(1 if changes or tables_differ else 0)
    if args.models:
        # The targeted cook includes models under world_items and leaves all other packages alone.
        # The same lock protects model authors publishing a new source while this command is running.
        lock = REPO / "assets_source/.cook-cache/install.lock"
        lock.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([HERE / "tools/slot.sh", "8", "flock", lock, sys.executable, REPO / "tools/cook_models.py",
                        "--profile", "desktop", "--only", "worlds/hesper/*"], check=True)
    if args.maps is not None:
        keys = args.maps or MAP_KEYS
        unknown = [key for key in keys if key not in MAP_KEYS]
        if unknown:
            raise SystemExit(f"unknown map keys {unknown}; slice 1 has {MAP_KEYS}")
        studio = studio_binary()
        for key in keys:
            if (HERE / "maps" / key / "project.yml").exists():
                install_map(key, studio)
            else:
                print(f"skipped {key}: no maps/{key}/project.yml yet")
        # The outdoor maps' dungeon doors (build_world.py writes map_entrances.txt) follow their installed maps (lane MK).
        if any(key in ("cinder", "kreegfall", "vharakesh") for key in keys):
            with (LOCKS / "package.lock").open("a") as package_lock:
                fcntl.flock(package_lock, fcntl.LOCK_EX)
                build_world_tables(False)
                for change in sync_package(False):
                    print(change)
    print(f"root: {ROOT.relative_to(REPO)} ({len(package_files())} package files)")


if __name__ == "__main__":
    main()
