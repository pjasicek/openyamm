#!/usr/bin/env python3
"""Cook a content mod's art for both profiles: desktop where the game reads it, Android as an overlay beside it.

    tools/cook_mod.py <mod folder>             cook what changed (both profiles), then verify
    tools/cook_mod.py <mod folder> --verify    report missing, stale and half-cooked outputs; write nothing
    tools/cook_mod.py <mod folder> --force     cook everything again

<mod folder> holds the mod's mod.yml (mods/<id>/ of a mod repository). Inside it:

    assets/...                  the desktop profile, where the game reads it on every platform
    cooked/android/assets/...   the Android profile: the same relative paths, cooked textures only (.oytex). The game
                                on Android prefers a file here over its assets/ counterpart; desktop never reads it.

Beside mods/, in the mod's repository (git-ignored, never in the mod folder, which holds only what the game reads):

    .cook/<id>/                 receipts and the staged model sources

What is cooked (the game's own cook rules, ASSET_COOKING_PLAN.md):

- Models installed with `tools/install_model.py --mod <mod> <source.glb> ...`, which stages a copy of the source in
  .cook/<id>/models/<class>/models/ and cooks it: the cooked GLB in assets/models/, its textures in assets/models/textures/
  (desktop BC1/BC5/BC7) and cooked/android/assets/models/textures/ (Android ETC2/EAC), by the class rules of
  tools/cook/model_textures.yml. A changed source is cooked again by install_model.py; this tool cooks again what the
  staged copies need (a profile missing, the rules or the cooker changed). To drop a model, delete its GLB in
  assets/models/ and its staged copy in .cook/<id>/models/*/models/.
- Portrait face sets: <prefix>01.png ... <prefix>NN.png in assets/icons_x2/, at least 40 frames of one size numbered
  from 01 (tools/cook_ui_textures.py's rule for the game's portraits). One atlas each: assets/icons_x2/faces_<set>.oytex
  (BC7) with faces_<set>.yml listing its frames, and cooked/android/assets/icons_x2/faces_<set>.oytex (ASTC 4x4). The
  HUD draws a party member's face from the atlas; the frames stay in the folder as its sources, and `oymap mod zip`
  ships frame 01 (character creation and menus) with the atlas, as the game's release packs do.

- Loading pictures: each picture the mod's loading_pictures table names (devdocs/modding/MAPS.md "Loading pictures"),
  from assets/icons_x2/<picture>.png, as the game's own loading pages are cooked (tools/cook_ui_textures.py, kind
  page: no mips): assets/icons_x2/<picture>.oytex (BC7) and cooked/android/assets/icons_x2/<picture>.oytex (ASTC 4x4).
  The loading screen finds the cooked file first; the PNG stays as its source and the fallback.

What stays PNG, as in the game's own packs: item icons, paperdoll layers, single NPC pictures, terrain weight and shore
images, listing pictures. A GLB with embedded PNG textures still works everywhere (decoded to RGBA8, about four to
eight times the GPU memory of its cooked textures); `oymap mod check` notes it.

--verify (and the end of every cook) refuses: a desktop .oytex without its Android counterpart or the other way round
(a half cook: Android has no decoder for BC, desktop none for ETC2), a counterpart cooked from another source or for
another use, a texture a cooked GLB names that is missing, a face atlas older than its frames or a staged model
source newer than its cooked GLB, and any other file under cooked/. Exit status 1 with the list.

Needs python3 with NumPy, Pillow and PyYAML, and the core's model texture cooker built
(cmake --build build --target openyamm_model_texture_cook; --cooker names another).
"""
import argparse
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from cook_models import read_glb, texture_uses, sampler_uses_mips  # noqa: E402

DEFAULT_COOKER = ROOT / ("build/game/openyamm_model_texture_cook" + (".exe" if os.name == "nt" else ""))
RULES = ROOT / "tools/cook/model_textures.yml"
ANDROID = Path("cooked/android")
# The receipts and staged sources: <mod repository>/.cook/<id>/, beside the mods/ folder that holds the mod.
RECEIPTS = Path(".cook")
# Model classes of tools/cook/model_textures.yml a mod's model cooks with, by the staging folder's name (install_model.py
# --mod picks it from its options, as for a shipped model).
MODEL_CLASSES = {
    "creature": "worlds/*/models/*.glb",
    "engine": "engine/models/*.glb",
    "item": "engine/world_items/models/*.glb",
    "world_item": "worlds/*/world_items/models/*.glb",
    "decoration": "engine/models/mm*_deco_*.glb",
    "world_decoration": "worlds/*/models/mm*_deco_*.glb",
}
# Portrait face sets: tools/cook_ui_textures.py's rule and layout for the game's own portraits.
FACE_COLUMNS = 8
MIN_FACE_FRAMES = 40
FACE_CODECS = {"desktop": "bc7", "android": "astc_4x4"}
# Bump when the face atlas cook's output changes for the same frames.
FACE_REVISION = 1
# Loading pictures: tools/cook_ui_textures.py's loading pages (kind page, no mips), the same codecs.
PAGE_CODECS = FACE_CODECS
PAGE_REVISION = 1

# The .oytex header (engine/render/CookedTexture.cpp): fifteen little-endian u64 fields.
HEADER_BYTES = 120
MAGIC = 0x313030584554594F
VERSION = 3
SEMANTICS = {1: "linear", 2: "srgb", 3: "normal"}
DESKTOP_CODECS = {1: "bc7", 2: "bc4", 3: "bc5", 7: "bc1"}
ANDROID_CODECS = {4: "etc2_rgba", 5: "eac_r", 6: "eac_rg", 8: "etc2_rgb", 9: "astc_4x4"}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def header(path):
    """The header fields a check needs, or a ValueError naming what is wrong."""
    data = path.read_bytes()[:HEADER_BYTES]
    if len(data) < HEADER_BYTES:
        raise ValueError("truncated")
    fields = struct.unpack("<15Q", data)
    if fields[0] != MAGIC:
        raise ValueError("not a cooked texture")
    if fields[1] != VERSION:
        raise ValueError(f"version {fields[1]}, not {VERSION}")
    return {"codec": fields[2], "semantic": SEMANTICS.get(fields[3], "?"), "cutoff": fields[4], "width": fields[5],
            "height": fields[6], "levels": fields[7], "source": fields[8]}


def write_atomically(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(data)
    temporary.chmod(0o644)
    os.replace(temporary, path)


def receipts_folder(folder, mod_id):
    return folder.parent.parent / RECEIPTS / mod_id


class Mod:
    def __init__(self, folder):
        self.folder = folder.resolve(strict=True)
        manifest = self.folder / "mod.yml"
        if not manifest.is_file():
            raise SystemExit(f"{self.folder}: not a content mod folder (no mod.yml)")
        data = yaml.safe_load(manifest.read_text()) or {}
        self.id = str(data.get("id", self.folder.name))
        self.assets = self.folder / "assets"
        self.android = self.folder / ANDROID / "assets"
        self.receipts = receipts_folder(self.folder, self.id)
        self.models = self.assets / "models"

    def relative(self, path):
        return path.relative_to(self.folder).as_posix()


# Models


def staged_models(mod):
    """{model file name: (class folder, staged source)} of the sources install_model.py --mod staged."""
    staged = {}
    for group in MODEL_CLASSES:
        for path in sorted((mod.receipts / "models" / group / "models").glob("*.glb")):
            if path.name in staged:
                raise SystemExit(f"{path.name} is staged twice ({staged[path.name][0]} and {group} in "
                                 f"{mod.receipts / 'models'}): "
                                 "remove the wrong one")
            staged[path.name] = (group, path)
    return staged


def stage_model(mod, source, name, group):
    """A copy of the source (and its <name>.cook.yml sidecar) as the model's cook input; other classes' copies of the
    same name go."""
    for other in MODEL_CLASSES:
        for stale in (mod.receipts / "models" / other / "models" / name, (mod.receipts / "models" / other / "models"
                                                                           / name).with_suffix(".cook.yml")):
            if other != group and stale.exists():
                stale.unlink()
    target = mod.receipts / "models" / group / "models" / name
    write_atomically(target, source.read_bytes())
    sidecar = source.with_suffix(".cook.yml")
    staged_sidecar = target.with_suffix(".cook.yml")
    if sidecar.is_file():
        write_atomically(staged_sidecar, sidecar.read_bytes())
    elif staged_sidecar.exists():
        staged_sidecar.unlink()


def require_cooker(cooker):
    """The cooker, needed only when something is to be cooked (a mod with nothing to cook needs no build)."""
    if not cooker.is_file():
        raise SystemExit(f"{cooker}: the texture cooker is not built (in the OpenYAMM checkout: cmake --build build "
                         "--target openyamm_model_texture_cook; --cooker names another)")
    return cooker.resolve()


def cook_models(mod, cooker, force):
    staged = staged_models(mod)
    groups = sorted({group for group, _ in staged.values()})
    if groups:
        cooker = require_cooker(cooker)
    for group in groups:
        for profile, output in (("desktop", mod.assets), ("android", mod.android)):
            command = [sys.executable, str(ROOT / "tools/cook_models.py"), "--profile", profile,
                       "--source", str(mod.receipts / "models" / group), "--output", str(output),
                       "--class", MODEL_CLASSES[group], "--only", "models/*.glb", "--cooker", str(cooker)]
            if force:
                command.append("--force")
            subprocess.run(command, check=True)
    prune_model_textures(mod)
    return len(staged)


def model_texture_uris(path):
    """(texture URI, semantic, alpha cutoff, mips) of every image a cooked GLB samples; None for an uncooked GLB (its
    PNGs embedded)."""
    document, _ = read_glb(path.read_bytes())
    if any("bufferView" in image for image in document.get("images", [])):
        return None
    uses = []
    for _, _, texture_index, semantic, cutoff, _ in texture_uses(document):
        texture = document["textures"][texture_index]
        uses.append((document["images"][texture["source"]]["uri"], semantic, cutoff,
                     sampler_uses_mips(document, texture)))
    return uses


def prune_model_textures(mod):
    """Textures no cooked GLB of the mod names any more (a re-cook changed their keys) leave both profiles."""
    used = set()
    for path in sorted(mod.models.glob("*.glb")):
        for uri, _, _, _ in model_texture_uris(path) or []:
            used.add(Path(uri).name)
    removed = 0
    for directory in (mod.models / "textures", mod.android / "models" / "textures"):
        for path in sorted(directory.glob("*.oytex")) if directory.is_dir() else []:
            if path.name not in used:
                path.unlink()
                removed += 1
    if removed:
        print(f"models: {removed} textures no model uses any more removed")


# Portrait face sets


def face_sets(mod):
    """{set: [frame paths, frame order]}: <prefix>01.png ... in assets/icons_x2/ with at least MIN_FACE_FRAMES frames
    of one size numbered from 01. The set is the prefix without a trailing '-' (the HUD's own lookup,
    GameplayHudCommon::loadCookedFaceSet)."""
    icons = mod.assets / "icons_x2"
    groups = {}
    for path in sorted(icons.glob("*.png")) if icons.is_dir() else []:
        match = re.fullmatch(r"(.*[a-z_-])(\d\d)", path.stem.lower())
        if match:
            groups.setdefault(match.group(1), {})[int(match.group(2))] = path
    sets = {}
    for prefix, frames in sorted(groups.items()):
        if len(frames) < MIN_FACE_FRAMES or sorted(frames) != list(range(1, len(frames) + 1)):
            continue
        ordered = [frames[index] for index in range(1, len(frames) + 1)]
        if len({Image.open(path).size for path in ordered}) == 1:
            sets[prefix.rstrip("-")] = ordered
    return sets


def released_face_sets(mod):
    """Face sets as a release ZIP holds them: the manifest and its first frame, none of the others."""
    icons = mod.assets / "icons_x2"
    released = set()
    for path in sorted(icons.glob("faces_*.yml")) if icons.is_dir() else []:
        frames = (yaml.safe_load(path.read_text()) or {}).get("frames") or []
        if frames and not any((icons / f"{frame}.png").is_file() for frame in frames[1:]):
            released.add(path.stem[6:])
    return released


def face_manifest(frames):
    width, height = Image.open(frames[0]).size
    return {"schema_version": 1, "frame_width": width, "frame_height": height, "columns": FACE_COLUMNS,
            "frames": [path.stem.lower() for path in frames]}


def manifest_text(manifest):
    return yaml.safe_dump(manifest, sort_keys=False, default_flow_style=None, width=120)


def frames_hash(frames):
    """tools/cook_ui_textures.py's combined hash: the cooked file records its first 16 hex digits."""
    digest = hashlib.sha256()
    for path in frames:
        digest.update(sha256_file(path).encode())
    return digest.hexdigest()


def face_outputs(mod, name):
    return {"desktop": mod.assets / "icons_x2" / f"faces_{name}.oytex",
            "android": mod.android / "icons_x2" / f"faces_{name}.oytex"}


def cook_faces(mod, cooker, force):
    receipts_path = mod.receipts / "faces.json"
    receipts = {} if force or not receipts_path.is_file() else json.loads(receipts_path.read_text())
    sets = face_sets(mod)
    pending, expected = [], set()
    for name, frames in sets.items():
        manifest = face_manifest(frames)
        source = frames_hash(frames)
        manifest_path = mod.assets / "icons_x2" / f"faces_{name}.yml"
        expected.add(manifest_path)
        if not manifest_path.is_file() or manifest_path.read_text() != manifest_text(manifest):
            write_atomically(manifest_path, manifest_text(manifest).encode())
        for profile, output in face_outputs(mod, name).items():
            expected.add(output)
            key = mod.relative(output)
            settings = {"codec": FACE_CODECS[profile], "revision": FACE_REVISION, "frames": manifest["frames"]}
            receipt = receipts.get(key)
            if receipt and output.is_file() and receipt["settings"] == settings and receipt["source"] == source \
                    and receipt["output"] == sha256_file(output):
                continue
            pending.append((key, output, profile, frames, settings, source))
    # Atlases and manifests of sets that are gone (or whose frames are no longer a set). A release's layout (the frames
    # after the first left out by `oymap mod zip`) is no set to cook, and its atlases stay.
    released = {name for name in released_face_sets(mod) if name not in sets}
    for directory in (mod.assets / "icons_x2", mod.android / "icons_x2"):
        for path in sorted(directory.glob("faces_*")) if directory.is_dir() else []:
            if path.suffix in (".oytex", ".yml") and path not in expected and path.stem[6:] not in released:
                path.unlink()
                receipts.pop(mod.relative(path), None)
                print(f"faces: removed {mod.relative(path)} (no face set of that name)")
    if pending:
        cooker = require_cooker(cooker)
        with tempfile.TemporaryDirectory(prefix="cook-mod-faces-") as scratch:
            lines = []
            for index, (_, output, profile, frames, _, source) in enumerate(pending):
                listing = Path(scratch) / f"{index}.frames"
                listing.write_text(f"columns\t{FACE_COLUMNS}\n" + "".join(f"{path}\n" for path in frames))
                output.parent.mkdir(parents=True, exist_ok=True)
                lines.append("\t".join((str(listing), str(output), FACE_CODECS[profile], "linear", "0", "0", "8192",
                                        "0", source[:16], "ui_atlas")) + "\n")
            jobs = Path(scratch) / "jobs.tsv"
            jobs.write_text("".join(lines))
            result = subprocess.run([str(cooker), str(jobs)], text=True, capture_output=True)
        sys.stderr.write(result.stderr)
        done = {Path(line.split("\t")[1]) for line in result.stdout.splitlines() if line.startswith("cooked\t")}
        for key, output, _, _, settings, source in pending:
            if output in done:
                output.chmod(0o644)
                receipts[key] = {"settings": settings, "source": source, "output": sha256_file(output)}
        if len(done) != len(pending):
            raise SystemExit(f"{len(pending) - len(done)} of {len(pending)} face atlases failed to cook")
    write_atomically(receipts_path, (json.dumps(receipts, indent=1, sort_keys=True) + "\n").encode())
    print(f"faces: {len(sets)} portrait sets, {len(pending)} atlases cooked")
    return len(sets)


# Loading pictures


def loading_pictures(mod):
    """{picture: source PNG} of the pictures the mod's loading_pictures table names that have their PNG in
    assets/icons_x2/ (a name without one is `oymap mod check`'s refusal, not this tool's)."""
    data = yaml.safe_load((mod.folder / "mod.yml").read_text()) or {}
    pictures = {}
    for entry in data.get("tables") or []:
        if not isinstance(entry, dict) or entry.get("table") != "loading_pictures" or not entry.get("append"):
            continue
        table = mod.folder / str(entry["append"])
        rows = yaml.safe_load(table.read_text()) if table.is_file() else []
        for row in rows if isinstance(rows, list) else []:
            name = str(row.get("picture", "")).strip().lower() if isinstance(row, dict) else ""
            source = mod.assets / "icons_x2" / f"{name}.png"
            if name and "/" not in name and source.is_file():
                pictures[name] = source
    return pictures


def page_outputs(mod, name):
    return {"desktop": mod.assets / "icons_x2" / f"{name}.oytex",
            "android": mod.android / "icons_x2" / f"{name}.oytex"}


def cook_pages(mod, cooker, force):
    receipts_path = mod.receipts / "pages.json"
    receipts = {} if force or not receipts_path.is_file() else json.loads(receipts_path.read_text())
    pictures = loading_pictures(mod)
    pending, expected = [], set()
    for name, source_path in pictures.items():
        source = frames_hash([source_path])
        for profile, output in page_outputs(mod, name).items():
            key = mod.relative(output)
            expected.add(key)
            settings = {"codec": PAGE_CODECS[profile], "revision": PAGE_REVISION}
            receipt = receipts.get(key)
            if receipt and output.is_file() and receipt["settings"] == settings and receipt["source"] == source \
                    and receipt["output"] == sha256_file(output):
                continue
            pending.append((key, output, profile, source_path, settings, source))
    # The cooked pages of pictures the table no longer names (this tool's receipts say which files it wrote).
    for key in sorted(set(receipts) - expected):
        path = mod.folder / key
        if path.is_file():
            path.unlink()
            print(f"pages: removed {key} (no loading picture of that name)")
        receipts.pop(key)
    if pending:
        cooker = require_cooker(cooker)
        with tempfile.TemporaryDirectory(prefix="cook-mod-pages-") as scratch:
            lines = []
            for _, output, profile, source_path, _, source in pending:
                output.parent.mkdir(parents=True, exist_ok=True)
                lines.append("\t".join((str(source_path), str(output), PAGE_CODECS[profile], "linear", "0", "0",
                                        "8192", "0", source[:16], "ui")) + "\n")
            jobs = Path(scratch) / "jobs.tsv"
            jobs.write_text("".join(lines))
            result = subprocess.run([str(cooker), str(jobs)], text=True, capture_output=True)
        sys.stderr.write(result.stderr)
        done = {Path(line.split("\t")[1]) for line in result.stdout.splitlines() if line.startswith("cooked\t")}
        for key, output, _, _, settings, source in pending:
            if output in done:
                output.chmod(0o644)
                receipts[key] = {"settings": settings, "source": source, "output": sha256_file(output)}
        if len(done) != len(pending):
            raise SystemExit(f"{len(pending) - len(done)} of {len(pending)} loading pictures failed to cook")
    write_atomically(receipts_path, (json.dumps(receipts, indent=1, sort_keys=True) + "\n").encode())
    print(f"pages: {len(pictures)} loading pictures, {len(pending)} pages cooked")
    return len(pictures)


# Verification


def verify(mod):
    """Problems (refusals) and notes, as lists of lines."""
    problems, notes = [], []
    desktop = {path.relative_to(mod.assets).as_posix(): path for path in sorted(mod.assets.rglob("*.oytex"))} \
        if mod.assets.is_dir() else {}
    android_root = mod.folder / ANDROID
    android = {}
    for path in sorted((mod.folder / "cooked").rglob("*")) if (mod.folder / "cooked").is_dir() else []:
        if not path.is_file():
            continue
        relative = mod.relative(path)
        if not relative.startswith(f"{ANDROID.as_posix()}/assets/") or path.suffix != ".oytex":
            problems.append(f"{relative}: cooked/ holds only cooked/android/assets/**.oytex (the Android overlay)")
            continue
        android[path.relative_to(mod.android).as_posix()] = path

    headers = {}
    for profile, files, codecs in (("desktop", desktop, DESKTOP_CODECS), ("android", android, ANDROID_CODECS)):
        for relative, path in files.items():
            try:
                fields = header(path)
            except ValueError as error:
                problems.append(f"{mod.relative(path)}: {error}")
                continue
            if fields["codec"] not in codecs:
                other = "android" if profile == "desktop" else "desktop"
                problems.append(f"{mod.relative(path)}: cooked for the {other} profile, found in the {profile} "
                                "profile's place")
                continue
            headers[(profile, relative)] = fields
    for relative in sorted(set(desktop) | set(android)):
        if relative not in android:
            problems.append(f"assets/{relative}: no Android counterpart in {ANDROID.as_posix()}/assets/ "
                            "(a half cook: Android cannot sample desktop BC textures)")
        elif relative not in desktop:
            problems.append(f"{ANDROID.as_posix()}/assets/{relative}: no desktop counterpart in assets/ "
                            "(a half cook)")
        else:
            first, second = headers.get(("desktop", relative)), headers.get(("android", relative))
            if first and second and (first["source"], first["semantic"], first["cutoff"], first["levels"] > 1) != \
                    (second["source"], second["semantic"], second["cutoff"], second["levels"] > 1):
                problems.append(f"assets/{relative}: its Android counterpart was cooked from another source or for "
                                "another use (stale: cook again)")

    staged = staged_models(mod)
    for path in sorted(mod.models.glob("*.glb")) if mod.models.is_dir() else []:
        uses = model_texture_uris(path)
        if uses is None:
            document, binary = read_glb(path.read_bytes())
            notes.append(png_note(mod, path, document, binary))
            continue
        for uri, semantic, cutoff, mips in uses:
            relative = (Path("models") / uri).as_posix()
            if relative not in desktop:
                problems.append(f"{mod.relative(path)}: its texture {uri} is missing")
                continue
            fields = headers.get(("desktop", relative))
            if fields and (fields["semantic"], fields["cutoff"], fields["levels"] > 1) != (semantic, cutoff, mips):
                problems.append(f"{mod.relative(path)}: {uri} was cooked for another use (stale: cook again)")
        cooked = read_glb(path.read_bytes())[0].get("asset", {}).get("extras", {}).get("openyamm_cooked", {})
        if path.name in staged and sha256_file(staged[path.name][1]) != cooked.get("source_sha256"):
            problems.append(f"{mod.relative(path)}: its staged source changed after the cook (stale: cook again)")

    sets = face_sets(mod)
    for name, frames in sets.items():
        outputs = face_outputs(mod, name)
        manifest_path = mod.assets / "icons_x2" / f"faces_{name}.yml"
        if not outputs["desktop"].is_file() or not manifest_path.is_file():
            notes.append(face_note(mod, name, frames))
            continue
        if yaml.safe_load(manifest_path.read_text()) != face_manifest(frames):
            problems.append(f"{mod.relative(manifest_path)}: does not list the frames (stale: cook again)")
        source = int(frames_hash(frames)[:16], 16)
        for profile, output in outputs.items():
            fields = headers.get((profile, output.relative_to(mod.assets if profile == "desktop" else mod.android)
                                  .as_posix()))
            if fields and fields["source"] != source:
                problems.append(f"{mod.relative(output)}: older than its frames (stale: cook again)")

    for name, source_path in loading_pictures(mod).items():
        outputs = page_outputs(mod, name)
        if not outputs["desktop"].is_file():
            width, height = Image.open(source_path).size
            notes.append(f"assets/icons_x2/{name}.png: a loading picture of {width}x{height} without its cooked page "
                         f"(it loads as RGBA8, {width * height * 4 / 2**20:.1f} MiB); cook it: tools/cook_mod.py "
                         f"{mod.folder}")
            continue
        source = int(frames_hash([source_path])[:16], 16)
        for profile, output in outputs.items():
            fields = headers.get((profile, output.relative_to(mod.assets if profile == "desktop" else mod.android)
                                  .as_posix()))
            if fields and fields["source"] != source:
                problems.append(f"{mod.relative(output)}: older than its picture (stale: cook again)")
    return problems, notes


def png_note(mod, path, document, binary):
    """A GLB with embedded PNG textures: what it costs uncooked."""
    texels, count = 0, 0
    for image in document.get("images", []):
        if "bufferView" not in image:
            continue
        view = document["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        try:
            width, height = Image.open(io.BytesIO(binary[start:start + view["byteLength"]])).size
        except OSError:
            continue
        texels += width * height
        count += 1
    memory = texels * 4 * 4 / 3
    return (f"{mod.relative(path)}: {count} PNG textures in the GLB ({path.stat().st_size / 2**20:.1f} MiB), about "
            f"{memory / 2**20:.0f} MiB of GPU memory as RGBA8 with mips, a quarter to an eighth of that cooked; "
            f"cook it: tools/install_model.py --mod {mod.folder} <source.glb> (TEXTURES_AND_PROPS.md \"Cooking\")")


def face_note(mod, name, frames):
    width, height = Image.open(frames[0]).size
    return (f"assets/icons_x2/{frames[0].stem}.png ...: {len(frames)} portrait frames of {width}x{height} without a "
            f"face atlas (each loads as its own RGBA8 texture, {width * height * 4 / 1024:.0f} KiB); cook them: "
            f"tools/cook_mod.py {mod.folder}")


def report(problems, notes):
    for note in notes:
        print(f"note: {note}")
    for problem in problems:
        print(f"refused: {problem}", file=sys.stderr)
    print(f"cook check: {len(problems)} problems, {len(notes)} notes")
    return 1 if problems else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mod", type=Path, help="the mod's folder (with mod.yml)")
    parser.add_argument("--verify", action="store_true", help="report problems; write nothing")
    parser.add_argument("--force", action="store_true", help="ignore the receipts and cook everything again")
    parser.add_argument("--cooker", type=Path, default=DEFAULT_COOKER,
                        help="the model texture cooker (default the core's build/game/openyamm_model_texture_cook)")
    args = parser.parse_args()
    mod = Mod(args.mod)
    if args.verify:
        return report(*verify(mod))
    cooker = args.cooker
    with locked(mod):
        models = cook_models(mod, cooker, args.force)
        faces = cook_faces(mod, cooker, args.force)
        pages = cook_pages(mod, cooker, args.force)
        print(f"cooked {mod.id}: {models} staged models, {faces} portrait sets, {pages} loading pictures, desktop in "
              f"assets/, Android in {ANDROID.as_posix()}/assets/")
        return report(*verify(mod))


class locked:
    """One cook of a mod folder at a time (install_model.py --mod takes the same lock); the lock is on the folder
    itself, so nothing is written into the mod for it."""

    def __init__(self, mod):
        self.folder = mod.folder

    def __enter__(self):
        self.handle = os.open(self.folder, os.O_RDONLY)
        fcntl.flock(self.handle, fcntl.LOCK_EX)
        return self

    def __exit__(self, *_):
        os.close(self.handle)


def install_model(folder, source, name, group, cooker):
    """tools/install_model.py --mod: stage the source as the model's cook input and cook the mod's models for both
    profiles (an unchanged model is skipped by its receipts)."""
    mod = Mod(folder)
    if group not in MODEL_CLASSES:
        raise SystemExit(f"unknown model class {group}")
    with locked(mod):
        stage_model(mod, source, name, group)
        cook_models(mod, cooker, False)
        problems, notes = verify(mod)
    # The model is in; what else of the mod is not cooked yet (another model installed before both profiles were) is
    # reported, and refused by `oymap mod check`, not here.
    report(problems, notes)
    print(f"cooked: {mod.models / name}")
    print(f"binding path: assets/models/{name}")


if __name__ == "__main__":
    sys.exit(main())
