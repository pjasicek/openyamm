#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/data/GameDataLoader.h"
#include "game/maps/MapAssetLoader.h"
#include "game/maps/SaveGame.h"
#include "tests/TestTempPath.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <thread>
#include <vector>

// The test review of the content mods, second round (devdocs/plans/modding_finish/reviews_astra_2/review_5.md section
// 3 "Approach", package RT2): the save writer's failed replacements and the map loader's worker before a world switch.
namespace
{
using namespace OpenYAMM::Game;

std::string readBytes(const std::filesystem::path &path)
{
    std::ifstream input(path, std::ios::binary);
    return std::string((std::istreambuf_iterator<char>(input)), std::istreambuf_iterator<char>());
}

std::vector<std::string> folderNames(const std::filesystem::path &folder)
{
    std::vector<std::string> names;

    for (const std::filesystem::directory_entry &entry : std::filesystem::directory_iterator(folder))
    {
        names.push_back(entry.path().filename().string());
    }

    std::sort(names.begin(), names.end());
    return names;
}

GameSaveData saveOnMap(const std::string &mapFileName)
{
    GameSaveData save;
    save.mapFileName = mapFileName;
    return save;
}
}

TEST_CASE("content mod test review 2: a failed save replacement keeps the old save whole and leaves nothing beside it")
{
    const std::filesystem::path root = OpenYAMM::Tests::processTempPath("openyamm_save_replacement");
    std::filesystem::remove_all(root);
    std::filesystem::create_directories(root);
    const std::filesystem::path path = root / "slot.oysav";
    std::filesystem::path writing = path;
    writing += ".writing";
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, saveOnMap("out09.odm"), error), error);
    const std::string oldBytes = readBytes(path);
    REQUIRE_FALSE(oldBytes.empty());

    // The temporary file cannot be made (a folder holds its name): refused, the old save as it was.
    std::filesystem::create_directories(writing / "blocker");
    CHECK_FALSE(saveGameDataToPath(path, saveOnMap("out02.odm"), error));
    CHECK(error == "could not open save file for writing");
    CHECK(readBytes(path) == oldBytes);
    std::filesystem::remove_all(writing);

#if defined(__linux__)
    // The disk fills while the new save is written (the temporary file leads to /dev/full): refused, the temporary
    // file removed, the old save as it was.
    if (std::filesystem::exists("/dev/full"))
    {
        std::filesystem::create_symlink("/dev/full", writing);
        CHECK_FALSE(saveGameDataToPath(path, saveOnMap("out02.odm"), error));
        CHECK(error == "could not write save file");
        CHECK(readBytes(path) == oldBytes);
        CHECK_FALSE(std::filesystem::exists(std::filesystem::symlink_status(writing)));
    }
#endif

    // A write the process never finished (it ended before the rename): the old save still loads as it was, and the
    // next save replaces the leftover.
    std::ofstream(writing, std::ios::binary) << "half a save";
    const std::optional<GameSaveData> loaded = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(loaded.has_value(), error);
    CHECK(loaded->mapFileName == "out09.odm");
    REQUIRE_MESSAGE(saveGameDataToPath(path, saveOnMap("out02.odm"), error), error);
    const std::optional<GameSaveData> replaced = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(replaced.has_value(), error);
    CHECK(replaced->mapFileName == "out02.odm");
    CHECK(folderNames(root) == std::vector<std::string>{"slot.oysav"});

    // The rename itself fails (a folder stands where the save goes): refused, and the temporary file is removed.
    const std::filesystem::path folderSave = root / "folder.oysav";
    std::filesystem::create_directories(folderSave / "inside");
    CHECK_FALSE(saveGameDataToPath(folderSave, saveOnMap("out09.odm"), error));
    CHECK(error == "could not replace the save file");
    CHECK(std::filesystem::is_directory(folderSave / "inside"));
    CHECK(folderNames(root) == std::vector<std::string>{"folder.oysav", "slot.oysav"});
    std::filesystem::remove_all(root);
}

// The common sprite frame table parses on a worker that reads the mounted files (MapAssetLoader::load). A world
// switch remounts them: every load, an early return and a headless one included, must have collected its worker
// before the game switches the world (the crash RT fixed in content_mod_maw_failure.yml).
TEST_CASE("content mod test review 2: a map load collects its sprite table worker before the world switches")
{
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1,
        "mm7"));
    GameDataLoader loader;
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    const MapStatsEntry *pEvenmorn = loader.getMapStats().findByFileName("out09.odm");
    REQUIRE(pEvenmorn != nullptr);
    const bool worker = std::thread::hardware_concurrency() > 1;

    // A load that returns early (no such map file): the worker it started is collected all the same.
    {
        MapAssetLoadSharedCache cache;
        MapStatsEntry missing = *pEvenmorn;
        missing.fileName = "no_such_map.odm";
        const std::optional<MapAssetInfo> map = MapAssetLoader().load(assetFileSystem, missing,
            loader.getMonsterTable(), loader.getObjectTable(), MapLoadPurpose::HeadlessGameplay, {}, {}, &cache);
        CHECK_FALSE(map.has_value());
        CHECK_FALSE(cache.commonSpriteFrameTableLoading.valid());
        CHECK(cache.commonSpriteFrameTable.has_value() == worker);
    }

    // A headless gameplay load, which builds no billboards and so never asks for the table: collected on return.
    MapAssetLoadSharedCache cache;
    const std::optional<MapAssetInfo> map = MapAssetLoader().load(assetFileSystem, *pEvenmorn,
        loader.getMonsterTable(), loader.getObjectTable(), MapLoadPurpose::HeadlessGameplay, {}, {}, &cache);
    REQUIRE(map.has_value());
    CHECK_FALSE(cache.commonSpriteFrameTableLoading.valid());
    CHECK(cache.commonSpriteFrameTable.has_value() == worker);

    // Then the switch to a stock world of its own, and back, with nothing reading the files any more.
    REQUIRE(assetFileSystem.switchActiveWorld("mm6"));
    REQUIRE(assetFileSystem.switchActiveWorld("mm7"));
}
