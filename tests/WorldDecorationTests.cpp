#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/WorldDecorations.h"
#include "game/data/GameDataLoader.h"
#include "game/maps/DecorationModelManifest.h"
#include "game/outdoor/OutdoorMapData.h"
#include "game/tables/SpriteTables.h"

#include <doctest/doctest.h>
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>

namespace
{
using Rows = std::vector<std::vector<std::string>>;

std::vector<std::string> decorationRow(uint32_t number, const std::string &name, uint16_t spriteId)
{
    return {std::to_string(number), name, "null", "0", "16", "32", "0", "0", "0", "0", "0", "0",
        std::to_string(spriteId), "-"};
}

Rows engineRows()
{
    return {
        {"Decoration Data", "", "", "Descriptor"},
        {"#", "InternalName", "Hint", "Type", "Radius", "Height", "LightRadius", "LightRed", "LightGreen",
            "LightBlue", "SoundId", "Flags", "SpriteId", "Comments", "MapAliases"},
        decorationRow(1, "null", 0),
        decorationRow(2, "barrel", 10),
        decorationRow(3, "tree", 11),
    };
}

OpenYAMM::Game::WorldDecorationRows worldRows(const Rows &rows, uint32_t begin = 2001, uint32_t end = 2999)
{
    return {"custom", {"decorations", begin, end}, rows};
}

std::string tableText(const Rows &rows)
{
    std::string text;

    for (const std::vector<std::string> &row : rows)
    {
        for (size_t index = 0; index < row.size(); ++index)
        {
            text += (index == 0 ? "" : "\t") + row[index];
        }

        text += "\n";
    }

    return text;
}

std::filesystem::path makeTemporaryRoot()
{
    const uint64_t tickCount = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    return std::filesystem::temp_directory_path() / ("openyamm_world_decorations_" + std::to_string(tickCount));
}

void writeTextFile(const std::filesystem::path &path, const std::string &contents)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << contents;
}

const std::string WorldManifestWithDecorations =
    "id: custom\n"
    "idRanges:\n"
    "  decorations:\n"
    "    begin: 2001\n"
    "    end: 2999\n"
    "tableContributions:\n"
    "  - table: decorations\n"
    "    idDomain: decorations\n"
    "    mode: append\n"
    "    path: data_tables/decoration_data.txt\n";
}

TEST_CASE("decoration rows a mod appends below a world's range are sorted into place")
{
    // A named mod's row 1901 appended after a world's 2001 and 2003 (issue 69).
    const Rows world = {{"#", "InternalName"}, decorationRow(2001, "custom_book", 24801),
        decorationRow(2003, "custom_well", 24802)};
    const OpenYAMM::Game::WorldDecorationRows contribution = worldRows(world);
    Rows composed;
    std::string error;
    REQUIRE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &contribution, composed, error));
    composed.push_back(decorationRow(1901, "mod_fire_bowl", 24900));

    OpenYAMM::Game::DecorationTable unsorted;
    CHECK_FALSE(unsorted.loadRows(composed));

    OpenYAMM::Game::sortDecorationRowsByNumber(composed);
    CHECK_EQ(composed[0][0], "Decoration Data");
    CHECK_EQ(composed[1][0], "#");

    OpenYAMM::Game::DecorationTable table;
    REQUIRE(table.loadRows(composed));
    REQUIRE(table.get(1900) != nullptr);
    CHECK_EQ(table.get(1900)->internalName, "mod_fire_bowl");
    REQUIRE(table.get(2000) != nullptr);
    CHECK_EQ(table.get(2000)->internalName, "custom_book");
    REQUIRE(table.get(1) != nullptr);
    CHECK_EQ(table.get(1)->internalName, "barrel");
}

TEST_CASE("world decoration rows follow the engine rows; the numbers between are no decoration")
{
    const Rows world = {{"#", "InternalName"}, decorationRow(2001, "custom_book", 24801),
        decorationRow(2003, "custom_well", 24802)};
    const OpenYAMM::Game::WorldDecorationRows contribution = worldRows(world);
    Rows composed;
    std::string error;
    REQUIRE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &contribution, composed, error));
    CHECK(error.empty());
    CHECK_EQ(composed.size(), engineRows().size() + 2);

    OpenYAMM::Game::DecorationTable table;
    REQUIRE(table.loadRows(composed));
    REQUIRE(table.get(1) != nullptr);
    CHECK_EQ(table.get(1)->internalName, "barrel");
    CHECK(table.get(3) == nullptr);
    CHECK(table.get(1999) == nullptr);
    REQUIRE(table.get(2000) != nullptr);
    CHECK_EQ(table.get(2000)->internalName, "custom_book");
    CHECK_EQ(table.get(2000)->spriteId, 24801);
    CHECK(table.get(2001) == nullptr);
    REQUIRE(table.get(2002) != nullptr);
    CHECK_EQ(table.get(2002)->internalName, "custom_well");
    CHECK(table.get(2003) == nullptr);
    CHECK_EQ(table.findIdByInternalName("custom_well"), std::optional<uint16_t>(2002));
    CHECK(table.findByInternalName("custom_missing") == nullptr);
}

TEST_CASE("decoration rows must increase")
{
    OpenYAMM::Game::DecorationTable table;
    Rows rows = engineRows();
    rows.push_back(decorationRow(3, "tree_again", 12));
    CHECK_FALSE(table.loadRows(rows));

    rows = engineRows();
    rows.push_back(decorationRow(2, "barrel_before", 12));
    CHECK_FALSE(table.loadRows(rows));

    rows = engineRows();
    rows.push_back(decorationRow(70000, "past_sixteen_bits", 12));
    CHECK_FALSE(table.loadRows(rows));
}

TEST_CASE("world decoration contributions reject bad ranges, rows and names")
{
    Rows composed;
    std::string error;

    SUBCASE("a range overlapping the engine rows")
    {
        const OpenYAMM::Game::WorldDecorationRows contribution = worldRows({decorationRow(3, "custom", 1)}, 3, 99);
        CHECK_FALSE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &contribution, composed, error));
        CHECK(error.find("must start past the engine's last decoration (3)") != std::string::npos);
    }

    SUBCASE("a range past the largest decoration id")
    {
        const OpenYAMM::Game::WorldDecorationRows contribution = worldRows({}, 2001, 70000);
        CHECK_FALSE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &contribution, composed, error));
    }

    SUBCASE("a row outside the world's range")
    {
        const OpenYAMM::Game::WorldDecorationRows contribution = worldRows({decorationRow(3001, "custom", 1)});
        CHECK_FALSE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &contribution, composed, error));
        CHECK(error.find("outside the world's range 2001-2999") != std::string::npos);
    }

    SUBCASE("rows repeating or going back")
    {
        const OpenYAMM::Game::WorldDecorationRows repeated =
            worldRows({decorationRow(2002, "custom_a", 1), decorationRow(2002, "custom_b", 2)});
        CHECK_FALSE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &repeated, composed, error));
        CHECK(error.find("increasing order") != std::string::npos);

        const OpenYAMM::Game::WorldDecorationRows backwards =
            worldRows({decorationRow(2005, "custom_a", 1), decorationRow(2002, "custom_b", 2)});
        CHECK_FALSE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &backwards, composed, error));
    }

    SUBCASE("a name the engine has, or the world repeats")
    {
        const OpenYAMM::Game::WorldDecorationRows engineName = worldRows({decorationRow(2001, "Barrel", 1)});
        CHECK_FALSE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &engineName, composed, error));
        CHECK(error.find("repeats a decoration name") != std::string::npos);

        const OpenYAMM::Game::WorldDecorationRows worldName =
            worldRows({decorationRow(2001, "custom", 1), decorationRow(2002, "custom", 2)});
        CHECK_FALSE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &worldName, composed, error));
    }
}

TEST_CASE("a world without a decoration contribution sees the engine rows unchanged")
{
    Rows composed;
    std::string error;
    REQUIRE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), nullptr, composed, error));
    CHECK_EQ(composed, engineRows());

    const std::filesystem::path temporaryRoot = makeTemporaryRoot();
    const std::filesystem::path assetRoot = temporaryRoot / "assets_dev";
    writeTextFile(assetRoot / "engine/data_tables/decoration_data.txt", tableText(engineRows()));
    writeTextFile(assetRoot / "worlds/plain/world.yml", "id: plain\n");
    writeTextFile(assetRoot / "worlds/custom/world.yml", WorldManifestWithDecorations);
    writeTextFile(assetRoot / "worlds/custom/data_tables/decoration_data.txt",
        tableText({{"#", "InternalName"}, decorationRow(2001, "custom_book", 24801)}));
    writeTextFile(assetRoot / "worlds/custom/rendering/sprite_frame_data_world_decorations.yml",
        "sprites:\n"
        "  - sprite_id: 24801\n"
        "    sprite_name: custom_book\n"
        "    frames:\n"
        "      - texture_name: pending\n"
        "        frame_length_raw: 0\n");

    for (const char *pWorld : {"plain", "custom"})
    {
        OpenYAMM::Engine::AssetFileSystem assetFileSystem;
        REQUIRE(assetFileSystem.initialize(temporaryRoot, assetRoot, OpenYAMM::Engine::AssetScaleTier::X1, pWorld));
        Rows rows;
        REQUIRE(OpenYAMM::Game::loadDecorationTableRows(assetFileSystem, rows, error));
        OpenYAMM::Game::SpriteFrameTable sprites;
        REQUIRE(sprites.loadFromYaml("sprites:\n  - sprite_id: 10\n    sprite_name: barrel\n    frames:\n"
            "      - texture_name: barrel\n        frame_length_raw: 0\n", error));
        REQUIRE(OpenYAMM::Game::appendWorldDecorationSpriteFrames(assetFileSystem, sprites, error));

        if (std::string(pWorld) == "plain")
        {
            CHECK_EQ(rows, engineRows());
            CHECK_FALSE(sprites.findFrameIndexBySpriteName("custom_book"));
        }
        else
        {
            REQUIRE_EQ(rows.size(), engineRows().size() + 1);
            CHECK_EQ(rows.back()[1], "custom_book");
            CHECK_EQ(sprites.findFrameIndexBySpriteName("custom_book"), std::optional<uint16_t>(24801));
        }
    }

    std::filesystem::remove_all(temporaryRoot);
}

TEST_CASE("map entities placing a skipped or missing decoration are reported once per id")
{
    const OpenYAMM::Game::WorldDecorationRows contribution =
        worldRows({decorationRow(2001, "custom_book", 24801)});
    Rows composed;
    std::string error;
    REQUIRE(OpenYAMM::Game::composeDecorationTableRows(engineRows(), &contribution, composed, error));
    OpenYAMM::Game::DecorationTable table;
    REQUIRE(table.loadRows(composed));

    std::vector<OpenYAMM::Game::OutdoorEntity> entities(5);
    entities[0].name = "custom_book";
    entities[0].decorationListId = 1234;
    entities[1].name = "gone";
    entities[1].decorationListId = 1500;
    entities[2].name = "gone_too";
    entities[2].decorationListId = 1500;
    entities[3].name = "far";
    entities[3].decorationListId = 4000;
    entities[4].name = "barrel";
    entities[4].decorationListId = 1;

    const std::vector<OpenYAMM::Game::UnresolvedMapDecoration> unresolved =
        OpenYAMM::Game::unresolvedMapDecorations(table, entities);
    REQUIRE_EQ(unresolved.size(), 2);
    CHECK_EQ(unresolved[0].decorationId, 1500);
    CHECK_EQ(unresolved[0].firstEntityName, "gone");
    CHECK_EQ(unresolved[0].entityCount, 2);
    CHECK_EQ(unresolved[1].decorationId, 4000);
    CHECK_EQ(unresolved[1].entityCount, 1);
}

TEST_CASE("the shipped worlds load their decoration tables")
{
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    std::string error;
    Rows engine;

    for (const char *pWorld : {"mm8", "mm9"})
    {
        OpenYAMM::Engine::AssetFileSystem assetFileSystem;
        REQUIRE(assetFileSystem.initialize(
            sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, pWorld));
        Rows rows;
        REQUIRE_MESSAGE(OpenYAMM::Game::loadDecorationTableRows(assetFileSystem, rows, error), error);
        OpenYAMM::Game::DecorationTable table;
        REQUIRE(table.loadRows(rows));

        if (std::string(pWorld) == "mm8")
        {
            engine = rows;
        }
        else
        {
            // MM9's own decorations: rows 2001-2999 (worlds/mm9/data_tables/decoration_data.txt).
            REQUIRE_GT(rows.size(), engine.size());
            CHECK(std::equal(engine.begin(), engine.end(), rows.begin()));
            CHECK(table.get(1999) == nullptr);
            const std::optional<uint16_t> book = table.findIdByInternalName("mm9_book");
            REQUIRE(book);
            CHECK_GE(*book, 2000);

            OpenYAMM::Game::SpriteFrameTable sprites;
            REQUIRE(OpenYAMM::Game::appendWorldDecorationSpriteFrames(assetFileSystem, sprites, error));
            CHECK_EQ(sprites.findFrameIndexBySpriteName("mm9_book"),
                std::optional<uint16_t>(table.get(*book)->spriteId));
        }
    }
}

namespace
{
const std::string ShrineModId = "shrine";

// A content mod (format 2) in a temporary folder with a decorations table, its indoor model binding and a copy of the
// game's dwarf statue model under its assets/, mounted as a private mod under MM7.
class DecorationModFixture
{
public:
    DecorationModFixture()
    {
        const uint64_t tickCount = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
        m_modsRoot =
            std::filesystem::temp_directory_path() / ("openyamm_content_decorations_" + std::to_string(tickCount));
        const std::filesystem::path models = m_sourceRoot / "assets_dev" / "engine" / "models";
        const std::filesystem::path assets = m_modsRoot / ShrineModId / "assets" / "models";
        std::filesystem::create_directories(assets / "textures");
        std::filesystem::copy_file(models / "mm7_deco_7dec55.glb", assets / "shrine_statue.glb");

        for (const char *pTexture : {"a9fcd4651b2a9d33c1173bec3bdc86f0.oytex",
                 "c9a0b3f424dda3c48126a975abf69fb5.oytex", "f29b9bcc93ba7010c49679f6d1ae9c61.oytex"})
        {
            std::filesystem::copy_file(models / "textures" / pTexture, assets / "textures" / pTexture);
        }

        writeTextFile(m_modsRoot / ShrineModId / "models" / "indoor_decorations.yml",
            "decorations:\n"
            "  - name: shrine_statue\n"
            "    model: assets/models/shrine_statue.glb\n"
            "    height: 171\n"
            "    yaw: facing\n");
    }

    ~DecorationModFixture()
    {
        std::filesystem::remove_all(m_modsRoot);
    }

    OpenYAMM::Game::ContentModManifest mount(OpenYAMM::Engine::AssetFileSystem &assetFileSystem,
        const std::string &rows)
    {
        writeTextFile(m_modsRoot / ShrineModId / "tables" / "decorations.yml", rows);
        OpenYAMM::Engine::InstalledContentOptions options;
        options.modsRoot = m_modsRoot;
        REQUIRE(assetFileSystem.initialize(m_sourceRoot, m_sourceRoot / "assets_dev",
            OpenYAMM::Engine::AssetScaleTier::X1,
            OpenYAMM::Engine::createUniformAssetScaleProfile(OpenYAMM::Engine::AssetScaleTier::X1), "mm7", options));
        REQUIRE(assetFileSystem.setPrivateMods(
            {{ShrineModId, {"tables/decorations.yml", "models/indoor_decorations.yml"}, {"assets"}}}));
        std::string error;
        std::optional<OpenYAMM::Game::ContentModManifest> parsed = OpenYAMM::Game::parseContentModManifest(
            "format: 2\nid: " + ShrineModId + "\nname: Shrine\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n"
            "worlds: [mm7]\nidRanges:\n  decorations: {begin: 5101, end: 5109}\n"
            "  sprites: {begin: 30101, end: 30109}\n"
            "tables:\n  - {table: decorations, append: tables/decorations.yml}\n"
            "bindings:\n  - {kind: indoor_decoration_models, file: models/indoor_decorations.yml}\n",
            ShrineModId, error);
        REQUIRE_MESSAGE(parsed, error);
        parsed->tables.front().text = rows;
        return *parsed;
    }

private:
    std::filesystem::path m_sourceRoot = OPENYAMM_SOURCE_DIR;
    std::filesystem::path m_modsRoot;
};

// The problems of a preflight under Standard, one per line; empty when it passes.
std::string decorationPreflightProblems(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem,
    const OpenYAMM::Game::ContentModManifest &mod)
{
    OpenYAMM::Game::GameDataLoader loader;
    loader.setContentMods({mod});
    std::vector<std::string> problems;
    const bool passed = loader.preflightContentMods(assetFileSystem, OpenYAMM::Game::standardRulesetDefinition(),
        OpenYAMM::Game::AdventureScenario::Original, problems);
    std::string all;

    for (const std::string &problem : problems)
    {
        all += problem + "\n";
    }

    CHECK(passed == problems.empty());
    return all;
}
}

TEST_CASE("content mod decoration with its own model composes into the decoration table")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    DecorationModFixture fixture;
    const OpenYAMM::Game::ContentModManifest mod = fixture.mount(assetFileSystem,
        "- {number: 5101, name: shrine_statue, hint: A dwarf statue, radius: 60, height: 200, sprite: 30101}\n");
    // The preflight composes the row (range, prefix, sprite) and loads the binding's model from the mod's assets/.
    const std::string problems = decorationPreflightProblems(assetFileSystem, mod);
    CHECK_MESSAGE(problems.empty(), problems);

    // The rows a map load reads: the game's, then the mod's.
    Rows rows;
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::loadDecorationTableRows(assetFileSystem, rows, error), error);
    OpenYAMM::Game::ContentModTableProvenance provenance;
    std::vector<OpenYAMM::Game::ContentModDiagnostic> diagnostics;
    REQUIRE(OpenYAMM::Game::composeContentModTable(OpenYAMM::Game::decorationsModTable(),
        OpenYAMM::Game::contentModTableContributions({mod}, "decorations"), rows, provenance, diagnostics));
    OpenYAMM::Game::DecorationTable table;
    REQUIRE(table.loadRows(rows));
    const std::optional<uint16_t> statue = table.findIdByInternalName("shrine_statue");
    REQUIRE(statue);
    CHECK_EQ(*statue, 5100);
    CHECK_EQ(table.get(*statue)->spriteId, 30101);
    CHECK_EQ(table.get(*statue)->hint, "A dwarf statue");

    // Its sprite is a placeholder frame the game adds; its model is the mod's own.
    OpenYAMM::Game::SpriteFrameTable sprites;
    REQUIRE_MESSAGE(OpenYAMM::Game::appendContentModDecorationSpriteFrames(assetFileSystem, rows, sprites, error),
        error);
    REQUIRE(sprites.getFrame(30101, 0) != nullptr);
    CHECK_EQ(sprites.getFrame(30101, 0)->textureName, "pending");
    std::vector<YAML::Node> entries;
    REQUIRE_MESSAGE(OpenYAMM::Game::decorationModelEntries(assetFileSystem, "mm7", "d01.blv", entries, error), error);
    const auto entry = std::find_if(entries.begin(), entries.end(),
        [](const YAML::Node &candidate) { return candidate["name"].as<std::string>() == "shrine_statue"; });
    REQUIRE(entry != entries.end());
    CHECK_EQ((*entry)["model"].as<std::string>(), "@mods/shrine/assets/models/shrine_statue.glb");
    // The game's own bindings stay.
    CHECK(std::any_of(entries.begin(), entries.end(),
        [](const YAML::Node &candidate) { return candidate["name"].as<std::string>() == "7dec55"; }));
}

TEST_CASE("content mod decoration redefining a game decoration or outside its ranges is refused")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    DecorationModFixture fixture;
    // Decoration 300 is the game's dwarf statue: a mod adds decorations, it does not redefine one.
    std::string problems = decorationPreflightProblems(assetFileSystem, fixture.mount(assetFileSystem,
        "- {number: 300, name: shrine_statue, sprite: 30101}\n"));
    CHECK_MESSAGE(problems.find("exists already") != std::string::npos, problems);

    problems = decorationPreflightProblems(assetFileSystem, fixture.mount(assetFileSystem,
        "- {number: 5101, name: 7dec55, sprite: 30101}\n"));
    CHECK_MESSAGE(problems.find("is taken") != std::string::npos, problems);

    problems = decorationPreflightProblems(assetFileSystem, fixture.mount(assetFileSystem,
        "- {number: 5101, name: shrine_statue, sprite: 8086}\n"));
    CHECK_MESSAGE(problems.find("lies outside the mod's idRanges sprites 30101-30109") != std::string::npos, problems);

    problems = decorationPreflightProblems(assetFileSystem, fixture.mount(assetFileSystem,
        "- {number: 5101, name: statue, sprite: 30101}\n"));
    CHECK_MESSAGE(problems.find("its name must start with shrine_") != std::string::npos, problems);

    // The binding names a decoration the mod does not add.
    problems = decorationPreflightProblems(assetFileSystem, fixture.mount(assetFileSystem,
        "- {number: 5101, name: shrine_altar, sprite: 30101}\n"));
    CHECK_MESSAGE(problems.find("a mod binds only the decorations it adds") != std::string::npos, problems);

    problems = decorationPreflightProblems(assetFileSystem, fixture.mount(assetFileSystem,
        "- {number: 5101, name: shrine_statue, flags: Glowing, sprite: 30101}\n"));
    CHECK_MESSAGE(problems.find("flag 'glowing' is no flag the game reads") != std::string::npos, problems);
}
