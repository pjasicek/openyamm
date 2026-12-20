#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <string>

namespace YAML
{
class Node;
}

namespace OpenYAMM::Game
{
// How a binding of decorations.yml places a model standing on the ground (not wall-mounted): its height, height_jitter,
// yaw (random or facing), yaw_offset and z_offset. DecorationModelSet draws the model so; a `collision: mesh`
// binding's collision mesh (MapAssetLoader) and Map Studio's finishing audit place the mesh the same way.
struct DecorationGroundPlacement
{
    float height = 0.0f;
    float heightJitter = 0.0f;
    bool randomYaw = true;
    float yawOffset = 0.0f;
    float zOffset = 0.0f;
};

// A binding's ground placement fields, checked (height above 0, height_jitter from 0 to below 1, yaw random or facing,
// finite offsets). False with the reason (without the decoration's name).
bool decorationGroundPlacementOf(const YAML::Node &entry, DecorationGroundPlacement &placement, std::string &error);

// A placement's pseudo-random number in [0, 1) for a map position (salt 1: height jitter, 2: yaw, 3: swing phase,
// 4: idle phase).
float decorationPlacementRandom(int x, int y, uint32_t salt);

// The jitter factor of a placement's scale (1 without height_jitter).
float decorationHeightJitter(const DecorationGroundPlacement &placement, int x, int y);

// The model matrix (column-major, asset space to map space, as Engine::composeModelTransform of
// Engine::gltfModelPlacement makes it: glTF +y up becomes map +z, +z forward map +y turned by the yaw) of a ground
// placement of a model whose asset bounds are modelHeight tall (asset +y), at map x, y and z (the binding's z_offset is
// added), facing facingDegrees when the binding's yaw is facing; the random yaw and jitter come from int(x), int(y).
// In double precision (Map Studio places collision triangles with it) and as the renderer's float matrix.
std::array<double, 16> decorationGroundMatrix(const DecorationGroundPlacement &placement, double modelHeight, double x,
    double y, double z, double facingDegrees);
std::array<float, 16> decorationGroundPlacement(const DecorationGroundPlacement &placement, double modelHeight, double x,
    double y, double z, double facingDegrees);
}
