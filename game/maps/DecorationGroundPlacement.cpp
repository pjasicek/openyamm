#include "game/maps/DecorationGroundPlacement.h"

#include <yaml-cpp/yaml.h>

#include <cmath>
#include <numbers>

namespace OpenYAMM::Game
{
float decorationPlacementRandom(int x, int y, uint32_t salt)
{
    uint32_t hash = uint32_t(x) * 0x9e3779b1u ^ uint32_t(y) * 0x85ebca77u ^ salt * 0xc2b2ae3du;
    hash ^= hash >> 15;
    hash *= 0x2c1b3c6du;
    hash ^= hash >> 12;
    hash *= 0x297a2d39u;
    hash ^= hash >> 15;
    return float(hash & 0xffffffu) / float(0x1000000u);
}

float decorationHeightJitter(const DecorationGroundPlacement &placement, int x, int y)
{
    return 1.0f + placement.heightJitter * (2.0f * decorationPlacementRandom(x, y, 1) - 1.0f);
}

std::array<double, 16> decorationGroundMatrix(const DecorationGroundPlacement &placement, double modelHeight, double x,
    double y, double z, double facingDegrees)
{
    const int spotX = int(x);
    const int spotY = int(y);
    const double scale = double(placement.height) / modelHeight * decorationHeightJitter(placement, spotX, spotY);
    const double yaw = (placement.randomYaw
        ? double(decorationPlacementRandom(spotX, spotY, 2)) * 2.0 * std::numbers::pi
        : facingDegrees * std::numbers::pi / 180.0) + double(placement.yawOffset);
    const double cosine = std::cos(yaw);
    const double sine = std::sin(yaw);
    // Columns: where asset +x (mirrored to map -x), +y (up) and +z (forward, map +y) go, then the position.
    return {
        -scale * cosine, -scale * sine, 0.0, 0.0,
        0.0, 0.0, scale, 0.0,
        -scale * sine, scale * cosine, 0.0, 0.0,
        x, y, z + double(placement.zOffset), 1.0,
    };
}

std::array<float, 16> decorationGroundPlacement(const DecorationGroundPlacement &placement, double modelHeight, double x,
    double y, double z, double facingDegrees)
{
    const std::array<double, 16> matrix = decorationGroundMatrix(placement, modelHeight, x, y, z, facingDegrees);
    std::array<float, 16> result = {};

    for (size_t index = 0; index < matrix.size(); ++index)
    {
        result[index] = float(matrix[index]);
    }

    return result;
}

bool decorationGroundPlacementOf(const YAML::Node &entry, DecorationGroundPlacement &placement, std::string &error)
{
    try
    {
        placement.height = entry["height"].as<float>(0.0f);
        placement.heightJitter = entry["height_jitter"].as<float>(0.0f);
        const std::string yaw = entry["yaw"].as<std::string>("random");
        placement.randomYaw = yaw == "random";
        placement.yawOffset = entry["yaw_offset"].as<float>(0.0f);
        placement.zOffset = entry["z_offset"].as<float>(0.0f);

        if (yaw != "random" && yaw != "facing")
        {
            error = "decoration model yaw must be random or facing";
            return false;
        }
    }
    catch (const YAML::Exception &exception)
    {
        error = "decoration model placement: " + std::string(exception.what());
        return false;
    }

    if (!std::isfinite(placement.height) || placement.height <= 0.0f || !(placement.heightJitter >= 0.0f)
        || placement.heightJitter >= 1.0f || !std::isfinite(placement.yawOffset) || !std::isfinite(placement.zOffset))
    {
        error = "invalid decoration model placement (height above 0, height_jitter from 0 to below 1)";
        return false;
    }

    return true;
}
}
