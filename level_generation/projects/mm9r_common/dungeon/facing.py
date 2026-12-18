"""
Which way MM9's standing townspeople look. MM9 places many of them with rotation 0, so a whole town looked the same way
(pins 017 and 035 of 2026-12-17: 12 of Drangheim City's 24). Such a person now looks, the first that fits:

  1. at the nearest other standing townsperson within NEIGHBOUR_LT with a clear line between them;
  2. away from the nearest wall within WALL_LT;
  3. at an angle of their own, from the map's and the object's name (the same in every build).

Left as placed: whoever walks (wander, path), shopkeepers, the immobile (seated and posed people), the people of the
map's cinematics, anyone a converter has already turned, and those of overrides.yml `keep_facing: [object name, ...]`.
"""

from __future__ import annotations

import hashlib
import math
from collections import Counter

import numpy as np
import yaml

import review_root
from .source import SCALE, facing_degrees

NEIGHBOUR_LT = 512.0 / SCALE
WALL_LT = 200.0 / SCALE
EYE_LT = 100.0 / SCALE                  # over the feet: above tables and fences
SAME_FLOOR_LT = 96.0 / SCALE
WALL_RAYS = 24
WALKS = ("wander", "path", "path_random", "path_stops")


def units(degrees: float) -> int:
    return int(round(degrees % 360 / 360 * 2048)) % 2048


def wall_triangles(polygons: list) -> np.ndarray:
    return np.array([(p.points[0], p.points[k], p.points[k + 1]) for p in polygons
                     if p.role in ("static", "glass") and abs(p.normal[1]) < 0.7
                     and "skymarker" not in p.texture.lower() for k in range(1, len(p.points) - 1)]).reshape(-1, 3, 3)


def first_hit(tris: np.ndarray, start: np.ndarray, direction: np.ndarray, reach: float) -> float:
    """The distance along a ray (unit direction) to the first triangle, at most reach."""
    if not len(tris):
        return reach
    e1, e2, s = tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0], start - tris[:, 0]
    h = np.cross(direction, e2)
    a = (e1 * h).sum(1)
    with np.errstate(all="ignore"):
        u = (s * h).sum(1) / a
        q = np.cross(s, e1)
        v = (q @ direction) / a
        t = (e2 * q).sum(1) / a
        hit = (np.abs(a) > 1e-9) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
    return min(reach, float(t[hit].min())) if hit.any() else reach


def cinematic_actors(stem: str) -> set[int]:
    path = review_root.mirror_path(f"worlds/mm9/maps/{stem}.cinematics.yml")
    if not path.exists():
        return set()
    cinematics = (yaml.safe_load(path.read_text()) or {}).get("cinematics") or {}
    return {int(cue["actor"]) for entry in cinematics.values() for cue in entry.get("cues") or [] if "actor" in cue}


def choose(people: list[dict], tris: np.ndarray, stem: str, stats: Counter) -> dict[int, float]:
    """{actor index: native degrees} of the people to turn. people: {index, name, eye (LT), turn} of every standing
    townsperson; only those with turn are turned, the others are still looked at."""
    result = {}
    for person in people:
        if not person["turn"]:
            continue
        eye = person["eye"]
        low, high = eye - NEIGHBOUR_LT, eye + NEIGHBOUR_LT
        near = tris[(tris.min(1) <= high).all(1) & (tris.max(1) >= low).all(1)] if len(tris) else tris
        best = None
        for other in people:
            way = other["eye"] - eye
            distance = float(np.linalg.norm(way))
            if other is person or not 1e-6 < distance <= NEIGHBOUR_LT or abs(way[1]) > SAME_FLOOR_LT \
                    or best is not None and distance >= best[0]:
                continue
            if first_hit(near, eye, way / distance, distance) >= distance:
                best = distance, way
        if best is not None:
            way, kind = best[1], "neighbour"
        else:
            angles = np.arange(WALL_RAYS) * 2 * math.pi / WALL_RAYS
            rays = np.stack([np.cos(angles), np.zeros(WALL_RAYS), np.sin(angles)], axis=1)
            distances = np.array([first_hit(near, eye, ray, WALL_LT) for ray in rays])
            if distances.min() < WALL_LT:
                # the middle of the rays that meet the wall first: straight at it, not one side of it
                closest = distances <= distances.min() * 1.05
                way, kind = -rays[closest].sum(0), "wall"
            else:
                angle = int(hashlib.sha256(f"{stem}/{person['name']}".encode()).hexdigest()[:8], 16) % 360
                way, kind = np.array([math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))]), "name"
        if math.hypot(way[0], way[2]) < 1e-6:
            continue
        # native (x, y) is LT (x, z)
        result[person["index"]] = math.degrees(math.atan2(way[2], way[0])) % 360
        stats[f"people_turned_by_{kind}"] += 1
    return result


def turn_people(build, actors: list) -> None:
    content, stem = build.content, build.project.stem
    keep = set(build.project.overrides.get("keep_facing") or ())
    playing = cinematic_actors(stem)
    placed = {entry["actor_index"]: entry for entry in content.report["actors"]}
    rotation = {o["name"]: o["properties"].get("Rotation") for o in build.source.objects}
    people = []
    for actor in actors:
        index = actor["actor_index"]
        entry = placed.get(index)
        if entry is None or not actor.get("mm9_civilian") or entry["hidden"] \
                or any((actor.get("mm9_ai") or {}).get(key) for key in WALKS):
            continue
        name, turned = entry["anchor"], rotation.get(entry["anchor"]) or [0.0, 0.0, 0.0]
        at_rest = not any(abs(float(v)) > 1e-4 for v in turned[:3]) \
            and actor["initial_yaw_units"] == units(facing_degrees(turned))
        position = actor["position"]
        eye = np.asarray(build.project.lt_from_native([position["x"], position["y"], position["z"]]), float)
        people.append({"index": index, "name": name, "eye": eye + np.array([0.0, EYE_LT, 0.0]),
                       "turn": at_rest and not actor.get("immobile") and index not in playing and name not in keep
                       and not entry["class"].startswith("Shopkeeper")})
    chosen = choose(people, wall_triangles(build.polygons), stem, build.stats)
    for actor in actors:
        if actor["actor_index"] in chosen:
            actor["initial_yaw_units"] = units(chosen[actor["actor_index"]])
    content.report["people_turned"] = {placed[index]["anchor"]: round(degrees) for index, degrees in chosen.items()}
