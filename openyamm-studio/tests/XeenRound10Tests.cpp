// The World of Xeen's feedback round of 2026-11-30 (devdocs/xeen/reviews/PLAYER_FEEDBACK_20261130.md, the dungeon
// agent's request A1): `oymap export` of a staged map file takes its doors from that map's own scene, never from the
// asset root's copy of the map. The other requests of the round are tested beside their kind (OutdoorTests.cpp,
// CoreTests.cpp, S8bGroundTests.cpp).
#include "doctest/doctest.h"

#include "cli/Commands.h"
#include "core/MapLoad.h"

#include <yaml-cpp/yaml.h>

#include <filesystem>
#include <fstream>
#include <iterator>
#include <random>
#include <string>
#include <vector>

using namespace OpenYAMM::Studio;

namespace
{
const std::filesystem::path Round10Assets = OPENYAMM_DEV_ASSETS_DIR;

std::string round10Read(const std::filesystem::path &path)
{
    std::ifstream stream(path, std::ios::binary);
    return std::string((std::istreambuf_iterator<char>(stream)), std::istreambuf_iterator<char>());
}

// The first door's opening speed in an export written to `out`, -1 when the export holds no door.
int firstDoorSpeed(const std::filesystem::path &out)
{
    const YAML::Node exported = YAML::Load(round10Read(out));
    const YAML::Node doors = exported["doors"];
    return doors && doors.IsSequence() && doors.size() > 0 ? doors[0]["open_speed"].as<int>() : -1;
}
}

TEST_CASE("Xeen round 10: an export of a staged BLV takes its doors from the staged scene beside it")
{
    const std::filesystem::path maps = Round10Assets / "worlds" / "xeen" / "maps";

    if (!std::filesystem::is_regular_file(maps / "xeen_xd20.blv")
        || !std::filesystem::is_regular_file(maps / "xeen_xd20.scene.yml"))
    {
        MESSAGE("no Xeen XD-20 in the development assets: skipped");
        return;
    }

    // A stage (oymap install --mount) holding the installed map with its first door's opening speed changed.
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("oymap_round10_" + std::to_string(std::random_device{}()));
    const std::filesystem::path stageMaps = root / "stage" / "worlds" / "xeen" / "maps";
    std::filesystem::create_directories(stageMaps);
    std::filesystem::copy_file(maps / "xeen_xd20.blv", stageMaps / "xeen_xd20.blv");
    std::string scene = round10Read(maps / "xeen_xd20.scene.yml");
    const size_t speed = scene.find("open_speed: ", scene.find("doors:"));
    REQUIRE(speed != std::string::npos);
    const size_t end = scene.find('\n', speed);
    const int installed = std::stoi(scene.substr(speed + 12, end - speed - 12));
    scene.replace(speed, end - speed, "open_speed: " + std::to_string(installed + 1));
    std::ofstream(stageMaps / "xeen_xd20.scene.yml", std::ios::binary) << scene;

    // The staged file named by its path, against the asset root alone: its own scene's door.
    const std::filesystem::path out = root / "export.json";
    REQUIRE(runExport({(stageMaps / "xeen_xd20.blv").string(), "--world", "xeen", "--assets",
                Round10Assets.string(), "--out", out.string()}) == 0);
    CHECK(firstDoorSpeed(out) == installed + 1);

    // By its name with the stage mounted in front: the stage's too.
    REQUIRE(runExport({"xeen_xd20.blv", "--world", "xeen", "--assets", Round10Assets.string(), "--mount",
                (root / "stage").string(), "--out", out.string()}) == 0);
    CHECK(firstDoorSpeed(out) == installed + 1);
    AssetSession::setExtraMount({});

    // The installed map by its name: the installed door.
    REQUIRE(runExport({"xeen_xd20.blv", "--world", "xeen", "--assets", Round10Assets.string(), "--out",
                out.string()}) == 0);
    CHECK(firstDoorSpeed(out) == installed);

    std::error_code error;
    std::filesystem::remove_all(root, error);
}
