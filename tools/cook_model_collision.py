"""Collision meshes of decoration models, a pass of the model cook (tools/cook_models.py) before the geometry passes.

A decoration's source GLB may carry a low-poly collision mesh: mesh nodes whose names start with `collision_` (and
everything under them). The game draws none of it. On outdoor maps a binding with `collision: mesh` makes the
decoration solid by it instead of its upright cylinder (game/outdoor/OutdoorDecorationMeshCollision.h). This pass
takes those nodes out of the document (their meshes, and materials only they used, go too) and writes their
triangles, merged into convex polygons where neighbours share a plane, into the asset extras:

    "asset": {"extras": {"openyamm_collision": {"version": 1, "polygons": [[x, y, z, x, y, z, x, y, z, ...], ...]}}}

in the model's own space (glTF, +Y up, the nodes' transforms applied), each polygon wound as its triangles were (front
faces counter-clockwise seen from outside). Refused: a collision node with a skin, a mesh that is not triangles, more
than MAX_POLYGONS polygons, or no triangle with an area.
"""
import numpy as np

import cook_model_geometry

PREFIX = "collision_"
EXTRAS_KEY = "openyamm_collision"
MAX_POLYGONS = 512
MAX_CORNERS = 32
# Two triangles share a plane when their unit normals differ by less than this (about 0.8 degrees) and their planes
# lie within PLANE_DISTANCE of the model's size of each other.
NORMAL_DOT = 0.9999
PLANE_DISTANCE = 1e-4
DIGITS = 5


def node_matrix(node):
    if "matrix" in node:
        return np.array(node["matrix"], dtype=np.float64).reshape(4, 4).T
    translation = np.array(node.get("translation", [0.0, 0.0, 0.0]), dtype=np.float64)
    x, y, z, w = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
    rotation = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    scale = np.array(node.get("scale", [1.0, 1.0, 1.0]), dtype=np.float64)
    matrix = np.eye(4)
    matrix[:3, :3] = rotation * scale
    matrix[:3, 3] = translation
    return matrix


def world_matrices(document):
    nodes = document.get("nodes", [])
    parents = {}
    for index, node in enumerate(nodes):
        for child in node.get("children", []):
            parents[child] = index
    result = {}

    def world(index):
        if index not in result:
            local = node_matrix(nodes[index])
            result[index] = world(parents[index]) @ local if index in parents else local
        return result[index]

    for index in range(len(nodes)):
        world(index)
    return result


def collision_nodes(document):
    """Indices of the collision nodes and every node under them."""
    nodes = document.get("nodes", [])
    found = set()

    def take(index):
        if index not in found:
            found.add(index)
            for child in nodes[index].get("children", []):
                take(child)

    for index, node in enumerate(nodes):
        if node.get("name", "").startswith(PREFIX):
            take(index)
    return found


def triangles_of(document, binary, nodes, relative):
    matrices = world_matrices(document)
    triangles = []
    for index in sorted(nodes):
        node = document["nodes"][index]
        if "mesh" not in node:
            continue
        if "skin" in node:
            raise ValueError(f"{relative}: collision node {node.get('name')} has a skin; a collision mesh is rigid")
        matrix = matrices[index]
        for primitive in document["meshes"][node["mesh"]]["primitives"]:
            if primitive.get("mode", 4) != 4:
                raise ValueError(f"{relative}: collision node {node.get('name')} has a mesh that is not triangles")
            positions = cook_model_geometry.accessor_array(document, binary, primitive["attributes"]["POSITION"])
            positions = positions.astype(np.float64) @ matrix[:3, :3].T + matrix[:3, 3]
            if "indices" in primitive:
                indices = cook_model_geometry.accessor_array(document, binary, primitive["indices"]).reshape(-1)
            else:
                indices = np.arange(len(positions))
            for corner in range(0, len(indices) - 2, 3):
                triangles.append(positions[indices[corner:corner + 3]])
    return triangles


def plane_of(points):
    normal = np.zeros(3)
    for index in range(len(points)):
        current, following = points[index], points[(index + 1) % len(points)]
        normal += np.cross(current, following)
    length = np.linalg.norm(normal)
    return (normal / length, length / 2) if length > 0 else (None, 0.0)


def convex(points, normal):
    count = len(points)
    for index in range(count):
        a, b, c = points[index], points[(index + 1) % count], points[(index + 2) % count]
        if np.dot(np.cross(b - a, c - b), normal) < -1e-9:
            return False
    return True


def merge(first, second, keys_first, keys_second):
    """first and second share an edge u -> v in first (v -> u in second): first's corners with that edge replaced by
    second's way round from u to v. None when they share no such edge."""
    count = len(keys_first)
    for index in range(count):
        u, v = keys_first[index], keys_first[(index + 1) % count]
        if v not in keys_second:
            continue
        at = keys_second.index(v)
        if keys_second[(at + 1) % len(keys_second)] != u:
            continue
        # second from u (after v) round to v, without u and v themselves.
        inner, inner_keys = [], []
        position = (at + 2) % len(keys_second)
        while keys_second[position] != v:
            inner.append(second[position])
            inner_keys.append(keys_second[position])
            position = (position + 1) % len(keys_second)
        points = first[:index + 1] + inner + first[index + 1:]
        keys = keys_first[:index + 1] + inner_keys + keys_first[index + 1:]
        return points, keys
    return None


def polygons_of(triangles, relative):
    """Triangles merged greedily into convex polygons with their neighbours on the same plane."""
    if not triangles:
        return []
    every = np.concatenate(triangles)
    size = float(np.linalg.norm(every.max(axis=0) - every.min(axis=0))) or 1.0
    quantum = size * 1e-6

    def key(point):
        return tuple(int(round(value / quantum)) for value in point)

    polygons = []
    for triangle in triangles:
        normal, area = plane_of(triangle)
        if normal is None or area <= 1e-9 * size * size:
            continue
        points = [np.array(point) for point in triangle]
        polygons.append({"points": points, "keys": [key(point) for point in points], "normal": normal,
                         "distance": float(np.dot(normal, points[0]))})
    if not polygons:
        raise ValueError(f"{relative}: the collision mesh has no triangle with an area")
    merged = True
    while merged:
        merged = False
        for first in range(len(polygons)):
            if polygons[first] is None:
                continue
            for second in range(first + 1, len(polygons)):
                a, b = polygons[first], polygons[second]
                if b is None or np.dot(a["normal"], b["normal"]) < NORMAL_DOT \
                        or abs(a["distance"] - b["distance"]) > PLANE_DISTANCE * size:
                    continue
                joined = merge(a["points"], b["points"], a["keys"], b["keys"])
                if joined is None or len(joined[0]) > MAX_CORNERS or not convex(joined[0], a["normal"]):
                    continue
                a["points"], a["keys"] = joined
                polygons[second] = None
                merged = True
    return [polygon["points"] for polygon in polygons if polygon is not None]


def remove_nodes(document, removed):
    """Drops the nodes and renumbers every reference to the others; meshes and materials only they used go too."""
    nodes = document.get("nodes", [])
    node_map = {}
    for index in range(len(nodes)):
        if index not in removed:
            node_map[index] = len(node_map)
    removed_meshes = {nodes[index]["mesh"] for index in removed if "mesh" in nodes[index]}
    document["nodes"] = [node for index, node in enumerate(nodes) if index not in removed]
    for node in document["nodes"]:
        if "children" in node:
            node["children"] = [node_map[child] for child in node["children"] if child in node_map]
            if not node["children"]:
                node.pop("children")
    for scene in document.get("scenes", []):
        scene["nodes"] = [node_map[index] for index in scene.get("nodes", []) if index in node_map]
    for skin in document.get("skins", []):
        if any(joint in removed for joint in skin["joints"]) or skin.get("skeleton") in removed:
            raise ValueError("a collision node is a joint of a skin")
        skin["joints"] = [node_map[joint] for joint in skin["joints"]]
        if "skeleton" in skin:
            skin["skeleton"] = node_map[skin["skeleton"]]
    for animation in document.get("animations", []):
        channels = []
        for channel in animation.get("channels", []):
            target = channel.get("target", {})
            if target.get("node") in removed:
                continue
            if "node" in target:
                target["node"] = node_map[target["node"]]
            channels.append(channel)
        animation["channels"] = channels
    # Meshes another node still draws, or a LOD chain names, stay.
    meshes = document.get("meshes", [])
    kept = {node["mesh"] for node in document["nodes"] if "mesh" in node}
    for mesh in meshes:
        for key in ("openyamm_lods", "openyamm_shadow_lods"):
            kept.update(mesh.get("extras", {}).get(key, []))
    dropped = removed_meshes - kept
    if dropped:
        mesh_map = {}
        for index in range(len(meshes)):
            if index not in dropped:
                mesh_map[index] = len(mesh_map)
        document["meshes"] = [mesh for index, mesh in enumerate(meshes) if index not in dropped]
        for node in document["nodes"]:
            if "mesh" in node:
                node["mesh"] = mesh_map[node["mesh"]]
        for mesh in document["meshes"]:
            for key in ("openyamm_lods", "openyamm_shadow_lods"):
                if key in mesh.get("extras", {}):
                    mesh["extras"][key] = [mesh_map[index] for index in mesh["extras"][key]]
    remove_unused_materials(document)


def remove_unused_materials(document):
    materials = document.get("materials", [])
    if not materials:
        return
    used = set()
    for mesh in document.get("meshes", []):
        for primitive in mesh["primitives"]:
            if "material" in primitive:
                used.add(primitive["material"])
            for mapping in primitive.get("extensions", {}).get("KHR_materials_variants", {}).get("mappings", []):
                used.add(mapping["material"])
    if len(used) == len(materials):
        return
    material_map = {}
    for index in range(len(materials)):
        if index in used:
            material_map[index] = len(material_map)
    document["materials"] = [material for index, material in enumerate(materials) if index in used]
    for mesh in document.get("meshes", []):
        for primitive in mesh["primitives"]:
            if "material" in primitive:
                primitive["material"] = material_map[primitive["material"]]
            for mapping in primitive.get("extensions", {}).get("KHR_materials_variants", {}).get("mappings", []):
                mapping["material"] = material_map[mapping["material"]]
    if not document["materials"]:
        document.pop("materials")


def extract_collision(document, binary, relative):
    """Moves the collision nodes' triangles into the asset extras as polygons; returns their count (0: none)."""
    nodes = collision_nodes(document)
    if not nodes:
        return 0
    polygons = polygons_of(triangles_of(document, binary, nodes, relative), relative)
    if len(polygons) > MAX_POLYGONS:
        raise ValueError(f"{relative}: the collision mesh has {len(polygons)} polygons after merging, more than "
                         f"{MAX_POLYGONS}; make it simpler")
    try:
        remove_nodes(document, nodes)
    except ValueError as error:
        raise ValueError(f"{relative}: {error}") from None
    extras = document.setdefault("asset", {}).setdefault("extras", {})
    extras[EXTRAS_KEY] = {"version": 1, "polygons": [
        [round(float(value), DIGITS) for point in polygon for value in point] for polygon in polygons]}
    return len(polygons)


def collision_problems(document):
    """What a cooked GLB's collision mesh breaks (tools/cook_models.py --verify)."""
    problems = [f"node {node.get('name')} is still in the cooked model" for node in document.get("nodes", [])
                if node.get("name", "").startswith(PREFIX)]
    collision = document.get("asset", {}).get("extras", {}).get(EXTRAS_KEY)
    if collision is None:
        return problems
    polygons = collision.get("polygons")
    if collision.get("version") != 1 or not isinstance(polygons, list) or not polygons:
        return problems + [f"{EXTRAS_KEY} needs version 1 and polygons"]
    if len(polygons) > MAX_POLYGONS:
        problems.append(f"{EXTRAS_KEY} has {len(polygons)} polygons, more than {MAX_POLYGONS}")
    for index, polygon in enumerate(polygons):
        if not isinstance(polygon, list) or len(polygon) % 3 or not 3 <= len(polygon) // 3 <= MAX_CORNERS:
            problems.append(f"{EXTRAS_KEY} polygon {index} is not 3 to {MAX_CORNERS} x, y, z corners")
    return problems
