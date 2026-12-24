"""Tests of the converter's rooms on small synthetic places (the pins of 2026-12-22, Boot Camp).

    python3 -m pytest level_generation/projects/mm9r_common/test_rooms.py
"""
from __future__ import annotations

import base64
import struct
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

COMMON = Path(__file__).resolve().parent
sys.path.insert(0, str(COMMON))

from dungeon import blv_checks, open_sky, seen_dropped, visibility  # noqa: E402
from dungeon.floor_seams import FloorSeams, cut_floor  # noqa: E402
from dungeon.geometry import Polygon, VoxelGrid  # noqa: E402

X = np.array([1.0, 0.0, 0.0])


def polygon(points, facing, label=-1, role="static") -> Polygon:
    points = np.array(points, float)
    keys = [str(k) for k in range(len(points))]
    made = Polygon(points, keys, "wall.dtx", (None, None, None), 0, "World", role, label)
    if made.normal @ np.array(facing, float) < 0:
        made = Polygon(points[::-1], made.keys, made.texture, made.mapping, 0, "World", role, label)
    return made


def wall(x, facing, z0=0.0, z1=400.0, bottom=0.0, top=128.0, label=-1) -> Polygon:
    return polygon([(x, bottom, z0), (x, bottom, z1), (x, top, z1), (x, top, z0)], (facing, 0, 0), label)


def floor(x0, x1, z1=400.0, label=-1) -> Polygon:
    return polygon([(x0, 0, 0), (x1, 0, 0), (x1, 0, z1), (x0, 0, z1)], (0, 1, 0), label)


def test_floor_is_cut_at_the_wall_not_at_the_voxels():
    ground = floor(0, 400)
    seams = FloorSeams([ground, wall(200, -1), wall(210, 1)], 32.0)
    stats = Counter()
    # the samples parted 20 units inside the house, as in Boot Camp's town house
    front, back = cut_floor(seams, ground, (X, 180.0), "floor0", stats)
    assert front.points[:, 0].min() == 200 and back.points[:, 0].max() == 200
    assert stats["floor_cuts_moved_to_their_wall"] == 1


def test_floor_cut_against_the_wall_normal():
    ground = floor(0, 400)
    seams = FloorSeams([ground, wall(200, -1)], 32.0)
    assert seams.snap(ground, X, 230.0) == 200
    assert seams.snap(ground, -X, -230.0) == -200


def test_floor_cut_stays_without_a_wall_that_parts_the_floor():
    ground = floor(0, 400)
    assert FloorSeams([ground], 32.0).snap(ground, X, 180.0) == 180.0
    assert FloorSeams([ground, wall(200, -1, top=20)], 32.0).snap(ground, X, 180.0) == 180.0            # a kerb
    assert FloorSeams([ground, wall(200, -1, z1=100)], 32.0).snap(ground, X, 180.0) == 180.0            # a pier
    assert FloorSeams([ground, wall(200, -1, bottom=60)], 32.0).snap(ground, X, 180.0) == 180.0         # hangs over it
    assert FloorSeams([ground, wall(260, -1)], 32.0).snap(ground, X, 180.0) == 180.0                    # too far


def ray_distances(tris, starts, directions, _work):
    """seen_dropped._distances without Blender (Moller-Trumbore)."""
    free = np.full(len(starts), seen_dropped.REACH_LT)
    for a, b, c in tris:
        e1, e2 = b - a, c - a
        h = np.cross(directions, e2)
        det = h @ e1
        with np.errstate(divide="ignore", invalid="ignore"):
            s = starts - a
            u = (s * h).sum(1) / det
            q = np.cross(s, e1)
            v = (q * directions).sum(1) / det
            t = (q @ e2) / det
        hit = (np.abs(det) > 1e-9) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
        free = np.where(hit & (t < free), t, free)
    return free


def test_a_face_goes_to_the_room_that_sees_it(tmp_path):
    # room 1 (x < 200) and the street, room 2 (x > 210); a pipe's face 10 off the wall's back, filed under the street
    grid = VoxelGrid((0, 0, 0), (400, 128, 400), 32.0)
    labels = np.zeros(grid.shape, int)
    centres = grid.origin[0] + (np.arange(grid.shape[0]) + 0.5) * grid.size
    labels[(centres > 0) & (centres < 170)] = 1
    labels[centres > 226] = 2
    pipe = polygon([(190, 40, 190), (190, 40, 210), (190, 80, 210), (190, 80, 190)], (-1, 0, 0), label=2)
    outside = wall(210, 1, label=2)
    inside = wall(200, -1, label=1)
    stats, log = Counter(), {}
    moved = seen_dropped.rooms_that_see([inside, outside, pipe], grid, labels, stats, log, tmp_path, ray_distances)
    assert moved == 1 and pipe.label == 1
    assert (inside.label, outside.label) == (1, 2)


def blv_face(index, vertices, points, normal, attributes=0):
    start = len(vertices)
    vertices += [{"x": x, "y": y, "z": z} for x, y, z in points]
    return {"index": index, "is_portal": False, "attributes": attributes, "texture_name": "grille", "room_number": 1,
            "room_behind_number": 1, "vertex_indices": list(range(start, start + len(points))),
            "raw_header_base64": base64.b64encode(struct.pack("<3f", *normal)).decode()}


def panel(y, x0=0, x1=80):
    return [(x0, y, 0), (x1, y, 0), (x1, y, 80), (x0, y, 80)]


def one_sided(monkeypatch, tmp_path, extra=()):
    """A one-sided grille facing +y with a collision box before its back, and air from 60 behind it on."""
    vertices = []
    faces = [blv_face(0, vertices, panel(0), (0, 1, 0)), blv_face(1, vertices, panel(-11), (0, -1, 0), 0x2000)]
    faces += [blv_face(2 + k, vertices, points, normal) for k, (points, normal) in enumerate(extra)]

    class Air:
        def __init__(self, _path):
            pass

        def __call__(self, point):
            return point[1] < -60

    monkeypatch.setattr(visibility, "AirFilter", Air)
    air = tmp_path / "air.npz"
    air.write_bytes(b"")
    scene = {"translucent_faces": [{"faces": [0], "two_sided": False}]}
    return [f["face"] for f in blv_checks.one_sided_glass({"vertices": vertices, "faces": faces}, scene, air)]


def test_grille_behind_a_collision_box_is_seen_from_behind(monkeypatch, tmp_path):
    assert one_sided(monkeypatch, tmp_path) == [0]


def test_pane_on_a_wall_stays_one_sided(monkeypatch, tmp_path):
    assert one_sided(monkeypatch, tmp_path, [(panel(-30, -50, 130), (0, 1, 0))]) == []


def test_seam_eyes_stand_on_both_sides_of_a_seam():
    square = lambda x0, x1: np.array([(x0, 0, 0), (x1, 0, 0), (x1, 90, 0), (x0, 90, 0)], float)   # noqa: E731
    feet, sectors = visibility.seam_origins([(square(0, 50), 2), (square(50, 400), 7)])
    assert sorted((round(f[0]), s) for f, s in zip(feet.tolist(), sectors.tolist())) == [(26, 2), (74, 7)]
    assert len(visibility.seam_origins([(square(0, 50), 7), (square(50, 400), 7)])[0]) == 0


def street_and_temple():
    """A street (room 1) under its roof room (2, the sky over it) and a closed temple (3) beside it."""
    def level(x0, x1, y, facing, label, texture="wall.dtx"):
        made = polygon([(x0, y, 0), (x1, y, 0), (x1, y, 400), (x0, y, 400)], (0, facing, 0), label)
        made.texture = texture
        return made

    faces = [level(0, 400, 0, 1, 1), level(0, 400, 800, -1, 2, "textures\\skybox\\skymarker.dtx"),
             level(400, 800, 0, 1, 3), level(400, 800, 400, -1, 3), wall(800, -1, label=3)]
    portals = [{"rooms": (2, 1), "normal": np.array([0.0, 1.0, 0.0])},
               {"rooms": (3, 1), "normal": np.array([1.0, 0.0, 0.0])}]
    return faces, portals


def is_sky(face) -> bool:
    return face.texture.endswith("skymarker.dtx")


def test_the_street_under_the_sky_is_open_and_the_temple_closed():
    faces, portals = street_and_temple()
    assert open_sky.open_rooms(faces, portals, is_sky, 2.0) == {1, 2}


def test_a_closed_room_never_merges_with_an_open_one():
    # Thronheim City: the temple's pillars were seen from the square, and the temple became a part of the street
    stats = Counter()
    assert visibility.pair_merges([(1, 3), (4, 3)], {1, 2}, stats) == {4: 3}
    assert stats["rooms_kept_apart_open_and_closed"] == 1


def test_merges_do_not_chain():
    assert visibility.pair_merges([(1, 2), (2, 3), (3, 4), (5, 4)], set(), Counter()) == {2: 1, 4: 3}


def square(x0, y0, x1, y1, z=0.0):
    return np.array([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], float)


def test_a_sealed_room_whose_floor_goes_on_joins_the_room_around_it():
    # Chasm of the Dead: the inside of a hollow pillar owned the floor beside it, and the cave vanished there
    pillar, cave, hall = (square(0, 0, 100, 100), 3), (square(100, 0, 500, 100), 1), (square(500, 0, 900, 100), 2)
    door = (square(500, 0, 500, 100), 1, 2)
    assert visibility.sealed_floor_pairs([pillar, cave, hall], [door]) == [(3, 1)]
    assert visibility.sealed_floor_pairs([pillar, cave, hall], [door, (square(100, 0, 100, 100), 3, 1)]) == []


def test_a_sealed_room_behind_a_wall_or_a_drop_stays_apart():
    cave, door = (square(100, 0, 500, 100), 1), (square(500, 0, 500, 100), 1, 2)
    assert visibility.sealed_floor_pairs([(square(0, 0, 90, 100), 3), cave], [door]) == []
    assert visibility.sealed_floor_pairs([(square(0, 0, 100, 100, 60.0), 3), cave], [door]) == []


def test_a_face_three_rooms_see_is_drawn_for_each():
    face = wall(0, 1, label=1)
    assert [visibility.show_in(face, room) for room in (2, 3, 3, 1, 4)] == [True, True, False, False, True]
    assert face.notes["back_label"] == 2 and face.notes["more_rooms"] == [3, 4]


def test_an_interior_that_joined_the_street_stops_the_conversion():
    faces, portals = street_and_temple()
    before, rooms = open_sky.open_rooms(faces, portals, is_sky, 2.0), [f.label for f in faces]
    open_sky.check_interiors(rooms, before, rooms, before)
    for face in faces:                                  # the merge the pass made
        face.label = 1 if face.label == 3 else face.label
    after = open_sky.open_rooms(faces, portals[:1], is_sky, 2.0)
    with pytest.raises(SystemExit, match="room 3 in 1"):
        open_sky.check_interiors(rooms, before, [f.label for f in faces], after)


def test_a_copy_with_points_along_its_edges_has_the_same_corners():
    face = np.array([[0.0, 0, 0], [400, 0, 0], [400, 0, 300], [0, 0, 300]])
    copy = np.insert(face, 1, [[150.0, 0, 0], [300, 0, 0]], axis=0)
    assert visibility.corners(copy) == visibility.corners(face[::-1])
    assert visibility.corners(copy) != visibility.corners(face * [1, 1, 0.5])


def test_an_eye_over_a_steep_roof_takes_the_roofs_room():
    # Thronheim City: a roof piece of slope 0.63 compiled to 0.71, and the kept eye over it was asked for in vain
    steep = np.array([[0.0, 0, 0], [100, 0, 0], [100, 100, 120], [0, 100, 120]])
    assert visibility.eye_room(None, [(steep, 2)], (50.0, 50.0, 60.0 + visibility.EYE_HEIGHT)) == 2


def test_a_check_that_takes_too_long_stops_its_processes(tmp_path, monkeypatch):
    # a stand-in for Blender that never ends
    slow = tmp_path / "blender"
    slow.write_text("#!/bin/sh\nexec sleep 60\n")
    slow.chmod(0o755)
    monkeypatch.setenv("BLENDER", str(slow))
    monkeypatch.setattr(visibility, "BLENDER_SECONDS", 0.5)
    started = []
    popen = visibility.subprocess.Popen
    monkeypatch.setattr(visibility.subprocess, "Popen", lambda *a, **k: started.append(popen(*a, **k)) or started[-1])
    face = (np.array([[0.0, 0, 0], [100, 0, 0], [0, 100, 0]]), 1, 1, 0, [])
    with pytest.raises(SystemExit, match="over"):
        visibility.run_blender([face], np.zeros((1, 3)), np.ones(1, np.int32), np.full((1, 4), -1), tmp_path)
    assert started and all(process.poll() is not None for process in started)
