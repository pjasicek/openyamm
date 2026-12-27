#include "game/render/OriginalSprites.h"
#include "engine/AssetFileSystem.h"
#include "engine/SpriteAtlas.h"
#include "engine/TextTable.h"
#include "game/StringUtils.h"
#include "game/tables/MonsterTable.h"
#include "game/tables/SpriteTables.h"
#include "tests/TestTempPath.h"

#include <doctest/doctest.h>
#include <yaml-cpp/yaml.h>

#include <filesystem>
#include <fstream>
#include <optional>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

using namespace OpenYAMM;

namespace
{
void write(const std::filesystem::path &path, const std::string &text)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream(path) << text;
}

std::vector<std::vector<std::string>> tableRows(const std::string &text)
{
    const std::optional<Engine::TextTable> table = Engine::TextTable::parseTabSeparated(text);
    REQUIRE(table);
    std::vector<std::vector<std::string>> rows;
    for (size_t index = 0; index < table->getRowCount(); ++index)
    {
        rows.push_back(table->getRow(index));
    }
    return rows;
}

// flags as the native tables have them: Mirror5-7 draw 3, 2 and 1 turned around.
const std::string Frames = R"(sprites:
  - sprite_id: 10
    sprite_name: walk
    animation_length_raw: 2
    frames: [{texture_name: m278aa, frame_length_raw: 2, flags: [First, Mirror5, Mirror6, Mirror7], palette_id: 279}]
  - sprite_id: 11
    sprite_name: dead
    animation_length_raw: 2
    frames: [{texture_name: 7M452DA0, frame_length_raw: 2, flags: [First, Mirror5], palette_id: 393}]
  - sprite_id: 12
    sprite_name: other
    animation_length_raw: 2
    frames: [{texture_name: m999aa, frame_length_raw: 2, flags: [First], palette_id: 1}]
  - sprite_id: 13
    sprite_name: tree
    animation_length_raw: 2
    frames: [{texture_name: tree01, frame_length_raw: 2, flags: [First, Image1], palette_id: 1}]
)";

}

TEST_CASE("Original sprite families are the monster number of an MM7 or MM8 bitmap")
{
    CHECK(Game::originalSpriteFamily("m278aa") == "m278");
    CHECK(Game::originalSpriteFamily("7M452DA0") == "7m452");
    CHECK_FALSE(Game::originalSpriteFamily("m27"));
    CHECK_FALSE(Game::originalSpriteFamily("tree01"));
    CHECK_FALSE(Game::originalSpriteFamily("mfoo12"));
    CHECK_FALSE(Game::originalSpriteFamily(""));
}

TEST_CASE("Original sprite atlases take over the installed families' frames and show the same pictures")
{
    const std::filesystem::path root = Tests::processTempPath("openyamm-original-sprites");
    const std::filesystem::path assets = root / "assets_dev";
    write(assets / "engine/world.txt", "x");
    std::string error;
    Game::SpriteFrameTable native;
    REQUIRE_MESSAGE(native.loadFromYaml(Frames, error), error);
    {
        Engine::AssetFileSystem fs;
        REQUIRE(fs.initialize(root, assets, Engine::AssetScaleTier::X1,
            Engine::createUniformAssetScaleProfile(Engine::AssetScaleTier::X1), "mm8", {}));
        // Not installed: nothing changes.
        Game::SpriteFrameTable table = native;
        Game::useOriginalSpriteAtlases(fs, table);
        CHECK(table.getFrame(10, 0)->textureName == native.getFrame(10, 0)->textureName);
        CHECK(Game::loadOriginalSpriteMonsters(fs).empty());
    }
    write(assets / "engine/original_sprites/index.yml", "schema: 1\nmonsters: [Goblin A, Boar B]\n");
    write(assets / "engine/original_sprites/atlases/m278/manifest.json", "{}");
    write(assets / "engine/original_sprites/atlases/7m452/manifest.json", "{}");
    Engine::AssetFileSystem fs;
    REQUIRE(fs.initialize(root, assets, Engine::AssetScaleTier::X1,
        Engine::createUniformAssetScaleProfile(Engine::AssetScaleTier::X1), "mm8", {}));
    CHECK(Game::loadOriginalSpriteMonsters(fs) == std::vector<std::string>{"Goblin A", "Boar B"});
    Game::SpriteFrameTable table = native;
    Game::useOriginalSpriteAtlases(fs, table);
    // Doing it again (a family loaded later) changes nothing more.
    Game::useOriginalSpriteAtlases(fs, table);
    for (const auto &[sprite, package] : {std::pair<uint16_t, std::string>{10, "atlas:m278/"}, {11, "atlas:7m452/"},
             {12, ""}, {13, ""}})
    {
        for (int octant = 0; octant < 8; ++octant)
        {
            const Game::ResolvedSpriteTexture before =
                Game::SpriteFrameTable::resolveTexture(*native.getFrame(sprite, 0), octant);
            const Game::ResolvedSpriteTexture after =
                Game::SpriteFrameTable::resolveTexture(*table.getFrame(sprite, 0), octant);
            CHECK(after.textureName == package + before.textureName);
            CHECK(after.mirrored == before.mirrored);
        }
    }
    std::filesystem::remove_all(root);
}

TEST_CASE("The packed original sprites hold every frame and palette the MM7 and MM8 tables ask for")
{
    const std::filesystem::path source = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem fs;
    REQUIRE(fs.initialize(source, source / "assets_dev", Engine::AssetScaleTier::X1,
        Engine::createUniformAssetScaleProfile(Engine::AssetScaleTier::X1), "mm8", {}));
    if (!Game::originalSpritesInstalled(fs))
    {
        return;
    }
    CHECK(Game::loadOriginalSpriteMonsters(fs).size() > 600);
    Game::MonsterTable monsters;
    REQUIRE(monsters.loadEntriesFromRows(tableRows(*fs.readTextFile("engine/data_tables/monster_descriptors.txt"))));
    const std::vector<std::string> listed = Game::loadOriginalSpriteMonsters(fs);
    const std::unordered_set<std::string> names(listed.begin(), listed.end());
    // The sprites of the listed monsters' actions, in lower case as the frame tables have them.
    std::unordered_set<std::string> wanted;
    for (const Game::MonsterEntry &monster : monsters.getEntries())
    {
        for (const std::string &sprite : monster.spriteNames)
        {
            if (names.contains(monster.internalName) && !sprite.empty())
            {
                wanted.insert(Game::toLowerCopy(sprite));
            }
        }
    }
    const size_t total = wanted.size();
    std::unordered_map<std::string, Engine::SpriteAtlas> atlases;
    size_t frames = 0;
    size_t missing = 0;
    const std::string folder = "engine/rendering/sprite_frames/monsters/";
    for (const std::string &file : fs.enumerate(folder))
    {
        const std::optional<std::string> text = fs.readTextFile(folder + file);
        if (!text || !file.ends_with(".yml"))
        {
            continue;
        }
        Game::SpriteFrameTable table;
        std::string error;
        REQUIRE_MESSAGE(table.loadFromYaml(*text, error), error);
        Game::useOriginalSpriteAtlases(fs, table);
        for (const YAML::Node &sprite : YAML::Load(*text)["sprites"])
        {
            if (!wanted.contains(sprite["sprite_name"].as<std::string>()))
            {
                continue;   // no listed monster shows it
            }
            wanted.erase(sprite["sprite_name"].as<std::string>());
            const uint16_t id = sprite["sprite_id"].as<uint16_t>();
            for (size_t index = 0; index < sprite["frames"].size(); ++index)
            {
                const Game::SpriteFrameEntry *pFrame = table.getFrame(uint16_t(id + index), 0);
                const std::optional<Engine::SpriteAtlasReference> reference = pFrame == nullptr ? std::nullopt
                    : Engine::parseSpriteAtlasReference(Game::SpriteFrameTable::resolveTexture(*pFrame, 0).textureName);
                if (!reference)
                {
                    continue;
                }
                const auto [atlas, added] = atlases.try_emplace(reference->package);
                if (added)
                {
                    const std::optional<std::string> manifest =
                        fs.readTextFile(Game::originalSpriteAtlasFolder(reference->package,
                            Game::OriginalSpriteSet::X1) + "manifest.json");
                    if (!manifest)
                    {
                        continue;   // an MM6 atlas of a monster the pack leaves out
                    }
                    const std::optional<Engine::SpriteAtlas> parsed = Engine::SpriteAtlas::parse(*manifest, error);
                    REQUIRE_MESSAGE(parsed, error);
                    atlas->second = *parsed;
                }
                for (int octant = 0; octant < 8 && !atlas->second.pages.empty(); ++octant)
                {
                    const std::string name = Engine::parseSpriteAtlasReference(
                        Game::SpriteFrameTable::resolveTexture(*pFrame, octant).textureName)->frame;
                    ++frames;
                    if (!atlas->second.frames.contains(name) || !atlas->second.variants.contains(pFrame->paletteId))
                    {
                        ++missing;
                        INFO(file << " " << pFrame->spriteName << " " << name << " palette " << pFrame->paletteId);
                        CHECK_MESSAGE(missing > 20, "not packed");
                    }
                }
            }
        }
    }
    MESSAGE(frames << " views, " << missing << " missing");
    CHECK(frames > 10000);
    // MM6's sprites are in the common table, not here.
    MESSAGE(total << " sprites, " << wanted.size() << " outside the MM7 and MM8 tables");
    CHECK(missing == 0);
}

TEST_CASE("The 2x original sprites hold the same creatures, frames, palettes and places as the original bitmaps")
{
    const std::filesystem::path source = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem fs;
    REQUIRE(fs.initialize(source, source / "assets_dev", Engine::AssetScaleTier::X1,
        Engine::createUniformAssetScaleProfile(Engine::AssetScaleTier::X1), "mm8", {}));
    const std::vector<std::string> families = fs.enumerate("engine/original_sprites/atlases");
    CHECK(families.size() > 150);
    CHECK(fs.enumerate("engine/original_sprites_x2/atlases") == families);
    for (const std::string &family : families)
    {
        CAPTURE(family);
        std::vector<Engine::SpriteAtlas> sets;
        for (const Game::OriginalSpriteSet set : {Game::OriginalSpriteSet::X1, Game::OriginalSpriteSet::X2})
        {
            const std::optional<std::string> manifest =
                fs.readTextFile(Game::originalSpriteAtlasFolder(family, set) + "manifest.json");
            REQUIRE(manifest);
            std::string error;
            const std::optional<Engine::SpriteAtlas> atlas = Engine::SpriteAtlas::parse(*manifest, error);
            REQUIRE_MESSAGE(atlas, error);
            sets.push_back(*atlas);
        }
        CHECK(sets[0].pixelsPerLogicalPixel == 1);
        CHECK(sets[1].pixelsPerLogicalPixel == 2);
        CHECK(sets[0].logicalCanvas == sets[1].logicalCanvas);
        CHECK(sets[0].logicalPivot == sets[1].logicalPivot);
        size_t different = sets[0].frames.size() != sets[1].frames.size()
            || sets[0].variants.size() != sets[1].variants.size();
        for (const auto &[name, frame] : sets[0].frames)
        {
            different += !sets[1].frames.contains(name);
        }
        for (const auto &[variant, appearance] : sets[0].variants)
        {
            different += !sets[1].variants.contains(variant);
        }
        CHECK(different == 0);
    }
}

TEST_CASE("The original sprite sets are named off, x1 and x2")
{
    using Game::OriginalSpriteSet;
    for (const OriginalSpriteSet set : {OriginalSpriteSet::Off, OriginalSpriteSet::X1, OriginalSpriteSet::X2})
    {
        CHECK(Game::parseOriginalSpriteSet(Game::originalSpriteSetId(set)) == set);
    }
    CHECK_FALSE(Game::parseOriginalSpriteSet("true"));
    CHECK(Game::isOriginalSpriteFolder(Game::originalSpriteAtlasFolder("m278", OriginalSpriteSet::X1)));
    CHECK(Game::isOriginalSpriteFolder(Game::originalSpriteAtlasFolder("m278", OriginalSpriteSet::X2)));
    CHECK_FALSE(Game::isOriginalSpriteFolder("engine/sprites_new/m278/"));
}
