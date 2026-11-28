#pragma once

#include "game/render/LiquidKind.h"

#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace OpenYAMM::Engine
{
class AssetFileSystem;
}

namespace OpenYAMM::Game
{
// One liquid of engine/liquids/liquids.yml: which terrain tiles and face textures it covers, and its colour.
struct LiquidDefinition
{
    std::string id;
    LiquidKind kind = LiquidKind::Water;
    // ABGR: the lit body tint of water and tar, the glow tint of lava.
    uint32_t colorAbgr = 0;
    bool appliesToTerrain = false;
    bool appliesToFaces = false;
    // Terrain edge tiles over this liquid draw their overlay above it, and its alpha is the liquid's coverage.
    bool terrainTransitionOverlay = false;
    std::vector<std::string> textureNames;
    std::vector<std::string> texturePrefixes;
    uint32_t requiredFaceAttributes = 0;
    // The worlds whose maps this liquid applies to; empty: every world. A world's own liquid is matched before the
    // shared ones, so it can give a shared tile or texture another look in that world alone.
    std::vector<std::string> worlds;
    // Shallow liquids are waded through: their terrain cells are never deep water for gameplay (no drowning, the
    // party and monsters walk in them, dropped items stay), whatever the tile table's water flag says.
    bool shallow = false;
    // A shallow liquid's share of the party's speed while it wades (wade_speed); 1: no slowdown.
    float wadeSpeed = 1.0f;
    // False: its surfaces never take a planar reflection, only the sky response (an opaque, matte liquid).
    bool reflects = true;
    // Faces of a liquid below 1 are see-through: drawn blended over the bed after the solid scene, the body at this
    // opacity and its reflections and highlights on top. 1: opaque, as before. Water and tar faces only.
    float opacity = 1.0f;
    // Lava faces indoors (opt-in; 0 keeps the shader's own look): `scale` multiplies the size of the lava pattern
    // (0.5 is half as large, for small pools), `crust` is the share (0-1) of the surface under dark crust plates
    // with glowing seams between them.
    float lavaPatternScale = 0.0f;
    float lavaCrust = 0.0f;
    // Lava faces indoors (opt-in; false keeps the shader's own palette): `tint: true` draws the cool troughs and the
    // hottest veins in shades of the liquid's colour instead of the stock dark red and orange-yellow (a green bile).
    bool lavaTinted = false;
};

// The ABGR tint a liquid's faces draw with: its colour, with its opacity in the alpha byte.
uint32_t liquidFaceColorAbgr(const LiquidDefinition &liquid);

class LiquidTable
{
public:
    bool loadFromYaml(const std::string &yamlText, std::string &errorMessage);
    // A world's own liquids file (worlds/<id>/liquids/liquids.yml, the same format): every entry applies to that
    // world alone (an entry without `worlds` gets it; one naming another world is refused) and is matched before the
    // engine file's entries for that world.
    bool appendWorldLiquids(const std::string &yamlText, const std::string &worldId, std::string &errorMessage);
    const LiquidDefinition *findMatch(std::string_view textureName, uint32_t faceAttributes, bool isTerrain) const;
    // The liquids that apply to one world's maps: that world's own first, then the shared ones in file order.
    LiquidTable forWorld(std::string_view worldId) const;
    bool hasShallowLiquids() const;

private:
    std::vector<LiquidDefinition> m_liquids;
};

// engine/liquids/liquids.yml with every mounted world's own liquids file, if it has one.
std::optional<LiquidTable> loadMountedLiquidTable(const Engine::AssetFileSystem &assetFileSystem,
    std::string &errorMessage);
}
