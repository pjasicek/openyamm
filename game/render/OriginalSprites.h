#pragma once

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
class SpriteFrameTable;

// The original MM6-MM8 monster sprites (docs/ORIGINAL_SPRITES.md): indexed atlases, one per creature family. X1 holds the
// games' own bitmaps (tools/cook_original_sprites.py), X2 the same frames at twice the resolution
// (level_generation/creatures/sprite_x2_structural). Off draws the 3D models.
enum class OriginalSpriteSet : uint8_t
{
    Off,
    X1,
    X2,
};

// The setting's value: off, x1 or x2.
std::string_view originalSpriteSetId(OriginalSpriteSet set);
std::optional<OriginalSpriteSet> parseOriginalSpriteSet(std::string_view id);
// Whether an atlas folder belongs to either set.
bool isOriginalSpriteFolder(std::string_view folder);

bool originalSpritesInstalled(const Engine::AssetFileSystem &assets);
// The folder of a family's atlas, ending in a slash. Both sets hold the same families, frames and palettes; Off, whose
// sprites show only where models are disabled for debugging, reads X1.
std::string originalSpriteAtlasFolder(const std::string &family, OriginalSpriteSet set);
// The internal names of the monsters whose every action the atlases hold; empty without the content.
std::vector<std::string> loadOriginalSpriteMonsters(const Engine::AssetFileSystem &assets);
// The family of an MM7 or MM8 monster bitmap: its monster number (m278aa: m278, 7m452da0: 7m452).
std::optional<std::string> originalSpriteFamily(std::string_view textureName);
// Points the table's MM7 and MM8 monster frames at the installed atlases (MM6's frames name theirs already); does
// nothing without the content.
void useOriginalSpriteAtlases(const Engine::AssetFileSystem &assets, SpriteFrameTable &frames);
}
