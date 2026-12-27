#include "game/render/OriginalSprites.h"

#include "engine/AssetFileSystem.h"
#include "game/tables/SpriteTables.h"

#include <yaml-cpp/yaml.h>

#include <cctype>
#include <exception>
#include <iostream>
#include <unordered_map>

namespace OpenYAMM::Game
{
namespace
{
constexpr std::string_view X1Folder = "engine/original_sprites/";
constexpr std::string_view X2Folder = "engine/original_sprites_x2/";

// One list for both sets.
std::string indexPath()
{
    return std::string(X1Folder) + "index.yml";
}
}

std::string_view originalSpriteSetId(OriginalSpriteSet set)
{
    return set == OriginalSpriteSet::X2 ? "x2" : set == OriginalSpriteSet::X1 ? "x1" : "off";
}

std::optional<OriginalSpriteSet> parseOriginalSpriteSet(std::string_view id)
{
    for (const OriginalSpriteSet set : {OriginalSpriteSet::Off, OriginalSpriteSet::X1, OriginalSpriteSet::X2})
    {
        if (id == originalSpriteSetId(set))
        {
            return set;
        }
    }
    return std::nullopt;
}

bool isOriginalSpriteFolder(std::string_view folder)
{
    return folder.starts_with(X1Folder) || folder.starts_with(X2Folder);
}

bool originalSpritesInstalled(const Engine::AssetFileSystem &assets)
{
    return assets.exists(indexPath());
}

std::string originalSpriteAtlasFolder(const std::string &family, OriginalSpriteSet set)
{
    return std::string(set == OriginalSpriteSet::X2 ? X2Folder : X1Folder) + "atlases/" + family + "/";
}

std::vector<std::string> loadOriginalSpriteMonsters(const Engine::AssetFileSystem &assets)
{
    if (!originalSpritesInstalled(assets))
    {
        return {};
    }
    try
    {
        const std::optional<std::string> text = assets.readTextFile(indexPath());
        const YAML::Node index = YAML::Load(text.value_or(std::string()));
        if (index["schema"].as<int>() == 1)
        {
            return index["monsters"].as<std::vector<std::string>>();
        }
        std::cerr << "Original sprites: " << indexPath() << " has another schema; monsters stay 3D\n";
    }
    catch (const std::exception &exception)
    {
        std::cerr << "Original sprites: " << indexPath() << ": " << exception.what() << "; monsters stay 3D\n";
    }
    return {};
}

std::optional<std::string> originalSpriteFamily(std::string_view textureName)
{
    const size_t letter = textureName.starts_with('7') ? 1 : 0;
    if (textureName.size() < letter + 4 || std::tolower(uint8_t(textureName[letter])) != 'm')
    {
        return std::nullopt;
    }
    std::string family;
    for (const char character : textureName.substr(0, letter + 4))
    {
        family += char(std::tolower(uint8_t(character)));
    }
    for (size_t digit = letter + 1; digit < family.size(); ++digit)
    {
        if (std::isdigit(uint8_t(family[digit])) == 0)
        {
            return std::nullopt;
        }
    }
    return family;
}

void useOriginalSpriteAtlases(const Engine::AssetFileSystem &assets, SpriteFrameTable &frames)
{
    if (!originalSpritesInstalled(assets))
    {
        return;
    }
    std::unordered_map<std::string, bool> packed;
    frames.useAtlases([&](const std::string &textureName) -> std::optional<std::string>
    {
        const std::optional<std::string> family = originalSpriteFamily(textureName);
        if (!family)
        {
            return std::nullopt;
        }
        const auto [known, added] = packed.try_emplace(*family);
        if (added)
        {
            known->second = assets.exists(originalSpriteAtlasFolder(*family, OriginalSpriteSet::X1) + "manifest.json");
        }
        return known->second ? family : std::nullopt;
    });
}
}
