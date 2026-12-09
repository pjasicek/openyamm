"""Writes the Arcane Missiles capture tours (input tours, so the world runs) into ../tours/<label>_<tour>.yml.

Each scene clears the monsters around the party, places its own targets (immobile, so the flights repeat), starts a
60 fps recording (`video start`: the game steps 1/60 s per frame however slowly it renders), casts Arcane Missiles at
Grandmaster (seven missiles) and stops the recording. extract_frames.py cuts frames and sheets from the videos.

Tours (run_captures.sh places the camera):
- outdoor_party: New Sorpigal's gate road at noon, camera facing +Y (+X is screen right).
  side: a golem ahead and to the right, so the flights cross the view; far: a golem 1700 units out; sky: a flying
  target high up, so the missiles cross the bright sky; curve: a goblin ahead-left dies to the first missile and the
  missiles already in flight turn onto a golem far to the right (the only curving flight this build has); night: the
  side scene at 23:00 (a dark backdrop).
- outdoor_solo: the same road in a MAW solo run (side, far).
- outdoor_cross: the same road, missiles fired across the view from point to point (tails seen from the side).
- indoor_party: a dark dungeon (side, far).

python3 -I write_tours.py <label>     (label: old or new; captures go to ../captures/<label>/<tour>/)
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
GOLEM = 279  # Gold Golem, 400 HP: survives a volley at skill 1
GOBLIN = 271  # Goblin, 13 HP: dies to the first missile at skill 10
GRIFFIN = 282  # Royal Griffin, flies

# Camera placements, shared with run_captures.sh: (x, y, z, yaw) with yaw facing +Y outdoors.
OUTDOOR = (-9728, -11319, 161)
INDOOR = None  # set from the scout, see run_captures.sh


def point(origin, ahead, side, up, facing):
    """A point ahead of / beside the camera: facing is the unit view direction (x, y) on the floor."""
    fx, fy = facing
    rx, ry = fy, -fx  # screen right
    x = origin[0] + fx * ahead + rx * side
    y = origin[1] + fy * ahead + ry * side
    return f"{round(x)} {round(y)} {round(origin[2] + up)}"


def scene(steps, folder, name, targets, skill=1, casts=3, seconds=1.4):
    """casts debug casts 0.3 s apart (a Grandmaster volley's interval; the console's cast sends one missile each), the
    first launching about 0.4 s after the recording starts."""
    steps.append({"console": "actor kill 60000"})
    steps.append({"wait": 0.6})
    for monster, where in targets:
        steps.append({"console": f"actor spawn {monster} 1 {where}"})
        steps.append({"console": "actor immobile last on"})
    steps.append({"wait": 1.2})
    steps.append({"console": f"video start {folder / (name + '.mp4')} 60"})
    for index in range(casts):
        if index:
            steps.append({"wait": 0.3})
        steps.append({"console": f"projectile cast 138 nearest {skill} 4"})
    steps.append({"wait": seconds})
    steps.append({"console": "video stop"})
    steps.append({"wait": 0.5})


def outdoor(folder, solo):
    origin, facing = OUTDOOR, (0.0, 1.0)
    steps = [{"wait": 4.0}, {"console": "time set 12:00"}, {"console": "render hud off"}, {"wait": 1.5}]
    at = lambda ahead, side=0, up=0: point(origin, ahead, side, up, facing)  # noqa: E731
    scene(steps, folder, "side", [(GOLEM, at(1100, 950))])
    scene(steps, folder, "far", [(GOLEM, at(1700, -150))])
    if not solo:
        scene(steps, folder, "sky", [(GRIFFIN, at(1300, -700, 700))])
        scene(steps, folder, "curve", [(GOBLIN, at(500, -250)), (GOLEM, at(1300, 700))], skill=10)
        steps.append({"console": "time set 23:00"})
        steps.append({"wait": 1.0})
        scene(steps, folder, "night", [(GOLEM, at(1000, 800))])
    return steps


def cross(folder):
    """Missiles fired across the view (event-sourced casts from point to point: one straight missile each, no
    homing), so the tail is seen from the side: close, mid, far against the sky, and a dive."""
    origin, facing = OUTDOOR, (0.0, 1.0)
    at = lambda ahead, side=0, up=0: point(origin, ahead, side, up, facing)  # noqa: E731
    steps = [{"wait": 4.0}, {"console": "time set 12:00"}, {"console": "render hud off"},
             {"console": "actor kill 60000"}, {"wait": 1.5}]
    for name, start, end in (("cross_close", at(450, -900, 110), at(450, 900, 110)),
                             ("cross_mid", at(1000, -1500, 220), at(1000, 1500, 260)),
                             ("cross_far", at(2200, -2600, 700), at(2200, 2600, 700)),
                             ("cross_dive", at(900, -1300, 700), at(1100, 1200, 0))):
        steps.append({"console": f"video start {folder / (name + '.mp4')} 60"})
        steps.append({"console": f"projectile spell 138 {start} {end} 1 4"})
        steps.append({"wait": 1.2})
        steps.append({"console": "video stop"})
        steps.append({"wait": 0.5})
    return steps


def indoor(folder, origin, facing):
    steps = [{"wait": 4.0}, {"console": "render hud off"}, {"wait": 1.5}]
    at = lambda ahead, side=0, up=0: point(origin, ahead, side, up, facing)  # noqa: E731
    scene(steps, folder, "side", [(GOLEM, at(650, 70))])
    scene(steps, folder, "far", [(GOLEM, at(900, -40))])
    return steps


def main():
    label = sys.argv[1]
    indoor_origin = tuple(float(value) for value in sys.argv[2:5]) if len(sys.argv) >= 5 else None
    indoor_facing = tuple(float(value) for value in sys.argv[5:7]) if len(sys.argv) >= 7 else None
    tours = {"outdoor_party": lambda folder: outdoor(folder, False),
             "outdoor_solo": lambda folder: outdoor(folder, True),
             "outdoor_cross": cross}
    if indoor_origin and indoor_facing:
        tours["indoor_party"] = lambda folder: indoor(folder, indoor_origin, indoor_facing)
    (HERE / "tours").mkdir(exist_ok=True)
    for name, build in tours.items():
        folder = HERE / "captures" / label / name
        folder.mkdir(parents=True, exist_ok=True)
        tour = {"output_dir": str(folder), "exit": True, "steps": build(folder)}
        path = HERE / "tours" / f"{label}_{name}.yml"
        path.write_text(yaml.safe_dump(tour, sort_keys=False, width=120))
        print("wrote", path)


if __name__ == "__main__":
    main()
