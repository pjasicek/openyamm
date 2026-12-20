#pragma once

#include "game/outdoor/OutdoorGeometryUtils.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <vector>

namespace OpenYAMM::Engine
{
class AssetFileSystem;
}

namespace OpenYAMM::Game
{
// A decoration model's collision mesh, for outdoor maps (`collision: mesh` in the decoration's model binding): low-poly
// polygons that the party, monsters, the path planner and missiles meet as they meet a BModel's faces (a gatehouse's
// walls, a bridge's deck, steps). Authored as mesh nodes named collision_* in the model's GLB; tools/cook_models.py
// keeps them out of the drawn meshes and writes their polygons, in the model's own space (glTF, +Y up, with the
// nodes' transforms applied), into the cooked GLB's asset extras:
//   "asset": {"extras": {"openyamm_collision": {"version": 1, "polygons": [[x, y, z, x, y, z, x, y, z, ...], ...]}}}
// Front faces (counter-clockwise seen from outside) face out: a missile meets a face from its front only.
constexpr const char *DecorationCollisionExtrasKey = "openyamm_collision";
constexpr size_t DecorationCollisionMaxPolygonsPerModel = 512;
constexpr size_t DecorationCollisionMaxPolygonsPerMap = 8192;
constexpr size_t DecorationCollisionMaxCorners = 32;

// The faces of a placed decoration's collision mesh take the model index OutdoorDecorationMeshModelBase + the map
// entity's index (no BModel index comes near it, and it stays within the path planner's source ids) and their
// polygon's index as their face index. Their model name is "collision:<decoration name>", as the hidden collision
// models Map Studio raises under `collision: model` decorations are named.
constexpr size_t OutdoorDecorationMeshModelBase = 0x60000;
constexpr size_t OutdoorDecorationMeshMaxEntities = 0x10000;

inline bool isOutdoorDecorationMeshModel(size_t bModelIndex)
{
    return bModelIndex >= OutdoorDecorationMeshModelBase
        && bModelIndex < OutdoorDecorationMeshModelBase + OutdoorDecorationMeshMaxEntities;
}

inline size_t outdoorDecorationMeshEntity(size_t bModelIndex)
{
    return bModelIndex - OutdoorDecorationMeshModelBase;
}

struct DecorationCollisionMesh
{
    // Asset space (glTF, +Y up), each polygon 3 to DecorationCollisionMaxCorners corners on one plane.
    std::vector<std::vector<std::array<float, 3>>> polygons;
    // The drawn meshes' lowest and highest Y in asset space: a binding's height scales the model by their difference,
    // as DecorationModelSet scales the drawn model by its bounds.
    float drawnLow = 0.0f;
    float drawnHigh = 0.0f;
};

// The collision mesh of a cooked GLB, from its bytes (the whole file, or its header and JSON chunk). Nullopt with the
// reason for: not a binary glTF, no collision mesh (the GLB was not cooked from a source with collision_* nodes),
// a malformed one, more than DecorationCollisionMaxPolygonsPerModel polygons, a degenerate polygon, a skinned or
// missing drawn mesh.
std::optional<DecorationCollisionMesh> readDecorationCollisionMesh(std::span<const uint8_t> glb, std::string &error);
// The same for a model in the asset file system; only its header and JSON chunk are read.
std::optional<DecorationCollisionMesh> readDecorationCollisionMesh(
    const Engine::AssetFileSystem &assets,
    const std::string &virtualPath,
    std::string &error);

// What is wrong with one collision polygon: fewer than 3 or more than DecorationCollisionMaxCorners corners, a corner
// that is not a finite number, no area, or corners off its plane. Empty when it is fine.
std::string decorationCollisionPolygonProblem(const std::vector<std::array<float, 3>> &polygon);

// The polygon type of a decoration collision face with this unit normal (map space, +Z up), as Map Studio types BModel
// faces, with the movement's walkable slope (OutdoorWalkableNormalZ) between floor and wall: a floor (3 level, 4
// sloped) when it faces up no steeper than the party can walk, a ceiling (5, 6) when it faces down, a wall (1)
// otherwise.
uint8_t outdoorDecorationPolygonType(const bx::Vec3 &normal);

// The mesh placed by a decoration's placement matrix (column-major, asset space to map space, as
// Engine::composeModelTransform makes it for DecorationModelSet) as faces of map entity entityIndex, appended to faces.
// Polygons the placement flattens to no area are left out.
void appendOutdoorDecorationMeshFaces(
    const DecorationCollisionMesh &mesh,
    const std::array<float, 16> &placement,
    size_t entityIndex,
    const std::string &decorationName,
    std::vector<OutdoorFaceGeometryData> &faces);

// Sets or clears Untouchable on the faces of decoration collision meshes (faces[first..]) whose entity hiddenEntities
// marks: a hidden decoration (its decor var cleared, an event hid it) neither blocks nor carries. True when a face
// changed.
bool applyHiddenDecorationMeshFaces(
    std::vector<OutdoorFaceGeometryData> &faces,
    size_t first,
    const std::vector<bool> &hiddenEntities);
}
