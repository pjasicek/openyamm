"""Set the locked atlas on the actual skinned mesh, preserving all imported vertex positions and skin weights."""

import numpy as np


def set_uv(mesh, path):
    uv = np.load(path)['uv'].copy()
    if len(uv) != len(mesh.polygons):
        raise ValueError('native rig and paint proxy differ in triangle count')
    uv[..., 1] = 1 - uv[..., 1]
    by_loop = np.empty((len(mesh.loops), 2), np.float32)
    by_loop[np.asarray([p.loop_indices[:] for p in mesh.polygons])] = uv
    mesh.uv_layers['UVMap'].data.foreach_set('uv', by_loop.ravel())
    mesh.update()


def remove_isolated_graft_faces(mesh):
    """Culling the buried surface of a graft can leave a single unsupported triangle in space."""
    import bmesh

    positions = np.asarray([vertex.co[:] for vertex in mesh.vertices])
    tolerance = np.ptp(positions, axis=0).max() * 1e-6
    _, welded = np.unique(np.round(positions / tolerance).astype(np.int64), axis=0, return_inverse=True)
    corners = welded.reshape(-1)[np.asarray([p.vertices[:] for p in mesh.polygons])]
    # A clipped graft tip can retain two coincident faces, one on each side. They occupy one triangle.
    triangles, face_triangles = np.unique(np.sort(corners, axis=1), axis=0, return_inverse=True)
    uses = np.bincount(triangles.ravel())
    graft = np.zeros(len(mesh.polygons), dtype=np.int32)
    mesh.attributes['graft'].data.foreach_get('value', graft)
    isolated = np.flatnonzero((uses[triangles] == 1).all(axis=1)[face_triangles.reshape(-1)] & (graft != 0))
    if len(isolated):
        editable = bmesh.new()
        editable.from_mesh(mesh)
        editable.faces.ensure_lookup_table()
        bmesh.ops.delete(editable, geom=[editable.faces[int(i)] for i in isolated], context='FACES')
        editable.to_mesh(mesh)
        editable.free()
        mesh.update()
    print(f'{mesh.name}: removed {len(isolated)} faces on {len(np.unique(face_triangles.reshape(-1)[isolated]))} isolated graft triangles')
