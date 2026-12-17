"""The rider's scimitar as the engine places it: the prop's glTF vertices and faces in the Sword node frame, which is
the dump's Sword bone frame (checked 2026-12-12: run_gates' blow timing on r6 is reproduced only in that frame). The
blade runs along node +Y and curves to -X (tip -0.4032, 2.48, 0)."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'gates'))
import run_gates as GT  # noqa: E402

_mesh = [m for m in GT.load_meshes(GT.Glb(HERE.parent / 'export' / 'check' / 'rider_scimitar_tex_v1.glb'))
         if '/colour0' in m.label][0]
VERTS = GT.transform(np.linalg.inv(GT.C), _mesh.rest)
FACES = np.asarray(_mesh.faces).reshape(-1, 3)
TIP = np.array([-0.4032, 2.48, 0.0])


def posed(M):
    """World vertices of the scimitar on a Sword bone matrix M (4x4)."""
    return (M[:3, :3] @ VERTS.T).T + M[:3, 3]


def tip(M):
    return M[:3, :3] @ TIP + M[:3, 3]
