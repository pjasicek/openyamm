"""Local mask corrections on the locked B2 layouts, before the final gutter fill."""
import numpy as np
from PIL import Image
from scipy import ndimage, sparse


def retouch(family, paint, project, layout):
    if family == 'serpentfly':
        if paint != 'wc':
            return
    elif family not in ('rat', 'bat', 'griffin') or (family != 'bat' and paint != 'a'):
        return
    prefix = project / 'textures' / f'rob_{paint}_final'
    mask_file = f'{prefix}_region_mask.png'
    mask = np.array(Image.open(mask_file).convert('RGBA'))
    if family == 'griffin':
        # Feather highlights miss the hue cut and leak gold through B's white ramp.
        feathers = mask[:, :, 0]
        filled = ndimage.grey_closing(feathers, size=9)
        holes = (filled > 240) & (feathers < 240)
        assert holes.any()
        mask[holes] = [255, 0, 0, 0]
        Image.fromarray(mask).save(mask_file)
        return

    # The incisor and thin membranes are separate shells, even where their bone weights match the body.
    xyz = np.load(layout)['xyz']
    _, ids = np.unique(xyz.reshape(-1, 3).round(5), axis=0, return_inverse=True)
    edges = np.roll(ids.reshape(-1, 3), 1, axis=1)
    graph = sparse.coo_matrix((np.ones(ids.size), (ids.ravel(), edges.ravel())))
    _, shells = sparse.csgraph.connected_components(graph, directed=False)
    triangles = shells[edges[:, 0]]
    raster = np.load(project / 'work' / f'raster2048_{layout.stem}.npz')
    tri = raster['tri_id']
    covered = tri >= 0
    _, (iy, ix) = ndimage.distance_transform_edt(~covered, return_indices=True)
    tri = tri[iy, ix]
    base_file = f'{prefix}_basecolor.png'
    if family == 'serpentfly':
        # xm1030 has a broad dark turquoise band on both faces of all four wings.
        # The two pairs differ in length and sweep, so measure span along each wing's own axis.
        assert len(np.unique(triangles)) == 4
        span = np.empty(xyz.shape[:2], dtype=np.float32)
        for shell in np.unique(triangles):
            part = triangles == shell
            vertices = np.unique(xyz[part].reshape(-1, 3), axis=0)
            centre = vertices.mean(0)
            axis = np.linalg.svd(vertices - centre, full_matrices=False)[2][0]
            if axis @ centre < 0:
                axis *= -1
            distance = xyz[part] @ axis
            span[part] = (distance - distance.min()) / np.ptp(distance)
        s = np.sum(span[tri] * raster['bary'][iy, ix], axis=2)
        band = np.clip((.173 - abs(s - .547)) / .018, 0, 1)
        mask[:, :, 0] = (255 * band.reshape(1024, 2, 1024, 2).mean((1, 3))).round()
    elif family == 'rat':
        tooth = triangles == triangles[245]
        assert tooth.sum() == 58 and xyz[tooth, :, 2].min() > .47
        ivory = tooth[tri]
        col = np.array(Image.open(base_file))
        value = col[ivory].mean(1)
        col[ivory] = np.clip(value[:, None] * [1.32, 1.24, 1.07], 0, 255)
        Image.fromarray(col).save(base_file)
        mask[ivory.reshape(1024, 2, 1024, 2).any((1, 3))] = 0
    else:
        web = np.isin(triangles, triangles[[72, 106]])
        assert web.sum() == 514
        pos = np.einsum('ijk,ijkl->ijl', raster['bary'][iy, ix], xyz[tri])
        x, y, z = pos.transpose(2, 0, 1)
        # Feather the arm into the fur by position instead of one flat decision per triangle.
        main = triangles[tri] == triangles[3]
        # Cover the full width of the torso and arms; triangle-level bone masks otherwise
        # leave isolated membrane colours on the chest and grey streaks across the wrists.
        root = main & ((z < .133) | (abs(x + .004) > .078) | ((z < .155) & (y < .225)))
        wing = np.clip((abs(x + .004) - .081) / .048, 0, 1)
        wing[web[tri]] = 1
        region = (root | web[tri]).reshape(1024, 2, 1024, 2).all((1, 3))
        w = (wing.reshape(1024, 2, 1024, 2).mean((1, 3))[region] * 255).round()
        mask[region] = np.column_stack((255 - w, w, np.zeros((len(w), 2))))
        if paint == 'c':
            # Preserve the painted red irises. The dark fur ramp swallowed both.
            rgb = np.asarray(Image.open(base_file), np.float32)
            eyes = (abs(x + .004) < .034) & (abs(y - .245) < .010) & (z > .189)
            eyes &= (rgb[..., 0] > 60) & (rgb[..., 0] > 1.7 * np.maximum(rgb[..., 1], rgb[..., 2]))
            assert eyes.sum() > 2000
            mask[eyes.reshape(1024, 2, 1024, 2).any((1, 3))] = 0
    Image.fromarray(mask).save(mask_file)
