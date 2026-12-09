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
    args = parser.parse_args()
    if args.engine and (args.world or args.world_items):
        raise SystemExit("--engine excludes --world and --world-items")
    if args.view_model and (args.engine or args.world or args.world_items):
        raise SystemExit("--view-model excludes --engine, --world and --world-items")
    model = args.model.resolve(strict=True)
    if model.suffix.lower() != ".glb":
        raise SystemExit(f"{model}: not a .glb")
    name = args.name or model.name
    if fnmatch.fnmatch(name, "mm9_deco_*.glb"):
        if args.engine or args.world != "mm9" or args.world_items:
            raise SystemExit(f"{name}: MM9's decoration models are MM9 world content (only MM9 binds them); "
                             "use --world mm9")
    elif fnmatch.fnmatch(name, "mm*_deco_*.glb") and not args.engine:
        raise SystemExit(f"{name}: decoration models are engine content (any world binds them); use --engine")
    if Path(name).name != name or Path(name).suffix.lower() != ".glb":
        raise SystemExit("--name must be a GLB filename, without directories")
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


if __name__ == "__main__":
    sys.exit(main())
