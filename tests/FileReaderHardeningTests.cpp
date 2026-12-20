// The file readers a content mod's files reach, fed crafted files (devdocs/modding/SECURITY.md): each is refused with
// an error, never read out of bounds or decoded into gigabytes. Inputs the fuzz targets (tests/fuzz/) found are kept
// here as regression cases.

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/AudioSystem.h"
#include "engine/BoundedYaml.h"
#include "engine/ModFileRules.h"
#include "engine/render/CookedTexture.h"
#include "engine/TextCatalog.h"
#include "game/content/ContentModInstaller.h"
#include "game/indoor/IndoorMapData.h"
#include "game/maps/IndoorSceneYml.h"
#include "game/outdoor/OutdoorLightingData.h"
#include "game/outdoor/OutdoorMapData.h"
#include "game/render/lighting/BakedLightingFormat.h"

#include <doctest/doctest.h>

#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

namespace
{
using namespace OpenYAMM;

std::filesystem::path sourcePath(const std::string &relativePath)
{
    return std::filesystem::path(OPENYAMM_SOURCE_DIR) / relativePath;
}

std::vector<uint8_t> readBytes(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    REQUIRE_MESSAGE(file.is_open(), path.string());
    return std::vector<uint8_t>(std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>());
}

void writeBytes(std::vector<uint8_t> &bytes, size_t offset, uint64_t value, size_t byteCount)
{
    for (size_t index = 0; index < byteCount; ++index)
    {
        bytes[offset + index] = uint8_t(value >> (8 * index));
    }
}

uint32_t readU32(const std::vector<uint8_t> &bytes, size_t offset)
{
    return uint32_t(bytes[offset]) | (uint32_t(bytes[offset + 1]) << 8) | (uint32_t(bytes[offset + 2]) << 16)
        | (uint32_t(bytes[offset + 3]) << 24);
}

std::filesystem::path temporaryFolder(const std::string &name)
{
    const uint64_t tickCount = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path root =
        std::filesystem::temp_directory_path() / ("openyamm_hardening_" + name + "_" + std::to_string(tickCount));
    std::filesystem::create_directories(root);
    return root;
}

void writeTextFile(const std::filesystem::path &path, const std::string &text)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << text;
}

// A WAV file of `dataBytes` 8-bit samples.
std::vector<uint8_t> wavFile(uint32_t sampleRate, uint16_t channels, uint32_t dataBytes)
{
    std::vector<uint8_t> bytes(44 + dataBytes, 0x80);
    const auto text = [&bytes](size_t offset, const char *pText)
    {
        for (size_t index = 0; index < 4; ++index)
        {
            bytes[offset + index] = uint8_t(pText[index]);
        }
    };
    text(0, "RIFF");
    writeBytes(bytes, 4, 36 + dataBytes, 4);
    text(8, "WAVE");
    text(12, "fmt ");
    writeBytes(bytes, 16, 16, 4);
    writeBytes(bytes, 20, 1, 2);
    writeBytes(bytes, 22, channels, 2);
    writeBytes(bytes, 24, sampleRate, 4);
    writeBytes(bytes, 28, sampleRate * channels, 4);
    writeBytes(bytes, 32, channels, 2);
    writeBytes(bytes, 34, 8, 2);
    text(36, "data");
    writeBytes(bytes, 40, dataBytes, 4);
    return bytes;
}
}

TEST_CASE("file reader hardening: the mod file rules are the installer's and the private folder's")
{
    CHECK(Engine::isAllowedModFile("maps/bloodmoon.blv"));
    CHECK(Engine::isAllowedModFile("assets/models/Ghoul.GLB"));
    CHECK_FALSE(Engine::isAllowedModFile("assets/tool.exe"));
    CHECK_FALSE(Engine::isAllowedModFile("assets/icons/ring.bmp"));
    CHECK_FALSE(Engine::isAllowedModFile("assets/models/.glb/readme"));
    CHECK_FALSE(Engine::isAllowedModFile("scripts/run"));

    // A mod copied into the mods folder by hand is held to the installer's rules when it is read.
    const std::filesystem::path root = temporaryFolder("folder");
    const std::filesystem::path modRoot = root / "copied_mod";
    const std::string manifest = "format: 2\nid: copied_mod\nname: Copied\nversion: \"1.0.0\"\napi: \"1.0\"\n"
                                 "save_schema: 1\nworlds: [mm6]\n";
    writeTextFile(modRoot / "mod.yml", manifest);
    std::string error;
    CHECK_MESSAGE(Game::readContentModFolder(modRoot, manifest, "copied_mod", error), error);
    writeTextFile(modRoot / "assets" / "tools" / "setup.sh", "#!/bin/sh\n");
    CHECK_FALSE(Game::readContentModFolder(modRoot, manifest, "copied_mod", error));
    CHECK(error.find("setup.sh is no file type a mod may hold") != std::string::npos);

    // The game's private folder serves no such file either, even when a caller names it.
    writeTextFile(root / "assets_dev" / "engine" / "data_tables" / "spells.txt", "game-spells");
    writeTextFile(root / "assets_dev" / "worlds" / "mm6" / "world.yml", "id: mm6\nname: MM6\n");
    Engine::InstalledContentOptions options;
    options.modsRoot = root;
    Engine::AssetFileSystem fileSystem;
    REQUIRE(fileSystem.initialize(root, root / "assets_dev", Engine::AssetScaleTier::X1,
        Engine::createUniformAssetScaleProfile(Engine::AssetScaleTier::X1), "mm6", options));
    CHECK(fileSystem.setPrivateMods({{"copied_mod", {"mod.yml"}, {}}}));
    CHECK_FALSE(fileSystem.setPrivateMods({{"copied_mod", {"assets/tools/setup.sh"}, {}}}));
    CHECK_FALSE(fileSystem.setPrivateMods({{"copied_mod", {}, {"assets"}}}));
    std::filesystem::remove_all(root);
}

TEST_CASE("file reader hardening: an outdoor map's counts are checked before anything is reserved")
{
    const std::vector<uint8_t> shipped = readBytes(sourcePath("assets_dev/worlds/mm8/maps/out07.odm"));
    const std::optional<Game::OutdoorMapData> map = Game::OutdoorMapDataLoader().loadFromBytes(shipped);
    REQUIRE(map);
    REQUIRE(map->version == 8);
    REQUIRE_FALSE(map->bmodels.empty());

    // The v8 layout: three 128 x 128 maps, the normal count, two cell maps, the normals, the bmodel count.
    const size_t normalCountOffset = 0xb4 + 3 * 0x4000;
    const size_t firstBModelOffset = normalCountOffset + 4 + 0x20000 + 0x10000 + map->terrainNormalCount * 12 + 4;
    REQUIRE(readU32(shipped, firstBModelOffset + 0x44) == map->bmodels.front().vertices.size());

    // A count near 2^31 was reserved (gigabytes, std::bad_alloc) before the records were read.
    std::vector<uint8_t> bytes = shipped;
    writeBytes(bytes, firstBModelOffset + 0x44, 0x7fffffff, 4);
    CHECK_FALSE(Game::OutdoorMapDataLoader().loadFromBytes(bytes));
    bytes = shipped;
    writeBytes(bytes, firstBModelOffset + 0x4c, 0x7fffffff, 4);
    CHECK_FALSE(Game::OutdoorMapDataLoader().loadFromBytes(bytes));
    bytes = shipped;
    writeBytes(bytes, firstBModelOffset + 0x5c, 0x7fffffff, 4);
    CHECK_FALSE(Game::OutdoorMapDataLoader().loadFromBytes(bytes));
    bytes = shipped;
    writeBytes(bytes, normalCountOffset, 0x7fffffff, 4);
    CHECK_FALSE(Game::OutdoorMapDataLoader().loadFromBytes(bytes));
}

TEST_CASE("file reader hardening: an indoor map whose records name records it lacks is refused")
{
    const std::vector<uint8_t> shipped = readBytes(sourcePath("assets_dev/worlds/mm6/maps/zddb03.blv"));
    const std::optional<Game::IndoorMapData> map = Game::IndoorMapDataLoader().loadFromBytes(shipped);
    REQUIRE(map);
    REQUIRE_FALSE(map->faces.empty());
    REQUIRE_FALSE(map->sectors.empty());

    const auto rebuilt = [](const Game::IndoorMapData &changed)
    {
        const std::optional<std::vector<uint8_t>> bytes = Game::IndoorMapDataWriter().buildBytes(changed);
        REQUIRE(bytes);
        return Game::IndoorMapDataLoader().loadFromBytes(*bytes);
    };
    CHECK(rebuilt(*map));

    Game::IndoorMapData changed = *map;
    changed.faces.front().roomNumber = uint16_t(map->sectors.size() + 5);
    CHECK_FALSE(rebuilt(changed));

    changed = *map;
    changed.sectors.back().lightIds.push_back(uint16_t(map->lights.size() + 7));
    ++changed.sectors.back().lightCount;
    CHECK_FALSE(rebuilt(changed));

    changed = *map;
    changed.outlines.push_back({0, 0, uint16_t(map->faces.size()), 0, 0, 0});
    CHECK_FALSE(rebuilt(changed));
}

TEST_CASE("file reader hardening: land-shade states are bounded before they are compared")
{
    Game::OutdoorLightingData lighting;
    lighting.bakedSourcePages = true;
    lighting.geometryHash = 42;
    lighting.atlasPages.resize(2);

    for (Game::OutdoorLightmapAtlasPage &page : lighting.atlasPages)
    {
        page.width = 4;
        page.height = 4;
        page.pixelsBgra.assign(16, 0);
    }

    const std::vector<uint8_t> lightingBytes = {1, 2, 3};
    std::vector<uint8_t> bytes(48, 0);
    const std::string magic("OYMLSH1", 8);
    std::copy(magic.begin(), magic.end(), bytes.begin());
    writeBytes(bytes, 8, 1, 4);
    writeBytes(bytes, 12, 48, 4);
    writeBytes(bytes, 16, 42, 8);
    writeBytes(bytes, 24, Game::BakedLightingFormat::contentHash(lightingBytes), 8);
    writeBytes(bytes, 32, 4, 4);
    writeBytes(bytes, 36, 4, 4);

    // A million states, each overlap check scanning them all, was a hang; a million groups was reserved at once.
    writeBytes(bytes, 44, 1000000, 4);
    std::string error;
    CHECK_FALSE(Game::OutdoorLightingDataLoader().loadLandShade(bytes, lightingBytes, lighting, error));
    CHECK(error == "outdoor land-shade data has more groups or states than a bake makes");
    writeBytes(bytes, 40, 1000000, 4);
    writeBytes(bytes, 44, 0, 4);
    CHECK_FALSE(Game::OutdoorLightingDataLoader().loadLandShade(bytes, lightingBytes, lighting, error));
    CHECK(error == "outdoor land-shade data has more groups or states than a bake makes");
    writeBytes(bytes, 40, 0, 4);
    CHECK(Game::OutdoorLightingDataLoader().loadLandShade(bytes, lightingBytes, lighting, error));
}

TEST_CASE("file reader hardening: a WAV clip is refused before it converts to gigabytes")
{
    SDL_AudioSpec output = {};
    output.format = SDL_AUDIO_F32LE;
    output.channels = 2;
    output.freq = 48000;
    std::vector<float> samples;
    std::string error;

    // A tenth of a second at 22 kHz plays.
    const std::vector<uint8_t> valid = wavFile(22050, 1, 2205);
    REQUIRE(Engine::decodeWavClip(valid, output, samples, error));
    CHECK(samples.size() >= 9000);

    // A few kilobytes at a declared 1 kHz: longer than any sound may be once converted.
    CHECK_FALSE(Engine::decodeWavClip(wavFile(1000, 1, 700000), output, samples, error));
    CHECK(error == "is longer than 600 seconds");
    CHECK(samples.empty());
    CHECK_FALSE(Engine::decodeWavClip(wavFile(22050, 1, 0), output, samples, error));
    CHECK_FALSE(Engine::decodeWavClip(std::vector<uint8_t>(), output, samples, error));
}

TEST_CASE("file reader hardening: YAML whose aliases expand past any hand-written file is refused")
{
    // Nine levels of ten aliases: a few hundred bytes that read as a billion nodes.
    std::string bomb = "a0: &a0 [x, x, x, x, x, x, x, x, x, x]\n";

    for (int level = 1; level <= 9; ++level)
    {
        const std::string previous = "*a" + std::to_string(level - 1);
        bomb += "a" + std::to_string(level) + ": &a" + std::to_string(level) + " [";

        for (int copy = 0; copy < 10; ++copy)
        {
            bomb += (copy == 0 ? "" : ", ") + previous;
        }

        bomb += "]\n";
    }

    CHECK_THROWS_AS(Engine::loadBoundedYaml(bomb), YAML::Exception);
    std::string error;
    CHECK_FALSE(Game::IndoorSceneYmlLoader().loadFromText(bomb, error));

    // A few aliases, as a hand-written file uses them, load.
    CHECK(Engine::loadBoundedYaml("base: &base {x: 1, y: 2}\nfirst: *base\nsecond: *base\n")["second"]["y"]
              .as<int>() == 2);
    // yaml-cpp stops deep nesting itself.
    CHECK_THROWS_AS(Engine::loadBoundedYaml(std::string(100000, '[')), YAML::Exception);
}

TEST_CASE("file reader hardening: a plural formula nested past any language is refused, not a stack overflow")
{
    std::string error;
    CHECK(Engine::PluralRule::parse("nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n != 0 ? 1 : 2);", error));

    const std::string parentheses = std::string(200000, '(') + "n" + std::string(200000, ')');
    CHECK_FALSE(Engine::PluralRule::parse("nplurals=2; plural=" + parentheses + ";", error));
    const std::string negations = std::string(200000, '!') + "n";
    CHECK_FALSE(Engine::PluralRule::parse("nplurals=2; plural=" + negations + ";", error));
    std::string ternaries;

    for (int index = 0; index < 50000; ++index)
    {
        ternaries += "n ? 0 : ";
    }

    CHECK_FALSE(Engine::PluralRule::parse("nplurals=2; plural=" + ternaries + "1;", error));
}

TEST_CASE("file reader hardening: an EAC cooked texture is refused by the CPU decoder, not decoded without end")
{
    // Found by openyamm_fuzz_oytex: bimg has no CPU decoder for EAC RG11 and called itself until the stack ran out.
    const std::vector<uint8_t> bytes = readBytes(sourcePath("tests/fuzz/regressions/oytex/eac_rg_cpu_decode.oytex"));
    const Engine::CookedTexture texture = Engine::decodeCookedTexture(bytes);
    REQUIRE(texture.codec == Engine::TextureBlockCodec::EacRg);
    CHECK_THROWS_AS(Engine::decodeCookedTextureLevelBgra(texture, 0), std::invalid_argument);
    CHECK_THROWS_AS(Engine::decodeCookedTextureRegionBgra(texture, 0, 0, 4, 4), std::invalid_argument);
}

// Every shipped map still loads through the hardened readers (no valid file is refused). Slow: skipped in the shards,
// run by tests/fuzz/hardening_scans.sh after a limit changes and before a release.
TEST_CASE("file reader hardening: every shipped and example map still loads" * doctest::skip())
{
    std::vector<std::filesystem::path> maps;

    for (const char *pRoot : {"assets_dev/worlds", "examples/mods"})
    {
        for (const std::filesystem::directory_entry &entry :
            std::filesystem::recursive_directory_iterator(sourcePath(pRoot)))
        {
            const std::string extension = entry.path().extension().string();

            if (entry.is_regular_file() && (extension == ".blv" || extension == ".odm"))
            {
                maps.push_back(entry.path());
            }
        }
    }

    REQUIRE(maps.size() > 300);

    for (const std::filesystem::path &path : maps)
    {
        const std::vector<uint8_t> bytes = readBytes(path);
        const bool loaded = path.extension() == ".blv" ? Game::IndoorMapDataLoader().loadFromBytes(bytes).has_value()
                                                       : Game::OutdoorMapDataLoader().loadFromBytes(bytes).has_value();
        CHECK_MESSAGE(loaded, path.string());
    }
}
