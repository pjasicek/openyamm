"""Build the Starport Reach round trip into output/hesper_expedition/root."""
import argparse
import json
from pathlib import Path
import shutil
import struct
import subprocess

from PIL import ImageDraw
from reach_environment import prepare_environment, cook_hull_lights, reach_ground
import yaml


WORKSPACE = Path(__file__).resolve().parent
REPO = WORKSPACE.parents[2]
ASSETS = REPO / "assets_dev"
OUTPUT = REPO / "output/hesper_expedition"
ROOT = OUTPUT / "root"
WORLD = ROOT / "worlds/hesper"
ARCHIVE = REPO / "output/hesper_stage/assets_editor_dev/worlds/hesper"
PROJECTS = ["starport_reach", "starport_terminal"]


def import_art(relative):
    dest = WORLD / relative
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ARCHIVE / relative, dest)


def prepare():
    WORLD.mkdir(parents=True, exist_ok=True)
    for base, entries in [(ROOT, ["campaigns", "languages"]),
                          (ROOT / "worlds", ["mm6", "mm7", "mm8", "mm9", "xeen"])]:
        for name in entries:
            target = ASSETS / base.relative_to(ROOT) / name
            link = base / name
            if not link.exists():
                link.symlink_to(target, target_is_directory=True)
    shutil.copytree(WORKSPACE / "package", WORLD, dirs_exist_ok=True)
    for kind in ["actors", "decorations"]:
        bindings = yaml.safe_load((WORLD / f"models/{kind}.yml").read_text())
        for row in bindings[kind]:
            for part in [row, *row.get("attachments", [])]:
                model = Path(part["model"]).relative_to("worlds/hesper")
                import_art(model)
                with (WORLD / model).open("rb") as stream:
                    magic, version, _, length, chunk = struct.unpack("<4s4I", stream.read(20))
                    assert (magic, version, chunk) == (b"glTF", 2, 0x4e4f534a), model
                    gltf = json.loads(stream.read(length))
                for image in gltf.get("images", []):
                    if "uri" in image:
                        import_art(model.parent / image["uri"])

    for texture in ("hcbagside hcboard hcceiling hcconvey hccounter hcdoor hcfloor hcgirder "
                    "hcgrille hchazard hcmachine hcmachon hcpanel hctrim").split():
        import_art(f"textures_x4/{texture}.oytex")
    for track in [101, 102]:
        import_art(f"music/{track}.mp3")
    prepare_environment(REPO, ROOT, ARCHIVE)
    cook_hull_lights(REPO, ROOT)


def build_minimap():
    sketch = yaml.safe_load((WORKSPACE / "starport_reach/sketch.yml").read_text())
    image = reach_ground(REPO, ARCHIVE, WORLD, sketch)
    draw = ImageDraw.Draw(image)
    for thing in sketch["structures"]:
        x, y = (8*v for v in thing["at"])
        if thing["kind"] == "building":
            w, h = (8*v for v in thing["size"])
            draw.rectangle((x, y, x+w, y+h), fill="#b7a899", outline="#5a514c")
        elif thing["id"] == "thing:landed_ship":
            draw.polygon([(x-52,y),(x-22,y-9),(x+10,y-24),(x+32,y-23),(x+26,y-12),
                          (x+50,y-12),(x+50,y+12),(x+26,y+12),(x+32,y+23),(x+10,y+24),(x-22,y+9)],
                         fill="#647478",outline="#292c38")
        elif thing["kind"] == "chest":
            draw.rectangle((x-2,y-2,x+2,y+2), fill="#e4bc6e")
        elif thing["kind"] == "doorway":
            draw.ellipse((x-3, y-3, x+3, y+3), fill="#ffd585")
        else:
            draw.rectangle((x-1, y-1, x+1, y+1), fill="#847465")
    target = WORLD / "ui/maps/hex_reach.png"
    target.parent.mkdir(exist_ok=True)
    image.save(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studio", type=Path, default=REPO / "openyamm-studio/build-xeen/oymap")
    parser.add_argument("--playtest", action="store_true")
    args = parser.parse_args()
    prepare()
    for name in PROJECTS:
        project = WORKSPACE / name
        built = OUTPUT / name
        subprocess.run([args.studio, "validate", project, "--assets", ROOT], check=True)
        subprocess.run([REPO / "tools/heavy.sh", "8", args.studio, "build", project,
                        "--assets", ROOT, "--out", built], check=True)
        subprocess.run([args.studio, "install", project, "--root", ROOT, "--build", built], check=True)
    build_minimap()
    if args.playtest:
        run = OUTPUT / "playtest"
        run.mkdir(exist_ok=True)
        for name in PROJECTS:
            subprocess.run([REPO / "tools/heavy.sh", "6", REPO / "build/game/openyamm",
                            "--asset-root", ROOT, "--headless-run-scenario", WORKSPACE / name / "playtest.yml"],
                           cwd=run, check=True)
