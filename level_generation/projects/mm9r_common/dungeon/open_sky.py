"""
Which rooms of a conversion are open to the sky, by the engine's own rule (game/indoor/IndoorMapData.cpp
`indoorOpenSkySectors`): there daylight falls on the models and the lightmaps follow the time of day. A temple merged
into the street it is seen from stood in daylight at noon and in the dark at night, and was drawn from all over the
street (Thronheim City, 2026-12-23): the visibility pass never merges an open room with a closed one (`open_rooms`),
and `check_interiors` stops the conversion when a room that was closed when the DAT's air was divided ends up open.
"""

from __future__ import annotations

from collections import Counter

import numpy as np

LEVEL_NORMAL = 0.7              # IndoorMapData.cpp OpenSkyLevelNormalZ
OPEN_SKY_SHARE = 0.25           # OpenSkyAreaShare: sky faces over floor faces
OPEN_SKY_AREA = 1.0e7           # OpenSkyArea, native units squared


def open_rooms(polygons: list, portals: list, is_sky, native_per_lt: float) -> set[int]:
    """The labels of the rooms open to the sky: by their own sky faces (`is_sky(polygon)`), or under an open room
    through a level portal (a portal's `rooms` are the one its normal points into, then the other). A face drawn again
    for a third room (`more_rooms`) lies in its own room each time and counts as often, as it does in the engine."""
    sky, floor = Counter(), Counter()
    for polygon in polygons:
        if polygon.label <= 0:
            continue
        times = 1 + len(polygon.notes.get("more_rooms", ()))
        if is_sky(polygon):
            sky[int(polygon.label)] += times * polygon.area
        elif polygon.normal[1] > LEVEL_NORMAL and polygon.role != "barrier":
            floor[int(polygon.label)] += times * polygon.area
    least = OPEN_SKY_AREA / native_per_lt ** 2
    found = {room for room, area in sky.items() if area > 0 and (area >= OPEN_SKY_SHARE * floor[room] or area >= least)}
    below = []                                          # (room above, room below)
    for portal in portals:
        front, back = (int(v) for v in portal.get("rooms", (0, 0))[:2])
        normal = np.asarray(portal["normal"], float)
        up = normal[1] / max(float(np.linalg.norm(normal)), 1e-9)
        if front and back and front != back and abs(up) > LEVEL_NORMAL:
            below.append((front, back) if up > 0 else (back, front))
    grown = True
    while grown:
        grown = False
        for above, under in below:
            if above in found and under not in found:
                found.add(under)
                grown = True
    return found


def rooms_of(build) -> set[int]:
    """`open_rooms` of a conversion: its sky faces are MM9's sky marker's and those with the sky's alias."""
    settings = build.project.overrides.get("city") or {}
    alias = settings.get("sky_alias", "sky04").lower()

    def is_sky(polygon) -> bool:
        texture = polygon.texture.lower()
        return texture.endswith("skymarker.dtx") \
            or str(build.source.aliases.get(texture, {}).get("alias", "")).lower() == alias

    scale = float(np.linalg.norm(build.project.native(np.array([1.0, 0.0, 0.0]))
                                 - build.project.native(np.zeros(3))))
    return open_rooms(build.polygons, build.portals, is_sky, scale)


def opened_interiors(first_rooms: list[int], open_before: set[int], now: list[int], open_after: set[int]) -> dict:
    """{room of the DAT's air: the room it ended in} for each closed room with a face that now lies in an open one.
    first_rooms, now: each face's room before and after."""
    return {before: after for before, after in zip(first_rooms, now)
            if before > 0 and before not in open_before and after in open_after}


def check_interiors(first_rooms: list[int], open_before: set[int], now: list[int], open_after: set[int]) -> None:
    """Stops the conversion when an interior joined the open air (opened_interiors)."""
    opened = opened_interiors(first_rooms, open_before, now, open_after)
    if opened:
        raise SystemExit("rooms check failed: closed rooms joined the open air (daylight and rain light would reach "
                         "them): " + ", ".join(f"room {a} in {b}" for a, b in sorted(opened.items())))
