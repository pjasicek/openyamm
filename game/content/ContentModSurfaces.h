#pragma once

#include "engine/AssetScaleTier.h"
#include "engine/ImageAssetLoader.h"
#include "engine/render/CookedTextureHeader.h"

#include <bit>
#include <array>
#include <map>
#include <span>
#include <string>

namespace OpenYAMM::Game
{
inline constexpr std::array<const char *, 3> ContentModSurfaceFolders = {
    "assets/textures", "assets/textures_x2", "assets/textures_x4"};

inline bool isContentModSurface(const std::string &path)
{
    const size_t slash = path.rfind('/');
    return path.substr(0, slash) == "assets/textures_x4" && (path.ends_with(".png") || path.ends_with(".oytex"));
}

// A BLV face has ten bytes for the stem. Keep a short namespace even for a long mod id, and check
// uniqueness across the whole selection. All tiers must describe the same UV space.
class ContentModSurfaces
{
public:
    std::string add(const std::string &mod, const std::string &path, std::span<const uint8_t> header)
    {
        const size_t start = path.rfind('/') + 1;
        const std::string stem = path.substr(start, path.rfind('.') - start);
        const std::string prefix = mod.substr(0, 4) + "_";
        if (stem.size() > 10 || stem.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_") != std::string::npos
            || ((!stem.starts_with(prefix) || stem.size() == prefix.size())
                && (!stem.starts_with(mod + "_") || stem.size() == mod.size() + 1)))
        {
            return "use " + prefix + "<name> or " + mod + "_<name>, up to 10 letters, digits and underscores";
        }

        std::optional<std::array<int, 2>> size;
        if (path.ends_with(".oytex"))
        {
            size = Engine::readCookedTextureSize(header);
        }
        else if (header.size() >= 33 && header.front() == 0x89)
        {
            if (const auto dimensions = Engine::readImageDimensions(header))
            {
                size = {dimensions->width, dimensions->height};
            }
        }
        const int scale = Engine::assetScaleTierFactor(Engine::assetScaleTierFromResolvedPath(path));
        const auto valid = [scale](int n)
        {
            return n >= 2 * scale && n <= Engine::CookedTextureSizeLimit && std::has_single_bit(unsigned(n));
        };
        if (!size || !valid((*size)[0]) || !valid((*size)[1]))
        {
            return "invalid surface header or dimensions (use powers of two from " + std::to_string(2 * scale)
                + " to 8192)";
        }
        const std::array<int, 2> logical = {(*size)[0] / scale, (*size)[1] / scale};
        const auto [known, added] = m_surfaces.emplace(stem, std::make_pair(mod, logical));
        if (!added && known->second.first != mod)
        {
            return "surface name already used by " + known->second.first;
        }
        if (known->second.second != logical)
        {
            return "logical dimensions disagree across tiers";
        }
        return {};
    }

private:
    std::map<std::string, std::pair<std::string, std::array<int, 2>>> m_surfaces;
};
}
