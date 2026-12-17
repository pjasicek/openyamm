"""Repack the retained face, helmet and four continuous strips of the new coif.

The original v5 layout is locked for the paid textures. Use v6 only as a donor,
and archive the completed packs to reproduce v7 without rerunning Sparrow.
"""
import argparse
from pathlib import Path
import subprocess
import sys

import numpy as np

from glb import Glb

HERE = Path(__file__).resolve().parents[1]
SHARED = HERE.parent / 'claude_shared'
sys.path.insert(0, str(SHARED))
from texture_quality import islands

SIZE = {0: 1024, 2: 256, 3: 128}


def read(model, prim):
    attrs = {key: model.accessor(a) for key, a in prim['attributes'].items()}
    faces = model.accessor(prim['indices']).reshape(-1, 3).astype(int)
    return attrs, faces


def grid_lengths(pos, uv):
    # The v6 coif is a regular grid, with u around the head and v down its height.
    # Space both axes according to the average length of the corresponding edge
    # instead of giving stretched parts the same number of texels as short ones.
    us, ix = np.unique(uv[:, 0], return_inverse=True)
    vs, iy = np.unique(uv[:, 1], return_inverse=True)
    grid = np.empty((len(us), len(vs), 3))
    assert len(pos) == len(us) * len(vs)
    grid[ix.ravel(), iy.ravel()] = pos
    width = np.linalg.norm(np.diff(grid, axis=0), axis=-1).mean(1)
    height = np.linalg.norm(np.diff(grid, axis=1), axis=-1).mean(0)
    return np.r_[0, width.cumsum()], np.r_[0, height.cumsum()]


def remap_sheet(uv, u, v):
    return np.stack([np.interp(uv[..., k], np.linspace(0, 1, len(grid)), grid)
                     for k, grid in enumerate((u, v))], axis=-1)


def panels(sheet):
    # All four LOD grids have vertices on the same quarter-turn meridians.
    return np.floor(sheet[:, :, 0].mean(1) * 4).astype(int)


def prepare(model, level, path):
    _, head, coif = model.doc['meshes'][level]['primitives']
    attrs, faces = read(model, head)
    uv, pos = attrs['TEXCOORD_0'][faces], attrs['POSITION'][faces]
    charts = np.unique(islands(uv, pos), return_inverse=True)[1].ravel()
    a, b = (uv[:, 1:] - uv[:, :1]).transpose(1, 0, 2)
    area2 = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
    area3 = np.linalg.norm(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]), axis=1)
    density = np.sqrt(area2.sum() / area3.sum())
    attrs, faces = read(model, coif)
    u, v = grid_lengths(attrs['POSITION'], attrs['TEXCOORD_0'])
    u *= density
    v *= density
    sheet = attrs['TEXCOORD_0'][faces]
    coords = np.concatenate((uv, remap_sheet(sheet, u, v)))
    labels = np.r_[charts, charts.max() + 1 + panels(sheet)]
    np.savez(path, uv=coords, island=labels, u=u, v=v)


def pack(level, folder, seconds, runs):
    layout = folder / f'layout{level}.npz'
    target = folder / f'packed{level}.npz'
    subprocess.run([SHARED / 'sparrow_venv/py/bin/python', '-I', SHARED / 'sparrow_pack.py', layout, target,
                    '--size', str(SIZE[level]), '--sep', '4', '--seconds', str(seconds),
                    '--runs', str(runs), '--fill', str({0: .65, 2: .4, 3: .26}[level])], check=True)
    uv = np.load(target)['uv']
    a, b = (uv[:, 1:] - uv[:, :1]).transpose(1, 0, 2)
    use = .5 * np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum()
    print('LAYOUT', level, f'{100 * use:.2f}%', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--levels', type=int, nargs='+', default=[0, 2, 3])
    parser.add_argument('--seconds', type=int, default=30)
    parser.add_argument('--runs', type=int, default=5)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    source = Glb(HERE / 'export/rob_soldier_v6.glb')
    for level in args.levels:
        prepare(source, level, args.folder / f'layout{level}.npz')
        if not args.prepare_only:
            pack(level, args.folder, args.seconds, args.runs)

