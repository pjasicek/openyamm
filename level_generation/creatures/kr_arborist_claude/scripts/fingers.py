"""C-07 Arborist: finger rows that close on the pole (the arm and hand gate: the prop in the fist, the grip solved per
finger). Used by rig.py.

The Smart Topology hands are rigid pieces: a wrist ball, a palm block, a two-piece thumb on the palm side and three
segments per finger. The finger segments become three row bones per hand (`B_R_Fing1..3`, `B_L_Fing1..3`, a chain under
the hand), the rows found by each piece's place along the hand (fractions of the span from the knuckles to the tips).
Each row turns about the grip axis through its own joint (the row's proximal edge). The closed angles and the pole's
centre in the hand are solved together on a grid: no finger, palm or thumb vertex inside the pole, every row touching
it, the centre near the knuckles (the set's grip sits 0.03 of its hand length past the knuckle row). Coordinates here
are the hand's local frame (our hand copies the set's hand frame in every pose: x across the fingers, y along them,
the palm side +z on the right hand and -z on the left: `palm` is +1 or -1).
"""
import numpy as np

ROWS = ('Fing1', 'Fing2', 'Fing3')
ROW_EDGES = (0.3, 0.68)          # fractions of the finger span (piece centres) between the rows
POLE_RADIUS = 0.008
THUMB_Z = 0.005                  # pieces whose centre is this far on the palm side are the thumb's
PALM_Y = 0.02                    # pieces nearer the wrist than this are not fingers (the ball, the palm: the piece
                                 # nearest the wrist and the largest other piece)


def rotation(axis, angle):
    axis = axis / np.linalg.norm(axis)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def rows_of(local, tri_comp, T, pieces, palm):
    """Row (0, 1, 2) of each finger piece, or None for the ball, palm and thumb."""
    centres = {k: local[np.unique(T[tri_comp == k])].mean(0) for k in pieces}
    ball = min(pieces, key=lambda k: np.linalg.norm(centres[k]))
    palm_piece = max((k for k in pieces if k != ball), key=lambda k: int((tri_comp == k).sum()))
    finger = [k for k, c in centres.items() if k not in (ball, palm_piece) and c[1] >= PALM_Y
              and palm * c[2] <= THUMB_Z]
    ys = np.array([centres[k][1] for k in finger])
    lo, hi = ys.min(), ys.max()
    rows = {}
    for k in pieces:
        if k not in finger:
            rows[k] = None
            continue
        u = (centres[k][1] - lo) / max(hi - lo, 1e-9)
        rows[k] = 0 if u < ROW_EDGES[0] else (1 if u < ROW_EDGES[1] else 2)
    return rows


def curl(points, row, joints, axis, angles):
    """Finger vertices (local) of rows 0..2 after the chain turns by `angles` about the axis through each joint."""
    out = points.copy()
    for r in (2, 1, 0):          # distal first: each row also carries every row after it
        moved = row >= r
        R = rotation(axis, angles[r])
        out[moved] = (out[moved] - joints[r]) @ R.T + joints[r]
    return out


def axis_distance(points, centre, axis):
    d = points - centre
    return np.linalg.norm(d - np.outer(d @ axis, axis), axis=1)


def solve(local, row, axis, knuckle_y, knuckle_z, finger_half, palm):
    """Closed angles (3) and the pole's centre (local) for one hand. `row`: per vertex 0..2, or -1 (ball, palm, thumb).
    The rows turn about palm * axis (toward the palm side)."""
    axis = palm * axis / np.linalg.norm(axis)
    fingers = row >= 0
    joints = []
    for r in range(3):
        v = local[row == r]
        joints.append(np.array([v[:, 0].mean(), v[:, 1].min(), v[:, 2].mean()]))
    joints = np.array(joints)
    reach = POLE_RADIUS + finger_half
    best = None

    def search(centres, grids):
        found = None
        for centre in centres:
            if (axis_distance(local[~fingers], centre, axis) < POLE_RADIUS).any():
                continue
            for a in grids[0]:
                for b in grids[1]:
                    for c in grids[2]:
                        angles = np.array([a, b, c])
                        moved = curl(local[fingers], row[fingers], joints, axis, angles)
                        dist = axis_distance(moved, centre, axis)
                        inside = int((dist < POLE_RADIUS).sum())
                        gaps = [dist[row[fingers] == r].min() - POLE_RADIUS for r in range(3)]
                        cost = 40 * inside + sum(1e5 * g * g for g in gaps) + 0.5 * np.degrees(angles.sum()) / 100
                        if found is None or cost < found[0]:
                            found = (cost, angles, centre, joints, inside, gaps)
        return found

    x = local[fingers, 0].mean()
    centres = [np.array([x, cy, cz]) for cy in knuckle_y + np.array([0.006, 0.01, 0.014, 0.018, 0.022, 0.026])
               for cz in knuckle_z + palm * (reach + np.array([-0.006, -0.003, 0.0, 0.003, 0.006]))]
    coarse = np.radians(np.arange(0, 111, 10))
    best = search(centres, (coarse[coarse <= np.radians(100)], coarse, coarse))
    if best is None:
        raise ValueError('no pole centre clears the palm and thumb')
    fine = [np.clip(best[1][r] + np.radians(np.arange(-10, 10.1, 2.5)), 0, np.radians(120)) for r in range(3)]
    return search([best[2]], fine)
