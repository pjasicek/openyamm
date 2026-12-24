#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <span>
#include <string_view>
#include <vector>

namespace OpenYAMM::Game
{
// world.yml backFaceCulling: which BModel and BLV faces the renderers draw from their front side only
// (docs/BACK_FACE_CULLING.md). The original MM6-MM8 engines drew every face from its front only, and some content
// relies on it: The Windling's bulwarks (MM8 out01) are two faces back to back in one plane with different textures,
// which z-fight when both sides are drawn. Decided once per map load; the draw groups carry the result.
enum class BackFaceCulling : uint8_t
{
    // Both sides of every face (the default: MM9, Xeen, Hesper and studio worlds).
    Off,
    // Only faces with a coplanar, opposite-facing, overlapping twin: the hidden side of a back-to-back pair.
    Twins,
    // Every eligible face, as the original engines.
    Original,
};

std::optional<BackFaceCulling> parseBackFaceCulling(std::string_view text);
std::string_view backFaceCullingName(BackFaceCulling mode);

// A face for the culling decision: its corners in winding order (the renderers fan them from the first corner, and
// the front is the side the winding turns counter-clockwise for).
struct BackFaceCullingFace
{
    std::vector<std::array<float, 3>> points;
    // False for faces drawn by passes of their own or never culled: portals, translucent faces, liquids, sky and
    // terrain faces, faces without a texture.
    bool eligible = true;
    // The plane normal the map file stores, when it has one. The original engines took the front from it; a face
    // whose winding turns the other way is never culled (the GPU would hide the side the original showed).
    std::optional<std::array<float, 3>> storedNormal;
};

// Per face, 1 when another face lies in its plane facing the other way and overlapping it (corners within
// TwinPlaneSlack of each other's plane, normals opposite within TwinMaxAngleDegrees, a shared area of at least
// TwinMinOverlapShare of the smaller face and TwinMinOverlapArea square units). Ineligible faces count as twins of
// others but are never marked themselves.
constexpr float TwinPlaneSlack = 1.0f;
constexpr float TwinMaxAngleDegrees = 1.0f;
constexpr float TwinMinOverlapShare = 0.01f;
constexpr float TwinMinOverlapArea = 4.0f;
// With a slab thickness, also 1 for a face backed by a thin slab's other side: faces turned the other way, at most
// slabThickness behind it, that together cover at least SlabMinCover of it. Nothing shows through between the two, and
// drawn from both sides they would fight over the depth buffer far away.
constexpr float SlabMinCover = 0.5f;
std::vector<uint8_t> findBackToBackTwins(std::span<const BackFaceCullingFace> faces, float slabThickness = 0.0f);

// Per face, 1 when the renderers cull its back under the mode: Original every eligible face, Twins only eligible
// faces with a twin (or, with a slab thickness, a slab's other side) behind them, Off none; never a face whose winding
// disagrees with its stored normal. A face whose texture has see-through texels is still drawn from both sides: the
// draw groups check that with the texture they bind.
std::vector<uint8_t> backCulledFaces(
    BackFaceCulling mode, std::span<const BackFaceCullingFace> faces, float slabThickness = 0.0f);

// The area two convex polygons share in the plane of the first (a non-convex first polygon clips by its convex
// hull's edges where they turn the same way, an approximation). Points are 3D; the second polygon is projected.
float sharedPlanarArea(std::span<const std::array<float, 3>> first, std::span<const std::array<float, 3>> second);
}
