#!/usr/bin/env python3
"""Install an accepted 3D model (creature, attachment, decoration or prop) as a source, and its runtime copy.

The accepted GLB goes to assets_source/<scope>/models/<name>.glb, the authoritative source (scope: worlds/<world> or
engine; --world-items uses engine/world_items, and with --world <world> a world's own ground items in
worlds/<world>/world_items, such as MM9's). Decoration models of the MM6-MM8 worlds (<world>_deco_*.glb) are engine
content and need --engine; MM9's (mm9_deco_*.glb) are MM9 world content and need --world mm9 (only MM9 binds them,
and MM9 ships as its own package). --view-model installs the first-person view model (arms, forelegs, weapon and
shield templates) to assets_source/engine/view_model/<name>.glb; its <name>.textkeys.json stays beside the runtime copy
in assets_dev, which the game reads. A model matching COOKED_MODELS (decorations since 2026-10-12) is then cooked into
assets_dev (tools/cook_models.py --only <path>). Any other model, until the switch to cooked models
(ASSET_COOKING_PLAN.md section 12), gets an uncooked runtime copy at the same relative path in assets_dev, with
hidden back faces culled (tools/model_backface_split.py).

    tools/install_model.py <accepted.glb> [--world mm6 | --engine | --world-items [--world mm9] | --view-model]
                           [--name <file name>] [--root <asset root>]

--root puts the runtime copy into another asset root (a world kept out of assets_dev while it is built, such as
output/hesper_hive/root for worlds/hesper); the source still goes to assets_source.

Install the unprocessed export: never copy a runtime copy back over a project export or a source.
Installs are serialised (an exclusive lock on assets_source/.cook-cache/install.lock): several sessions may install
at once, and concurrent cooks would race on the cook receipts.

Content mods (format 2, devdocs/modding): --mod cooks a source GLB kept in the mod author's own folder (never in
assets_source) into the mod's served assets, and writes nothing into assets_source or assets_dev:

    tools/install_model.py --mod <mod folder> <source.glb> [--world mm7 | --engine | --world-items [--world mm9]]
                           [--decoration] [--name <file name>]

The cooked GLB goes to <mod folder>/assets/models/<name>.glb (a binding names it assets/models/<name>.glb) and every
texture it uses to <mod folder>/assets/models/textures/, also those the game ships: a mod's model reads its textures
only from its own folder. The other options choose the cook class of tools/cook/model_textures.yml, as for a shipped
model: by default (or --world) a creature or attachment; --engine a shared engine model; --world-items a ground item;
--decoration a decoration (the engine's, or with --world a world's own), which must also pass check_winding.py (0
inverted closed parts). The cook runs the same geometry passes (hidden back faces culled unless the source's
<name>.cook.yml sidecar says back_faces: keep). The source and its sidecar are copied (never changed) into the mod
repository's git-ignored .cook/<id>/models/<class>/models/ (beside mods/, outside the mod folder), where
tools/cook_mod.py finds them again, and the mod's models are cooked
for both profiles (tools/cook_mod.py install_model): the desktop textures beside the GLB, the Android ones (ETC2/EAC)
in <mod folder>/cooked/android/assets/models/textures/. Afterwards the mod's cook is verified (every texture a GLB
names present in both profiles, no half cook), and textures none of its models uses any more are removed.
"""
import argparse
import fcntl
import fnmatch
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
# Models whose runtime copy is cooked: every model since the switch (2026-10-14). Each install cooks its model for
# desktop; Android cooks only on demand (tools/cook_android.sh).
COOKED_MODELS = ("*",)
CHECK_WINDING = ROOT / "level_generation/decorations/mm8_3d/animated/scripts/check_winding.py"


def copy_atomically(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, prefix=target.name + ".", suffix=".tmp",
                                     delete=False) as handle:
        temporary = Path(handle.name)
    try:
        shutil.copyfile(source, temporary)
        temporary.chmod(0o644)
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("model", type=Path, help="the accepted, unprocessed GLB (usually the project's export)")
    parser.add_argument("--world", help="world package (default mm6); with --world-items, that world's own ground items")
    parser.add_argument("--engine", action="store_true", help="the engine package (shared models such as satchels)")
    parser.add_argument("--world-items", action="store_true",
                        help="ground items: the engine's isolated WIP (excluded from releases), or --world's own")
    parser.add_argument("--view-model", action="store_true",
                        help="the engine's first-person view model (engine/view_model: arms, weapon templates)")
    parser.add_argument("--name", help="installed file name (default: the model's file name)")
    parser.add_argument("--root", type=Path, help="asset root for the runtime copy (default assets_dev)")
    parser.add_argument("--cooker", type=Path,
                        help="the model texture cooker to cook with (tools/cook_models.py --cooker; default its own, "
                             "build/game/openyamm_model_texture_cook); Kore's lanes pass output/kore/bin's")
    parser.add_argument("--mod", type=Path,
                        help="a content mod's folder (with mod.yml): cook into <mod>/assets/models/ instead")
    parser.add_argument("--decoration", action="store_true",
                        help="--mod: a decoration (check_winding gate and the decorations' cook class)")
    args = parser.parse_args()
    if args.engine and (args.world or args.world_items):
        raise SystemExit("--engine excludes --world and --world-items")
    if args.view_model and (args.engine or args.world or args.world_items):
        raise SystemExit("--view-model excludes --engine, --world and --world-items")
    if args.mod and (args.view_model or args.root):
        raise SystemExit("--mod excludes --view-model and --root")
    if args.decoration and (not args.mod or args.world_items):
        raise SystemExit("--decoration needs --mod and excludes --world-items")
    model = args.model.resolve(strict=True)
    if model.suffix.lower() != ".glb":
        raise SystemExit(f"{model}: not a .glb")
    name = args.name or model.name
    if Path(name).name != name or Path(name).suffix.lower() != ".glb":
        raise SystemExit("--name must be a GLB filename, without directories")
    if args.mod:
        return install_mod_model(model, name, args)
    if fnmatch.fnmatch(name, "mm9_deco_*.glb"):
        if args.engine or args.world != "mm9" or args.world_items:
            raise SystemExit(f"{name}: MM9's decoration models are MM9 world content (only MM9 binds them); "
                             "use --world mm9")
    elif fnmatch.fnmatch(name, "mm*_deco_*.glb") and not args.engine:
        raise SystemExit(f"{name}: decoration models are engine content (any world binds them); use --engine")
    if args.view_model:
        relative = Path("engine/view_model") / name
    else:
        if args.world_items:
            scope_path = f"worlds/{args.world}/world_items" if args.world else "engine/world_items"
        else:
            scope_path = "engine" if args.engine else f"worlds/{args.world or 'mm6'}"
        relative = Path(scope_path) / "models" / name
    source = ROOT / "assets_source" / relative
    output_root = args.root.resolve() if args.root else None
    if output_root and output_root == (ROOT / "assets_dev").resolve():
        output_root = None
    runtime = (output_root or ROOT / "assets_dev") / relative
    if model in (source, runtime):
        raise SystemExit("Install from the project's export, not from an installed copy")
    lock_path = ROOT / "assets_source" / ".cook-cache" / "install.lock"
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return install(model, source, runtime, relative, output_root, args.cooker)


def install(model, source, runtime, relative, output_root=None, cooker=None):
    copy_atomically(model, source)
    print(f"source: {source.relative_to(ROOT)}")
    if any(fnmatch.fnmatch(relative.as_posix(), pattern) for pattern in COOKED_MODELS):
        output = ["--output", str(output_root)] if output_root else []
        output += ["--cooker", str(cooker.resolve(strict=True))] if cooker else []
        subprocess.run([sys.executable, str(ROOT / "tools/cook_models.py"), "--profile", "desktop", *output, "--only",
                        relative.as_posix()], check=True)
        return 0
    copy_atomically(source, runtime)
    subprocess.run([sys.executable, str(ROOT / "tools/model_backface_split.py"), str(runtime)], check=True)
    print(f"runtime copy (uncooked): {runtime if output_root else runtime.relative_to(ROOT)}")
    return 0


def mod_cook_class(args):
    """The model class (tools/cook_mod.py MODEL_CLASSES, each a class of tools/cook/model_textures.yml) that a mod's
    model cooks with: the class a shipped model installed with the same options gets."""
    if args.decoration:
        return "world_decoration" if args.world else "decoration"
    if args.world_items:
        return "world_item" if args.world else "item"
    if args.engine:
        return "engine"
    return "creature"


def install_mod_model(model, name, args):
    mod = args.mod.resolve(strict=True)
    if not (mod / "mod.yml").is_file():
        raise SystemExit(f"{mod}: not a content mod folder (no mod.yml)")
    for package_root in ("assets_source", "assets_dev"):
        if mod.is_relative_to((ROOT / package_root).resolve()):
            raise SystemExit(f"{mod}: a mod folder never lies in {package_root}")
    models = mod / "assets" / "models"
    if model.is_relative_to((ROOT / "assets_dev").resolve()) or model.is_relative_to(models) \
            or model.is_relative_to(mod.parent.parent / ".cook"):
        raise SystemExit("Install from the mod's source folder, not from an installed, cooked or staged copy")
    if args.decoration:
        result = subprocess.run([sys.executable, str(CHECK_WINDING), str(model)])
        if result.returncode != 0:
            raise SystemExit(f"{model.name}: inverted closed parts (check_winding.py); fix the source first")
    import cook_mod

    cook_mod.install_model(mod, model, name, mod_cook_class(args), args.cooker or cook_mod.DEFAULT_COOKER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
