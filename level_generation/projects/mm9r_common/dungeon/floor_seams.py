"""
Floors cut between two rooms at the wall that parts them, not at the edge of the voxels (pin 009 of 2026-12-22, Boot
Camp's town house). MM9 lays one floor on under a house's wall into the street. Where no portal crosses it, the face
assignment cuts it between the two rooms' samples (rooms.separating_plane), and the voxels a wall touches hold no air:
the cut landed up to a voxel (32 LT, 82 native units) off the wall, 20 LT inside the house. The engine takes a party's
sector from the floor under it, so who stood on that strip along the wall was put in the street's sector and the whole
house vanished. The wall itself is known to the unit: the cut moves to its plane.
"""

from __future__ import annotations

import numpy as np

from .geometry import clip

WALL_HEIGHT = 48.0          # LT: as wall_splits.PARTITION_HEIGHT: walls this tall, not kerbs or sills
WALL_FOOT = 16.0            # LT: a wall stands on the floor when its foot is at most this far over it
PLANE_GROUP = 2.0           # LT: walls this close to one plane are one wall (a pier beside a panel)
MIN_COVER = 0.4             # the least share of the floor's width along the cut that the wall stands on


class FloorSeams:
    def __init__(self, polygons: list, voxel: float):
        self.reach = 1.5 * voxel
        walls = []
        for polygon in polygons:
            normal = polygon.normal
            if polygon.role != "static" or abs(normal[1]) > 0.01:
                continue
            flat = np.array([normal[0], 0.0, normal[2]])
            flat /= np.linalg.norm(flat)
            along = polygon.points @ np.array([-flat[2], 0.0, flat[0]])
            walls.append((*flat, float(flat @ polygon.points[0]), along.min(), along.max(),
                          polygon.points[:, 1].min(), polygon.points[:, 1].max()))
        self.walls = np.array(walls, float).reshape(-1, 8)

    def snap(self, polygon, axis: np.ndarray, split: float) -> float:
        """The plane distance along `axis` of the wall nearest to `split` that stands on the floor polygon across the
        cut, within 1.5 voxels; `split` itself when there is none."""
        if abs(axis[1]) > 0.01 or not len(self.walls):
            return split
        walls = self.walls
        facing = walls[:, :3] @ axis
        plane = walls[:, 3] * np.sign(facing)
        height = float(polygon.points[:, 1].mean())
        tangent = np.array([-axis[2], 0.0, axis[0]])
        extent = polygon.points @ axis
        width = polygon.points @ tangent
        # a wall whose normal is the axis' opposite measures its ends the other way round
        starts = np.where(facing > 0, walls[:, 4], -walls[:, 5])
        ends = np.where(facing > 0, walls[:, 5], -walls[:, 4])
        near = np.flatnonzero((np.abs(facing) > 0.9999) & (np.abs(plane - split) <= self.reach)
                              & (plane > extent.min() + 0.5) & (plane < extent.max() - 0.5)
                              & (walls[:, 6] <= height + WALL_FOOT) & (walls[:, 7] > height + 1.0)
                              & (ends > width.min()) & (starts < width.max()))
        # the wall may be cut into a skirting and the wall over it: its height is its plane's
        found = []
        for index in near:
            group = near[np.abs(plane[near] - plane[index]) <= PLANE_GROUP]
            over = np.flatnonzero((np.abs(facing) > 0.9999) & (np.abs(plane - plane[index]) <= PLANE_GROUP)
                                  & (ends > width.min()) & (starts < width.max()) & (walls[:, 7] > height + 1.0)
                                  & (walls[:, 6] < height + WALL_HEIGHT))
            if walls[over, 7].max() < height + WALL_HEIGHT:
                continue
            covered, last = 0.0, float(width.min())
            for start, end in sorted((max(starts[k], width.min()), min(ends[k], width.max())) for k in group):
                covered += max(0.0, end - max(start, last))
                last = max(last, end)
            if covered >= MIN_COVER * float(np.ptp(width)):
                found.append((abs(plane[index] - split), float(plane[index])))
        return min(found)[1] if found else split


def cut_floor(seams: FloorSeams | None, polygon, plane: tuple, key: str, stats) -> tuple:
    """geometry.clip at a separating plane, a floor's at the wall that stands there."""
    normal, split = plane
    if seams is not None and polygon.normal[1] >= 0.7:
        snapped = seams.snap(polygon, normal, split)
        if snapped != split:
            stats["floor_cuts_moved_to_their_wall"] += 1
            split = snapped
    return clip(polygon, normal, split, key)
