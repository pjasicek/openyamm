#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>

namespace OpenYAMM::Game
{
// The world point at a given depth through an animated hand or weapon (normalized screen x right, y up).
inline std::array<float, 3> viewModelWorldPoint(std::array<float, 2> screen, float distance,
    std::array<float, 3> eye, float yaw, float pitch, float aspect, float verticalFovDegrees)
{
    const float cosPitch = std::cos(pitch);
    const float sinPitch = std::sin(pitch);
    const float cosYaw = std::cos(yaw);
    const float sinYaw = std::sin(yaw);
    const float halfVerticalTan = std::tan(verticalFovDegrees * std::numbers::pi_v<float> / 360.0f);
    const float halfHorizontalTan = halfVerticalTan * std::max(0.1f, aspect);
    const float across = screen[0] * halfHorizontalTan * distance;
    const float lift = screen[1] * halfVerticalTan * distance;
    return {
        eye[0] + cosYaw * cosPitch * distance + sinYaw * across - cosYaw * sinPitch * lift,
        eye[1] + sinYaw * cosPitch * distance - cosYaw * across - sinYaw * sinPitch * lift,
        eye[2] + sinPitch * distance + cosPitch * lift,
    };
}
}
