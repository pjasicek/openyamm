#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/TextTable.h"
#include "game/audio/SoundCatalog.h"
#include "game/content/ContentModManifest.h"
#include "game/data/GameDataLoader.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <chrono>
#include <filesystem>
#include <optional>
#include <string>
#include <utility>
#include <vector>

// A content mod's sounds (devdocs/plans/modding_finish/REVIEW_CONTENT.md, P5): sounds rows inside the mod's sounds
// range, from 30000 up, named <mod>_..., each with its clip under the mod's assets/audio, joining the world scope of
// the sound catalog.
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

const std::string ModId = "chime";

// A mod folder of its own in a temporary folder, with a copy of a shipped clip as its sound, mounted as a private mod.
class SoundModFixture
{
public:
    SoundModFixture()
    {
        const uint64_t tickCount =
            static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
        m_modsRoot = std::filesystem::temp_directory_path() / ("openyamm_content_sounds_" + std::to_string(tickCount));
        std::filesystem::create_directories(m_modsRoot / ModId / "assets" / "audio");
        std::filesystem::copy_file(m_sourceRoot / "assets_dev" / "engine" / "audio" / "click18.wav",
            m_modsRoot / ModId / "assets" / "audio" / "chime_bell.wav");
    }

    ~SoundModFixture()
    {
        std::filesystem::remove_all(m_modsRoot);
    }

    // The mod with these sounds rows and sounds range, written and mounted on `assetFileSystem`.
    ContentModManifest mount(OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const std::string &rows,
        const std::string &range = "{begin: 64101, end: 64109}")
    {
        writeContentModTestFile(m_modsRoot / ModId / "tables" / "sounds.yml", rows);
        OpenYAMM::Engine::InstalledContentOptions options;
        options.modsRoot = m_modsRoot;
        REQUIRE(assetFileSystem.initialize(m_sourceRoot, m_sourceRoot / "assets_dev",
            OpenYAMM::Engine::AssetScaleTier::X1,
            OpenYAMM::Engine::createUniformAssetScaleProfile(OpenYAMM::Engine::AssetScaleTier::X1), "mm7", options));
        REQUIRE(assetFileSystem.setPrivateMods({{ModId, {"tables/sounds.yml"}, {"assets"}}}));
        std::string error;
        std::optional<ContentModManifest> parsed = parseContentModManifest("format: 2\nid: " + ModId
            + "\nname: Chime\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\nidRanges:\n  sounds: "
            + range + "\ntables:\n  - {table: sounds, append: tables/sounds.yml}\n", ModId, error);
        REQUIRE_MESSAGE(parsed, error);
        parsed->tables.front().text = rows;
        return *parsed;
    }

private:
    std::filesystem::path m_sourceRoot = OPENYAMM_SOURCE_DIR;
    std::filesystem::path m_modsRoot;
};

std::string joined(const std::vector<std::string> &problems)
{
    std::string all;

    for (const std::string &problem : problems)
    {
        all += problem + "\n";
    }

    return all;
}

// The mods' sounds as the game reads them at start, with the problems of a refusal.
std::vector<ContentModSound> modSounds(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem,
    const ContentModManifest &mod, std::string &problems)
{
    GameDataLoader loader;
    loader.setContentMods({mod});
    std::vector<ContentModSound> sounds;
    const bool loaded = loader.loadContentModSounds(assetFileSystem, sounds);
    problems = joined(loader.contentModProblems());
    CHECK(loaded == problems.empty());
    return sounds;
}

std::vector<std::vector<std::string>> engineSoundRows(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem)
{
    const std::optional<std::string> text = assetFileSystem.readTextFile("engine/data_tables/sounds.txt");
    REQUIRE(text.has_value());
    const std::optional<OpenYAMM::Engine::TextTable> table = OpenYAMM::Engine::TextTable::parseTabSeparated(*text);
    REQUIRE(table.has_value());
    std::vector<std::vector<std::string>> rows;

    for (size_t rowIndex = 0; rowIndex < table->getRowCount(); ++rowIndex)
    {
        rows.push_back(table->getRow(rowIndex));
    }

    return rows;
}
}

TEST_CASE("content mod sound plays by id and by name from the mod's clip")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    SoundModFixture fixture;
    const ContentModManifest mod = fixture.mount(assetFileSystem, "- {number: 64101, name: chime_bell}\n");
    std::string problems;
    const std::vector<ContentModSound> sounds = modSounds(assetFileSystem, mod, problems);
    REQUIRE_MESSAGE(problems.empty(), problems);
    REQUIRE(sounds.size() == 1);
    CHECK(sounds.front().soundId == 64101);
    CHECK(sounds.front().name == "chime_bell");
    CHECK(sounds.front().virtualPath == "@mods/chime/assets/audio/chime_bell.wav");

    // The catalog the game plays from: the engine's and the worlds' sounds, then the mod's.
    const std::vector<std::vector<std::string>> engineRows = engineSoundRows(assetFileSystem);
    std::vector<std::vector<std::string>> worldRows;
    std::string error;
    REQUIRE(loadWorldSoundRows(assetFileSystem, engineRows, worldRows, error));
    SoundCatalog catalog;
    REQUIRE(catalog.loadFromScopedRows(engineRows, worldRows, error));
    REQUIRE_MESSAGE(catalog.appendContentModSounds(sounds, error), error);
    catalog.initializeVirtualPathIndex(assetFileSystem);

    // evt.PlaySound(64101) asks for a world sound (EventRuntime: 30000 and up).
    const std::optional<std::string> path = catalog.buildVirtualPath(worldSound(64101));
    REQUIRE(path.has_value());
    CHECK(*path == "@mods/chime/assets/audio/chime_bell.wav");
    CHECK(assetFileSystem.readBinaryFile(*path).has_value());
    CHECK(catalog.buildVirtualPathByName(SoundScope::World, "chime_bell") == path);
    // The game's own sounds stay.
    CHECK(catalog.buildVirtualPath(engineSound(42317)).has_value());
    // A second mod sound of the same number is refused.
    CHECK_FALSE(catalog.appendContentModSounds(sounds, error));
}

TEST_CASE("content mod sound outside the mod's range or without its prefix is refused")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    SoundModFixture fixture;
    std::string problems;
    modSounds(assetFileSystem, fixture.mount(assetFileSystem, "- {number: 64200, name: chime_bell}\n"), problems);
    CHECK_MESSAGE(textContains(problems, "lies outside the mod's idRanges sounds 64101-64109"), problems);

    modSounds(assetFileSystem, fixture.mount(assetFileSystem, "- {number: 64102, name: bell}\n"), problems);
    CHECK_MESSAGE(textContains(problems, "its name must start with chime_"), problems);

    // Below 30000 an event script would play an engine sound of that number.
    modSounds(assetFileSystem, fixture.mount(assetFileSystem, "- {number: 29001, name: chime_bell}\n",
        "{begin: 29000, end: 29009}"), problems);
    CHECK_MESSAGE(textContains(problems, "numbered from 30000 up"), problems);
}

TEST_CASE("content mod sound taking a game sound's number or missing its clip is refused")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    SoundModFixture fixture;
    std::string problems;
    // 42317 is one of the engine's sounds.
    modSounds(assetFileSystem, fixture.mount(assetFileSystem, "- {number: 42317, name: chime_bell}\n",
        "{begin: 42300, end: 42399}"), problems);
    CHECK_MESSAGE(textContains(problems, "exists already"), problems);

    modSounds(assetFileSystem, fixture.mount(assetFileSystem, "- {number: 64103, name: chime_gong}\n"), problems);
    CHECK_MESSAGE(textContains(problems, "its clip assets/audio/chime_gong.wav is not in the mod"), problems);

    modSounds(assetFileSystem, fixture.mount(assetFileSystem, "- {number: 64104, name: chime_bell, positional: yes}\n"),
        problems);
    CHECK_MESSAGE(textContains(problems, "positional is 0 or 3D"), problems);
}
