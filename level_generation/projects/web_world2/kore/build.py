#!/usr/bin/env python3
"""Build the Kore world package and Kore's engine rows (lane W; PLAN.md rules 9 to 11, W_INVENTORY.md sections A-C).

    python3 build.py                  world tables (world/tools/build_world.py), the package copy, Kore's engine rows
    python3 build.py --check          say what would change; write nothing (exit 1 on a difference)
    python3 build.py --maps <key>...  also build and install these maps, each with its bake (the map lane runs this,
                                      holding output/kore/locks/<stem>.lock: PLAN.md rule 11)

Where it installs (PLAN.md rule 9). Until lane E's mount switch keeps Kore out of the default mounted worlds, the
package goes into the private root output/kore/root (TARGET = 'root'): there `engine`, `campaigns`, `languages`,
`_legacy` and every other world are real folders whose files are hard links of assets_dev's (no symbolic links: the
game lists no folder reached through one), renewed on every run; `worlds/kore` is the package, and the engine files
Kore adds rows to are its own files (written here from the current assets_dev file plus Kore's rows), so no Kore row
reaches assets_dev. Games run with --asset-root output/kore/root. When the switch
lands, TARGET becomes 'assets_dev': the package goes to assets_dev/worlds/kore and the same rows into assets_dev/engine,
each by a temporary file and a rename (its files are hard-linked into mirrors).

The source of truth stays here: world/ (world.yml, source/, events/common/kore_*.lua, behaviors/; the generated
tables), the baseline YAML it reads in place, lane T's deliveries (world/source/deliveries.yml), lane L's installs
(lanes/L/*/install.yml). The package sync tracks only the files it supplies (worlds/kore/.package_files); maps and
bakes are installed by `--maps`, models by tools/install_model.py --world kore (--root output/kore/root until the
switch), and neither is ever removed here.

`--maps <key>`: maps/<key>/project.yml is the Studio project (`id: <stem>`, `world: kore`). maps/<key>/steps.yml,
written by the map lane, lists its own commands for three phases, each a list of argument lists run from the
repository root with {root}, {build}, {oymap}, {game}, {stem}, {key}, {project} filled in:
    generate:       before the build (gen.py and the like)
    after_build:    after each build; when one of them changes a project file the map is built again (cogs that the
                    first build wrote to ids.lock.yml)
    after_install:  after `oymap install` (materials, the bake, the minimap; last the command that writes built.json)
A heavy step (a bake) takes its own slot through orchestrator/heavy_slot.sh. This script builds with
`heavy_slot.sh 8 oymap build`, checks the engine's map tables before and after the install, refuses a run that ends
without a fresh maps/<key>/built.json, and then rebuilds the world tables (the decks' entrances, built.json data).

Every phase runs in a stage, never in the root ({root} is the stage): output/kore/W/stage/<key>/root, made at the
start of the run from the root as it is then (every folder real, every file a hard link of the root's, but the map's
own files, which are real copies) with `assets_source` beside it as beside the root. The map's own files are those in
worlds/kore's maps/, events/maps/, terrain_materials/, terrain_decorations/ and icons_x2/ named <stem>, <stem>.* or
<stem>_*. Only when every phase has passed are the map's own files that the run wrote or removed moved into the root,
all within a moment (each linked beside its target first, then renamed over it): until then the root keeps the old
map with its old bake, so the map loads for everyone while it bakes (rule 11: map and bake installed together). What
else a run changed in its stage is listed and never installed; a write in place through a shared file is listed as
a warning (it reached the root). The stage is removed after a good run and kept after a failed one (until the next).
"""
import argparse
import fcntl
import filecmp
import hashlib
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import time

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
ASSETS = REPO / "assets_dev"
OUTPUT = REPO / "output/kore"
LOCKS = OUTPUT / "locks"
BIN = OUTPUT / "bin"
WORLD_SOURCE = HERE / "world"
# 'root' until lane E's mount switch lands (E_STATE.md), then 'assets_dev'.
TARGET = "root"
ROOT = OUTPUT / "root" if TARGET == "root" else ASSETS
WORLD = ROOT / "worlds/kore"
ENGINE = ROOT / "engine"
PACKAGE_LIST = WORLD / ".package_files"
HEAVY_SLOT = HERE / "orchestrator/heavy_slot.sh"
# Package parts that are authoring material, never mounted.
NOT_PACKAGED = {"source", "tools", "handoff", "__pycache__"}
# The engine tables an install could write for a world without its own map ids (it must never happen here).
ENGINE_MAP_TABLES = ["map_stats.txt", "bolster_maps.txt", "outdoor_travels.txt", "continent_settings.txt",
                     "map_navigation.txt"]
# S-7: Fleet Foot's spellbook pair and HUD frames are MM9's files, found only while MM9 is the world: Kore's copies.
FLEET_FOOT_ICONS = ["sba10a.png", "sba10b.png"] + [f"fleetfoot{n:02d}.png" for n in range(1, 9)]
# The Lantern's portrait: a copy of Hesper's (progression.md section 7), Kore's NPC 6101.
LANTERN_PORTRAIT = ("worlds/hesper/icons_x2/npc6001.png", "icons_x2/npc6101.png")
AUDIO_INSTALLS = "lanes/L/*/install.yml"
# The engine's own Lua (5.4.8), compiled by tools/xeen/quest_stub.py: every packaged Lua file must parse with it before
# it is copied (a file that does not parse stops every game load).
LUA = REPO / "output/xeen_tools/lua"


def refuse_through_link(path):
    """In the private root nothing is written into assets_dev (PLAN.md rule 9): not through a linked folder, and not
    into a file the root shares with assets_dev by a hard link, which every writer here replaces by a rename and never
    opens for writing."""
    if TARGET == "root" and path.parent.resolve().is_relative_to(ASSETS.resolve()):
        raise SystemExit(f"{path} would be written into assets_dev through a linked folder of the root; "
                         "nothing written")


def write_atomically(path, content, check, changes, label=None):
    """Write a text file through a temporary file and a rename (assets_dev files share inodes with mirrors)."""
    if path.is_file() and not path.is_symlink() and path.read_text() == content:
        return
    changes.append(f"write {label or path.relative_to(REPO)}")
    if not check:
        refuse_through_link(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".kore.tmp")
        temporary.write_text(content)
        temporary.chmod(0o644)
        temporary.replace(path)


# ---------------------------------------------------------------------------------------------------------------------
# Kore's rows in engine files


def engine_files():
    """{engine-relative path: the file's content with Kore's rows}, each computed from assets_dev's current file."""
    files = {}
    engine = ASSETS / "engine"
    # The icon package policy: one line after the other worlds' (Kore's icons_x2: Fleet Foot, the Lantern, lane T's).
    lines = (engine / "icon_packages.txt").read_text().splitlines()
    if "worlds/kore x2" not in lines:
        lines.append("worlds/kore x2")
    files["icon_packages.txt"] = "\n".join(lines).rstrip() + "\n"
    # MAW (task 0.7): Kore in the worlds MAW plays in, its balance (derive.py's maw_balance.yml) and item bases.
    ruleset = (engine / "rulesets/maw/ruleset.yml").read_text().splitlines()
    for index, line in enumerate(ruleset):
        if line.startswith("worlds: [") and "kore" not in line:
            ruleset[index] = line.rstrip("]").rstrip() + ", kore]"
    files["rulesets/maw/ruleset.yml"] = "\n".join(ruleset) + "\n"
    files["rulesets/maw/worlds/kore/balance.yml"] = (HERE / "baseline/combat/maw_balance.yml").read_text()
    files["rulesets/maw/worlds/kore/item_bases.yml"] = (WORLD_SOURCE / "source/maw_item_bases.yml").read_text()
    deliveries = yaml.safe_load((WORLD_SOURCE / "source/deliveries.yml").read_text()) or {}
    rows = deliveries.get("engine_rows") or {}
    # Lane T's terrain library rows (10.10), in the format tools/terrain_materials.py prepare writes.
    library_rows = HERE / rows.get("terrain_library", "art/terrain/library_kore.yml")
    if library_rows.is_file():
        library_path = engine / "terrain_materials/library.yml"
        library = yaml.safe_load(library_path.read_text())
        library["materials"].update(yaml.safe_load(library_rows.read_text())["materials"])
        library["materials"] = dict(sorted(library["materials"].items()))
        header = "".join(line + "\n" for line in library_path.read_text().splitlines() if line.startswith("#"))
        files["terrain_materials/library.yml"] = header + yaml.safe_dump(library, sort_keys=False,
                                                                          default_flow_style=None, width=118)
    # Lane T's animated faces, after the stock rows (every stored frame-table index keeps its row).
    frame_rows = HERE / rows.get("texture_frames", "art/texture_frames_kore.txt")
    if frame_rows.is_file():
        kore_rows = [line for line in frame_rows.read_text().splitlines() if line and not line.startswith("#")]
        by_name = {row.split("\t")[0].lower(): row for row in kore_rows}
        table = (engine / "data_tables/texture_frame_data.txt").read_text().splitlines()
        present = {line.split("\t")[0].lower() for line in table}
        table = [by_name.get(line.split("\t")[0].lower(), line) for line in table]
        table += [row for row in kore_rows if row.split("\t")[0].lower() not in present]
        files["data_tables/texture_frame_data.txt"] = "\n".join(table) + "\n"
    # Projectile effects by Kore's object names (10.4) are no engine row since lane E's E-5 (17:30): build_world.py
    # writes them into the package's own effects/projectiles.yml.
    return files


def engine_copies():
    """{engine-relative path: source file} of the files Kore adds to the engine folder whole (deliveries.yml
    engine_folders: lane T's cooked terrain layers)."""
    deliveries = yaml.safe_load((WORLD_SOURCE / "source/deliveries.yml").read_text()) or {}
    copies = {}
    for row in deliveries.get("engine_folders") or []:
        source = HERE / row["from"]
        for path in sorted(source.rglob("*")) if source.is_dir() else []:
            if path.is_file():
                copies[(Path(row["to"]) / path.relative_to(source)).as_posix()] = path
    return copies


def engine_contributions(check):
    changes = []
    for relative, content in engine_files().items():
        write_atomically(ENGINE / relative, content, check, changes, f"engine/{relative} (Kore's rows)")
    for relative, source in engine_copies().items():
        target = ENGINE / relative
        if target.is_file() and not target.is_symlink() and filecmp.cmp(source, target, shallow=False):
            continue
        changes.append(f"copy engine/{relative}")
        if not check:
            refuse_through_link(target)
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(target.name + ".kore.tmp")
            shutil.copyfile(source, temporary)
            temporary.chmod(0o644)
            temporary.replace(target)
    return changes


def check_terrain_layers():
    """Every ground the package's terrain_materials/world.yml names has a library row (assets_dev's or Kore's) and its
    cooked layer (assets_dev's engine folder or lane T's delivery): the game refuses a map whose ground has none."""
    world = package_files().get(Path("terrain_materials/world.yml"))
    if world is None:
        return
    library = yaml.safe_load(engine_files().get("terrain_materials/library.yml")
                             or (ASSETS / "engine/terrain_materials/library.yml").read_text())["materials"]
    copies = engine_copies()
    missing = []
    for name, material in (yaml.safe_load(world.read_text()).get("materials") or {}).items():
        layer = material.get("library")
        if layer is None:
            continue
        row = library.get(layer)
        if row is None:
            missing.append(f"{name}: no library row {layer}")
            continue
        for field in ("albedo_height", "normal_ao_rough"):
            relative = f"terrain_materials/{row[field]}"
            if relative not in copies and not (ASSETS / "engine" / relative).is_file():
                missing.append(f"{name}: {layer}'s cooked {relative} is in neither assets_dev nor a delivery")
    if missing:
        raise SystemExit("terrain_materials/world.yml names grounds the root would lack:\n  " + "\n  ".join(missing))


# ---------------------------------------------------------------------------------------------------------------------
# The private root (TARGET 'root' only)
#
# Every folder of the root is a real folder and every file a hard link of its assets_dev file (PLAN.md rule 9). No
# symbolic links: PhysFS lists a folder only when lstat calls it a directory (physfs.c PHYSFS_enumerate), so a linked
# folder lists nothing. Until 2026-12-05 the root's engine folders were links: files read by name loaded, but every
# asset the game finds by listing a folder did not (the cooked HUD textures of engine/icons_x2, the menus' loadprog),
# so Kore-root games had no panel skin, title plates or Town Portal backdrop. A hard link shares its file with
# assets_dev and its mirrors: everything here writes by a temporary file and a rename, which replaces the root's entry
# and never the shared file. The root follows assets_dev only when this script runs (a file assets_dev replaced keeps
# its old inode here until then).

# Where a folder that replaces a symbolic link of the old layout is built before it is swapped in (same file system).
SWAP = OUTPUT / ".root_swap"


def mirror(path, source, keep, check, counts):
    """`path` in the root mirrors `source` in assets_dev (None: nothing, so everything under `path` goes): a real
    folder in which each file is a hard link of the assets_dev file, renewed when assets_dev replaced it (a new inode),
    and each folder is mirrored the same way. `keep` holds the paths Kore writes itself (its engine rows, lane T's
    cooked layers) and the folders on their way: left alone. What assets_dev no longer has goes."""
    if path.is_symlink():
        counts["folders replaced"].append(path.relative_to(OUTPUT).as_posix())
        if check:
            return
        staged = SWAP / path.relative_to(ROOT)
        if staged.exists() and staged.is_relative_to(SWAP):
            shutil.rmtree(staged)  # what an interrupted swap left
        staged.parent.mkdir(parents=True, exist_ok=True)
        mirror(staged, source, keep, False, {key: [] for key in counts})
        retired = path.with_name(path.name + ".kore.old")
        path.rename(retired)  # the link itself; a game listing the folder in this instant sees it missing
        staged.rename(path)
        retired.unlink()
        return
    if not path.exists():
        counts["folders made"].append(path.relative_to(OUTPUT).as_posix())
        if check:
            return
        path.mkdir(parents=True)
    sources = {entry.name: entry for entry in os.scandir(source)} if source is not None and source.is_dir() else {}
    for name, entry in sorted(sources.items()):
        target = path / name
        if target in keep["files"]:
            continue
        if entry.is_symlink():
            raise SystemExit(f"{entry.path} is a symbolic link in assets_dev; the root mirrors none")
        if entry.is_dir(follow_symlinks=False):
            if target.exists() and not target.is_dir():
                raise SystemExit(f"{target} is a file where assets_dev has a folder; move it by hand")
            mirror(target, Path(entry.path), keep, check, counts)
            continue
        try:
            current = os.lstat(target)
        except FileNotFoundError:
            current = None
        if current is not None and stat.S_ISREG(current.st_mode) \
                and current.st_ino == entry.stat(follow_symlinks=False).st_ino:
            continue
        if current is not None and stat.S_ISDIR(current.st_mode):
            raise SystemExit(f"{target} is a folder where assets_dev has a file; move it by hand")
        counts["hard links"].append(target.relative_to(OUTPUT).as_posix())
        if not check:
            temporary = target.with_name(name + ".kore.tmp")
            temporary.unlink(missing_ok=True)
            os.link(entry.path, temporary)
            temporary.replace(target)
    if not path.is_dir():
        return
    for entry in sorted(os.scandir(path), key=lambda entry: entry.name):
        stale = Path(entry.path)
        if entry.name in sources or stale in keep["files"] or stale in keep["folders"]:
            continue
        counts["removed"].append(stale.relative_to(OUTPUT).as_posix())
        if check:
            continue
        if entry.is_dir(follow_symlinks=False):
            mirror(stale, None, keep, False, counts)
            stale.rmdir()
        else:
            stale.unlink()


def ensure_root(check):
    changes = []
    if TARGET != "root":
        return changes
    kept = {ENGINE / relative for relative in set(engine_files()) | set(engine_copies())}
    keep = {"files": kept,
            "folders": {folder for path in kept for folder in path.parents if folder.is_relative_to(ENGINE)}}
    counts = {"folders replaced": [], "folders made": [], "hard links": [], "removed": []}
    for entry in sorted(ASSETS.iterdir()):
        if entry.is_dir() and entry.name != "worlds":
            mirror(ROOT / entry.name, entry, keep, check, counts)
    for world in sorted((ASSETS / "worlds").iterdir()):
        if world.is_dir() and world.name != "kore":
            mirror(ROOT / "worlds" / world.name, world, keep, check, counts)
    if not check and SWAP.is_dir() and not any(path.is_file() for path in SWAP.rglob("*")):
        shutil.rmtree(SWAP)  # only the empty folders of finished swaps are left
    for kind, paths in counts.items():
        if paths:
            shown = ", ".join(paths[:8]) + (f" and {len(paths) - 8} more" if len(paths) > 8 else "")
            changes.append(f"root: {len(paths)} {kind} ({shown})")
    # Bakes and some tools look for source textures beside the root (<root>/../assets_source); read by Python and
    # Blender, never by the game's file system, so a symbolic link serves.
    source_link = OUTPUT / "assets_source"
    if not (source_link.is_symlink() and Path(os.readlink(source_link)) == REPO / "assets_source"):
        changes.append(f"link {source_link.relative_to(OUTPUT)} -> assets_source")
        if not check:
            temporary = source_link.with_name("assets_source.kore.tmp")
            temporary.unlink(missing_ok=True)
            temporary.symlink_to(REPO / "assets_source", target_is_directory=True)
            temporary.replace(source_link)
    return changes


# ---------------------------------------------------------------------------------------------------------------------
# The package copy


def package_files():
    files = {}
    for path in sorted(WORLD_SOURCE.rglob("*")):
        relative = path.relative_to(WORLD_SOURCE)
        if path.is_dir() or relative.parts[0] in NOT_PACKAGED or "__pycache__" in relative.parts:
            continue
        if path.suffix in (".md", ".lock", ".tmp") or path.name.startswith("."):
            continue
        files[relative] = path
    deliveries = yaml.safe_load((WORLD_SOURCE / "source/deliveries.yml").read_text()) or {}
    for row in deliveries.get("folders") or []:
        source = HERE / row["from"]
        if not source.is_dir():
            if row.get("required"):
                raise SystemExit(f"missing delivery {source}")
            continue
        for path in sorted(source.rglob("*")):
            # A delivering lane's temporary or hidden files are never part of a delivery (lane O's race of 13:09).
            if path.is_file() and not path.name.startswith(".") and path.suffix != ".tmp":
                files[Path(row["to"]) / path.relative_to(source)] = path
    for row in deliveries.get("files") or []:
        source = HERE / row["from"]
        if source.is_file():
            files[Path(row["to"])] = source
        elif row.get("required"):
            raise SystemExit(f"missing delivery {source}")
    # The shared Lantern library (task 0.3): until lane E's S-5 a world's world_common.lua, loaded first.
    files[Path("events/common/world_common.lua")] = HERE.parent / "shared/web_guide.lua"
    # Task 0.7 (S-7): Fleet Foot's pictures, and the Lantern's portrait, unless lane T delivers its own.
    for name in FLEET_FOOT_ICONS:
        files.setdefault(Path("icons_x2") / name, ASSETS / "worlds/mm9/icons_x2" / name)
    files.setdefault(Path(LANTERN_PORTRAIT[1]), ASSETS / LANTERN_PORTRAIT[0])
    for manifest in sorted(HERE.glob(AUDIO_INSTALLS)):
        data = yaml.safe_load(manifest.read_text()) or {}
        for entry in data.get("sounds") or []:
            files[Path("audio/kore") / (entry["name"] + ".wav")] = manifest.parent / entry["file"]
        for entry in data.get("music") or []:
            name = Path("music") / (str(entry["track"]) + ".mp3")
            if name in files:
                raise SystemExit(f"{manifest}: duplicate Kore music track {entry['track']}")
            files[name] = manifest.parent / entry["file"]
    return files


def sync_package(check):
    """Copy world/ and the deliveries into worlds/kore; remove what an earlier copy put there and they no longer
    have."""
    changes = []
    files = package_files()
    previous = set(PACKAGE_LIST.read_text().split("\n")) - {""} if PACKAGE_LIST.exists() else set()
    for relative, source in files.items():
        target = WORLD / relative
        if not source.is_file():
            if source.is_relative_to(HERE / "art"):
                # A delivery file that vanished between the listing and the copy (lane T replacing it): the next
                # build takes the new one.
                print(f"warning: delivery file {relative} vanished while copying; skipped")
                continue
            raise SystemExit(f"package file {relative}: its source {source} is missing")
        if target.exists() and filecmp.cmp(source, target, shallow=False):
            continue
        changes.append(f"copy {relative}")
        if not check:
            refuse_through_link(target)
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(target.name + ".kore.tmp")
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
    if not check and previous != current:
        write_atomically(PACKAGE_LIST, "\n".join(sorted(current)) + "\n", False, [])
    return changes


def check_lua_parses():
    """Compile (loadfile, nothing runs) every Lua file the package would copy; refuse the build on the first that
    does not parse, before anything is copied."""
    if not LUA.is_file():
        raise SystemExit(f"{LUA.relative_to(REPO)} is missing: run tools/xeen/quest_stub.py once to compile the "
                         "engine's Lua, which checks that the package's Lua files parse")
    paths = [str(source) for relative, source in package_files().items() if relative.suffix == ".lua"]
    listing = ", ".join("'" + path.replace("\\", "\\\\").replace("'", "\\'") + "'" for path in paths)
    code = (f"for _, path in ipairs({{{listing}}}) do local ok, err = loadfile(path) "
            "if not ok then io.stderr:write(err, '\\n') os.exit(1) end end")
    result = subprocess.run([str(LUA), "-e", code])
    if result.returncode != 0:
        raise SystemExit("a package Lua file does not parse (above); nothing copied")
    return len(paths)


def build_world_tables(check):
    command = [sys.executable, str(WORLD_SOURCE / "tools/build_world.py"), "--root", str(ROOT)]
    result = subprocess.run(command + (["--check"] if check else []))
    if result.returncode not in (0, 1) or (result.returncode == 1 and not check):
        raise SystemExit("world/tools/build_world.py failed")
    return result.returncode == 1


# ---------------------------------------------------------------------------------------------------------------------
# Maps (PLAN.md rule 11)


STAGE = OUTPUT / "W/stage"
# The package folders a map's install, bake and finish write its own files in (oymap install, the indoor and deck
# bakes, lane O's materials and minimap).
MAP_FOLDERS = ("maps", "events/maps", "terrain_materials", "terrain_decorations", "icons_x2")


def map_own(relative, stem):
    """Whether a worlds/kore-relative path is one of the map's own files (what its run writes)."""
    name = relative.name
    return relative.parent.as_posix() in MAP_FOLDERS and (
        name == stem or name.startswith(stem + ".") or name.startswith(stem + "_"))


def world_relative(relative):
    """A root-relative path as worlds/kore-relative, or None outside the package."""
    return Path(*relative.parts[2:]) if relative.parts[:2] == ("worlds", "kore") and len(relative.parts) > 2 else None


def make_stage(key, stem):
    """The map's stage (module docstring): returns its root and {root-relative path: inode} of the files it shares
    with the root by a hard link, as made."""
    stage = STAGE / key
    if stage.exists():
        shutil.rmtree(stage)  # the last failed run's stage (a good run removes its own)
    stage_root = stage / "root"
    shared = {}
    for directory, folders, files in os.walk(ROOT):
        source = Path(directory)
        relative = source.relative_to(ROOT)
        for name in folders:
            if (source / name).is_symlink():
                raise SystemExit(f"{source / name} is a symbolic link; the stage mirrors none")
        (stage_root / relative).mkdir(parents=True, exist_ok=True)
        for name in files:
            path = source / name
            target = stage_root / relative / name
            inside = world_relative(relative / name)
            try:
                if inside is not None and map_own(inside, stem):
                    shutil.copy2(path, target)
                else:
                    os.link(path, target, follow_symlinks=False)
                    shared[relative / name] = os.lstat(target).st_ino
            except FileNotFoundError:
                continue  # replaced or removed while listed (another lane's temporary file)
    (stage / "assets_source").symlink_to(REPO / "assets_source", target_is_directory=True)
    return stage_root, shared


def stage_changes(stage_root, stem, shared, staged):
    """What the run did in its stage: the map's own files to install (new or changed) and to remove (gone), what else
    it replaced, added or removed (never installed), and the shared files written in place (they reached the root)."""
    install, remove, other, through = [], [], [], []
    seen = set()
    for directory, _, files in os.walk(stage_root):
        for name in files:
            path = Path(directory) / name
            relative = path.relative_to(stage_root)
            seen.add(relative)
            inside = world_relative(relative)
            if inside is not None and map_own(inside, stem):
                target = ROOT / relative
                if not target.is_file() or not filecmp.cmp(path, target, shallow=False):
                    install.append(relative)
                continue
            status = os.lstat(path)
            if shared.get(relative) != status.st_ino:
                other.append(f"{relative} (written)")
            elif status.st_mtime >= staged:
                through.append(relative.as_posix())
    other += [f"{relative} (removed)" for relative in shared if relative not in seen]
    for folder in MAP_FOLDERS:
        base = WORLD / folder
        for path in sorted(base.glob(stem + "*")) if base.is_dir() else []:
            relative = path.relative_to(ROOT)
            if path.is_file() and map_own(world_relative(relative), stem) and relative not in seen:
                remove.append(relative)
    return install, remove, other, through


def install_staged(stage_root, install, remove):
    """The map's own files from the stage into the root, together: each linked beside its target first (the stage's
    own copy: no data copied), then all renamed over their targets, then the removed ones unlinked."""
    moves = []
    for relative in install:
        target = ROOT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(target.name + ".kore.tmp")
        temporary.unlink(missing_ok=True)
        os.link(stage_root / relative, temporary)
        moves.append((temporary, target))
    for temporary, target in moves:
        temporary.replace(target)
    for relative in remove:
        (ROOT / relative).unlink(missing_ok=True)


def engine_table_hashes(stage_root=None):
    """The engine's map tables in assets_dev, in the root (whose files are hard links of assets_dev's: an install
    that replaced one by a rename changes only the root's) and in the stage."""
    hashes = {}
    for base in dict.fromkeys([ASSETS, ROOT] + ([stage_root] if stage_root else [])):
        for name in ENGINE_MAP_TABLES:
            path = base / "engine/data_tables" / name
            label = f"{base.relative_to(REPO) if base.is_relative_to(REPO) else base}/engine/data_tables/{name}"
            hashes[label] = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
    return hashes


def project_digest(project):
    digest = hashlib.sha256()
    for path in sorted(project.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.name != "built.json":
            digest.update(path.relative_to(project).as_posix().encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()


def install_map(key):
    project = HERE / "maps" / key
    manifest = yaml.safe_load((project / "project.yml").read_text()) or {}
    stem = manifest.get("id") or f"kr_{key}"
    world = yaml.safe_load((WORLD / "world.yml").read_text()) or {}
    if "maps" not in (world.get("idRanges") or {}) or manifest.get("world") != "kore":
        raise SystemExit(f"{key}: the package's world.yml must declare idRanges.maps and the project world: kore "
                         "(else oymap install would write engine tables)")
    oymap = BIN / "oymap"
    game = BIN / "openyamm"
    if not oymap.exists():
        raise SystemExit(f"no {oymap.relative_to(REPO)}: lane E has not published Studio yet (PLAN.md rule 6)")
    build = OUTPUT / "W/builds" / key
    base = stem.split(".")[0]
    steps = yaml.safe_load((project / "steps.yml").read_text()) if (project / "steps.yml").exists() else {}
    fill = {"build": str(build), "oymap": str(oymap), "game": str(game), "stem": base, "key": key,
            "project": str(project)}

    def run_phase(phase):
        for command in (steps or {}).get(phase) or []:
            subprocess.run([str(part).format(**fill) for part in command], check=True, cwd=REPO)

    def compile_map():
        subprocess.run([oymap, "fmt", project], check=True)
        subprocess.run([oymap, "validate", project, "--assets", fill["root"]], check=True)
        subprocess.run([HEAVY_SLOT, "8", oymap, "build", project, "--assets", fill["root"], "--out", build], check=True)

    lock_path = LOCKS / f"{base}.lock"
    LOCKS.mkdir(parents=True, exist_ok=True)
    with open(lock_path, "a") as lock:
        # The map lane holds this lock around the whole call (rule 11: `flock <lock> python3 build.py --maps <key>`).
        # Only that lane works on the map, so a held lock is its own; a free one is taken here for the run.
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"{lock_path.name} is held by the map lane's call; going on under it")
        started = time.time()
        with (LOCKS / "package.lock").open("a") as package_lock:
            fcntl.flock(package_lock, fcntl.LOCK_SH)  # the root as one build left it
            stage_root, shared = make_stage(key, base)
        staged = time.time()
        fill["root"] = str(stage_root)
        print(f"{key}: staged in {stage_root.relative_to(REPO)} ({len(shared)} shared files, "
              f"{time.time() - started:.0f} s)")
        run_phase("generate")
        compile_map()
        for _ in range(2):
            before = project_digest(project)
            run_phase("after_build")
            if project_digest(project) == before:
                break
            compile_map()
        before = engine_table_hashes(stage_root)
        subprocess.run([oymap, "install", project, "--root", stage_root, "--build", build], check=True)
        run_phase("after_install")
        changed = [name for name, digest in engine_table_hashes(stage_root).items() if before[name] != digest]
        if changed:
            raise SystemExit(f"{key}: the engine's map tables changed during the install: {changed}. Stop and "
                             "tell the orchestrator.")
        built = project / "built.json"
        if not built.exists() or built.stat().st_mtime < started:
            raise SystemExit(f"{key}: no fresh maps/{key}/built.json (steps.yml after_install must write it last)")
        install, remove, other, through = stage_changes(stage_root, base, shared, staged)
        for line in other:
            print(f"{key}: not installed, outside the map's own files: {line}")
        for line in through:
            print(f"WARNING {key}: written in place through a file the stage shares with the root (the root and "
                  f"perhaps assets_dev changed): {line}")
        install_staged(stage_root, install, remove)
        print(f"{key}: moved into the root: {', '.join(p.name for p in install) or 'nothing changed'}"
              + (f"; removed {', '.join(p.name for p in remove)}" if remove else ""))
    shutil.rmtree(STAGE / key)
    print(f"installed {key} ({stem}) into {ROOT.relative_to(REPO) if ROOT.is_relative_to(REPO) else ROOT}")


# ---------------------------------------------------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--maps", nargs="+", help="build and install these map projects (maps/<key>/project.yml)")
    parser.add_argument("--check", action="store_true", help="say what would change; write nothing")
    args = parser.parse_args()
    LOCKS.mkdir(parents=True, exist_ok=True)
    with (LOCKS / "package.lock").open("a") as package_lock:
        fcntl.flock(package_lock, fcntl.LOCK_SH if args.check else fcntl.LOCK_EX)
        tables_differ = build_world_tables(args.check)
        parsed = check_lua_parses()
        check_terrain_layers()
        changes = ensure_root(args.check) + engine_contributions(args.check) + sync_package(args.check)
    print(f"lua: {parsed} package files parse")
    for change in changes:
        print(("would " if args.check else "") + change)
    if args.check:
        sys.exit(1 if changes or tables_differ else 0)
    if args.maps:
        unknown = [key for key in args.maps if not (HERE / "maps" / key / "project.yml").exists()]
        if unknown:
            raise SystemExit(f"no map project for {unknown} (maps/<key>/project.yml)")
        for key in args.maps:
            install_map(key)
        with (LOCKS / "package.lock").open("a") as package_lock:
            fcntl.flock(package_lock, fcntl.LOCK_EX)
            build_world_tables(False)
            check_lua_parses()
            for change in sync_package(False):
                print(change)
    print(f"package: {WORLD.relative_to(REPO)} ({len(package_files())} package files)")


if __name__ == "__main__":
    main()
