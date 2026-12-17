#!/usr/bin/env python3
"""The Succubus's lyre horns: a ridged tapering tube per horn along a hand-set centreline, in the witch's camera space
(rest, lifted onto the floor; Blender axes: front -y, up z). Shared by the preview (numpy) and add_horns.py (Blender).

Centreline (her right horn; the left mirrors x), read from the gated masters (review/horn_fit*.png, horn_curve.py):
- x(z) from the front view 01 (589 px/m about column 511.5; run centres of the horns above the hair): 0.105 where the
  horn leaves the hair (z 1.89), out to 0.12 at z 1.97, the tips curling in to 0.035 at z 2.11; below the hair the root
  bends in to x 0.055 at z 1.83, inside the hair cap on the crown's side;
- y(z): the side view 04's profile shape (about 12 cm back from the crown to z 2.03, the tip 5 cm forward again), with
  the root forward over the temple (y 0.06): in the side views the roots sit behind the head, where no root could be
  (coordinator: "place the horn part from the front and three-quarter views");
- radius from the front runs' half-widths: 3.4 cm at the root, 2.9 at z 1.97, 0.3 at the tip.
Ridges: RIDGES rings along the length (the masters' segmented horn), painted into the base colour and normal map by
horn_texture.py; RIDGE x r would model them as radius bulges (0: off, for the triangle budget).
Writes nothing; horn_tube(side) returns (vertices, triangles, ring index per vertex, along-length t per vertex)."""
import numpy as np

Z = np.array([1.830, 1.865, 1.891, 1.919, 1.946, 1.973, 2.000, 2.027, 2.054, 2.080, 2.095, 2.109])
X = np.array([0.055, 0.085, 0.105, 0.110, 0.115, 0.120, 0.118, 0.110, 0.094, 0.072, 0.055, 0.035])
Y = np.array([0.060, 0.066, 0.075, 0.105, 0.140, 0.170, 0.185, 0.187, 0.180, 0.160, 0.150, 0.140])
R = np.array([0.034, 0.034, 0.034, 0.033, 0.031, 0.029, 0.027, 0.024, 0.020, 0.016, 0.012, 0.003])
SEG, SIDES, RIDGES, RIDGE = 28, 10, 14, 0.0   # ridges are painted (horn_texture.py), not modelled: 1,150 tris for both


def centreline(side, n=SEG):
    sx = -1.0 if side == 'right' else 1.0
    P = np.stack([sx * X, Y, Z], 1)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.linspace(0, d[-1], n)
    C = np.stack([np.interp(s, d, P[:, k]) for k in range(3)], 1)
    # light smoothing (keep the ends)
    for _ in range(3):
        C[1:-1] = 0.25 * C[:-2] + 0.5 * C[1:-1] + 0.25 * C[2:]
    r = np.interp(s, d, R)
    return C, r, s / d[-1]


def horn_tube(side, sink=0.025):
    """the tube starts `sink` m inside the head along its own axis (the root buried in the scalp)"""
    C, r, t = centreline(side)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    C = np.vstack([C[0] - T[0] * sink, C]); r = np.r_[r[0] * 0.95, r]; t = np.r_[0.0, t]
    T = np.vstack([T[0], T])
    # parallel-transport frames
    n0 = np.cross(T[0], [0.0, 1.0, 0.0]); n0 /= np.linalg.norm(n0)
    N = [n0]
    for k in range(1, len(C)):
        n = N[-1] - T[k] * (N[-1] @ T[k]); N.append(n / np.linalg.norm(n))
    N = np.array(N); B = np.cross(T, N)
    ridge = 1 + RIDGE * np.maximum(np.sin(t * RIDGES * np.pi * 2), 0) ** 3 * (t < 0.92)
    a = np.linspace(0, 2 * np.pi, SIDES, endpoint=False)
    V = (C[:, None] + (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None])
         * (r * ridge)[:, None, None]).reshape(-1, 3)
    F = []
    for k in range(len(C) - 1):
        for j in range(SIDES):
            a0, a1 = k * SIDES + j, k * SIDES + (j + 1) % SIDES
            b0, b1 = a0 + SIDES, a1 + SIDES
            F += [(a0, a1, b1), (a0, b1, b0)]
    tip = len(V); V = np.vstack([V, C[-1] + T[-1] * r[-1]])
    last = (len(C) - 1) * SIDES
    F += [(last + j, last + (j + 1) % SIDES, tip) for j in range(SIDES)]
    ring = np.r_[np.repeat(np.arange(len(C)), SIDES), len(C) - 1]
    tt = np.r_[np.repeat(t, SIDES), 1.0]
    return V, np.array(F), ring, tt
