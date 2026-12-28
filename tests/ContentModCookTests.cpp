#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/ImageAssetLoader.h"
#include "engine/ModFileRules.h"
#include "engine/render/CookedTexture.h"
#include "game/content/ContentModCharacters.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/NamedMods.h"
#include "tests/ContentModsTestSupport.h"
#include "tools/TextureBlockEncode.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <optional>
#include <set>
#include <string>
#include <vector>

// A content mod's cooked textures (tools/cook_mod.py; docs/modding/TEXTURES_AND_PROPS.md "Cooking"): the desktop
// profile in its assets/, the Android profile as the overlay cooked/android/assets/, used by Android and iOS.
namespace
{
using namespace OpenYAMM;
using namespace OpenYAMM::Tests;

std::filesystem::path makeCookRoot()
{
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("openyamm_mod_cook_" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    writeContentModTestFile(root / "assets_dev" / "engine" / "data_tables" / "spells.txt", "game-spells");
    writeContentModTestFile(root / "assets_dev" / "worlds" / "mm6" / "world.yml", "id: mm6\nname: MM6\n");
    return root;
}

std::vector<uint8_t> gradient(int width, int height)
{
    std::vector<uint8_t> rgba(size_t(width) * height * 4);

    for (int y = 0; y < height; ++y)
    {
        for (int x = 0; x < width; ++x)
        {
            uint8_t *pTexel = rgba.data() + (size_t(y) * width + x) * 4;
            pTexel[0] = uint8_t(64 + x * 4);
            pTexel[1] = uint8_t(64 + y * 8);
            pTexel[2] = 96;
            pTexel[3] = 255;
        }
    }

    return rgba;
}

// One level of `rgba` cooked with `codec`, as the cookers write it.
std::string cookedFile(const std::vector<uint8_t> &rgba, int width, int height, Engine::TextureBlockCodec codec)
{
    Engine::CookedTexture texture;
    texture.codec = codec;
    texture.semantic = Engine::ImageMipSemantic::Srgb;
    texture.width = uint16_t(width);
    texture.height = uint16_t(height);
    texture.levels = 1;
    texture.sourceHash = 0x5eed;
    texture.blocks = Tools::encodeTextureBlocks(rgba, width, height, codec, {});
    std::vector<uint8_t> bgra = rgba;

    for (size_t index = 0; index < bgra.size(); index += 4)
    {
        std::swap(bgra[index], bgra[index + 2]);
    }

    texture.statistics = Engine::measureCookedTextureStatistics(bgra);
    const std::vector<uint8_t> bytes = Engine::encodeCookedTexture(texture);
    return std::string(bytes.begin(), bytes.end());
}

std::vector<uint8_t> asBytes(const std::optional<std::string> &text)
{
    return text ? std::vector<uint8_t>(text->begin(), text->end()) : std::vector<uint8_t>();
}

std::string cookedManifest(const std::string &id)
{
    return "format: 2\nid: " + id + "\nname: \"Mod " + id + "\"\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n"
        "idRanges:\n  qbits: {begin: 150001, end: 150099}\ntables:\n  - {table: quests, append: tables/quests.yml}\n";
}
}

TEST_CASE("content mod cook: Android reads a mod's cooked overlay in place of its desktop textures, desktop never")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path root = makeCookRoot();
    const std::filesystem::path mod = root / "mods" / "lantern";
    const std::vector<uint8_t> rgba = gradient(16, 8);
    const std::string desktop = cookedFile(rgba, 16, 8, TextureBlockCodec::Bc7);
    const std::string android = cookedFile(rgba, 16, 8, TextureBlockCodec::Etc2Rgba);
    writeContentModTestFile(mod / "mod.yml", cookedManifest("lantern"));
    writeContentModTestFile(mod / "assets" / "models" / "textures" / "Lamp.oytex", desktop);
    writeContentModTestFile(mod / "cooked" / "android" / "assets" / "models" / "textures" / "Lamp.oytex", android);
    // An overlay file without its desktop counterpart is never read; a PNG keeps its one form on both.
    writeContentModTestFile(mod / "cooked" / "android" / "assets" / "models" / "textures" / "stray.oytex", android);
    writeContentModTestFile(mod / "assets" / "icons_x2" / "lamp.png", "lamp-icon");
    writeContentModTestFile(mod / "assets/textures_x4/lant_wall.oytex", desktop);
    writeContentModTestFile(mod / "cooked/android/assets/textures_x2/lant_wall.oytex",
        cookedFile(gradient(8, 4), 8, 4, TextureBlockCodec::Astc4x4));
    const AssetScaleProfile profile = createUniformAssetScaleProfile(AssetScaleTier::X1);
    const std::string lamp = AssetFileSystem::privateModPath("lantern", "assets/models/textures/lamp.oytex");

    for (const bool overlay : {false, true})
    {
        CAPTURE(overlay);
        InstalledContentOptions options;
        options.modsRoot = root / "mods";
        // The test hook for the platform: true is what the Android build mounts with.
        options.contentModAndroidOverlay = overlay;
        AssetFileSystem fs;
        REQUIRE(fs.initialize(root, root / "assets_dev", AssetScaleTier::X1, profile, "mm6", options));
        REQUIRE(fs.setPrivateMods({{"lantern", {}, {"assets", std::string(ModAndroidOverlayFolder)}}}));

        const std::optional<std::vector<uint8_t>> bytes = fs.readBinaryFile(lamp);
        REQUIRE(bytes);
        CHECK(*bytes == asBytes(overlay ? android : desktop));
        const CookedTexture texture = decodeCookedTexture(*bytes);
        CHECK(texture.codec == (overlay ? TextureBlockCodec::Etc2Rgba : TextureBlockCodec::Bc7));

        DirectoryAssetPathCache directories;
        AssetPathLookupCache paths;
        const auto wall = findCookedOrImageAssetPath(fs, "Data/bitmaps", "lant_wall", directories, paths);
        REQUIRE(wall);
        CHECK(wall->ends_with(overlay ? "textures_x2/lant_wall.oytex" : "textures_x4/lant_wall.oytex"));
        const auto logical = findSurfaceTextureLogicalSize(fs, "lant_wall", directories, paths);
        REQUIRE(logical);
        CHECK((*logical)[0] == 4);
        CHECK((*logical)[1] == 2);
        const auto blocks = fs.readBinaryFile(*wall);
        REQUIRE(blocks);
        CHECK(decodeCookedTexture(*blocks).codec == (overlay ? TextureBlockCodec::Astc4x4 : TextureBlockCodec::Bc7));

        // The folder's own bytes (a save's fingerprint) are the same on both.
        CHECK(fs.readPrivateModFile("lantern", "assets/models/textures/Lamp.oytex") == asBytes(desktop));
        CHECK(fs.readTextFile(AssetFileSystem::privateModPath("lantern", "assets/icons_x2/lamp.png"))
            == std::optional<std::string>("lamp-icon"));
        CHECK_FALSE(fs.exists(AssetFileSystem::privateModPath("lantern", "assets/models/textures/stray.oytex")));
        CHECK_FALSE(fs.exists("assets/models/textures/lamp.oytex"));
        CHECK_FALSE(fs.exists("models/textures/lamp.oytex"));
    }

    std::filesystem::remove_all(root);
}

TEST_CASE("content mod cook: an Android-profile texture read through a mod decodes to its source on the CPU")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path root = makeCookRoot();
    const std::filesystem::path mod = root / "mods" / "lantern";
    const std::vector<uint8_t> rgba = gradient(16, 8);
    writeContentModTestFile(mod / "mod.yml", cookedManifest("lantern"));

    for (const TextureBlockCodec codec : {TextureBlockCodec::Etc2Rgb, TextureBlockCodec::Etc2Rgba})
    {
        CAPTURE(textureBlockCodecName(codec));
        writeContentModTestFile(mod / "assets" / "lamp.oytex", cookedFile(rgba, 16, 8, TextureBlockCodec::Bc1));
        writeContentModTestFile(mod / "cooked" / "android" / "assets" / "lamp.oytex", cookedFile(rgba, 16, 8, codec));
        InstalledContentOptions options;
        options.modsRoot = root / "mods";
        options.contentModAndroidOverlay = true;
        AssetFileSystem fs;
        REQUIRE(fs.initialize(root, root / "assets_dev", AssetScaleTier::X1, AssetScaleProfile(), "mm6", options));
        REQUIRE(fs.setPrivateMods({{"lantern", {}, {"assets", std::string(ModAndroidOverlayFolder)}}}));

        const std::optional<std::vector<uint8_t>> bytes =
            fs.readBinaryFile(AssetFileSystem::privateModPath("lantern", "assets/lamp.oytex"));
        REQUIRE(bytes);
        const CookedTexture texture = decodeCookedTexture(*bytes);
        REQUIRE(texture.codec == codec);
        CHECK(texture.width == 16);
        CHECK(texture.height == 8);
        CHECK(texture.sourceHash == 0x5eed);
        const std::vector<uint8_t> bgra = decodeCookedTextureLevelBgra(texture, 0);
        REQUIRE(bgra.size() == rgba.size());
        int worst = 0;

        for (size_t index = 0; index < rgba.size(); index += 4)
        {
            worst = std::max({worst, std::abs(int(bgra[index + 2]) - rgba[index]),
                std::abs(int(bgra[index + 1]) - rgba[index + 1]), std::abs(int(bgra[index]) - rgba[index + 2])});
            CHECK(bgra[index + 3] == 255);
        }

        CHECK(worst <= 16);
    }

    std::filesystem::remove_all(root);
}

TEST_CASE("content mod cook: the rules allow cooked textures under cooked/android/assets on purpose, nothing else")
{
    using namespace OpenYAMM::Engine;
    CHECK(isAllowedModFile("cooked/android/assets/models/textures/a1b2.oytex"));
    CHECK(isAllowedModFile("Cooked/Android/assets/icons_x2/faces_hunter.OYTEX"));
    CHECK_FALSE(isAllowedModFile("cooked/android/assets/icons_x2/hunter01.png"));
    CHECK_FALSE(isAllowedModFile("cooked/android/models/a.oytex"));
    CHECK_FALSE(isAllowedModFile("cooked/desktop/assets/a.oytex"));
    CHECK_FALSE(isAllowedModFile("cooked/android/assets/notes.yml"));
    CHECK(isAllowedModFile("assets/models/textures/a1b2.oytex"));

    const std::filesystem::path root = makeCookRoot();
    const std::filesystem::path source = root / "lantern";
    writeContentModTestFile(source / "mod.yml", cookedManifest("lantern"));
    writeContentModTestFile(source / "tables" / "quests.yml", "- number: 150001\n  text: \"A quest\"\n");
    writeContentModTestFile(source / "assets" / "lamp.oytex", "desktop");
    writeContentModTestFile(source / "cooked" / "android" / "assets" / "lamp.oytex", "android");
    CHECK(Game::contentModFolderFileProblem(source).empty());

    Game::ContentModInstallResult result;
    std::string error;
    REQUIRE_MESSAGE(Game::installContentMod(source, root / "mods", result, error), error);
    CHECK(std::filesystem::is_regular_file(root / "mods" / "lantern" / "cooked" / "android" / "assets" / "lamp.oytex"));

    // Anything else under cooked/ is refused, and so is a receipt folder left in the mod (tools/cook_mod.py keeps its
    // receipts beside mods/).
    for (const char *pStray : {"cooked/android/assets/lamp.png", "cooked/android/lamp.oytex", ".cook/faces.json"})
    {
        CAPTURE(pStray);
        const std::filesystem::path stray = source / pStray;
        writeContentModTestFile(stray, "stray");
        CHECK_FALSE(Game::contentModFolderFileProblem(source).empty());
        CHECK_FALSE(Game::installContentMod(source, root / "mods", result, error));
        std::filesystem::remove(stray);
    }

    CHECK(Game::contentModFolderFileProblem(source).empty());
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod files: the count limit is on what ships, not on the sources in the author's folder")
{
    const std::filesystem::path root = makeCookRoot();
    const std::filesystem::path source = root / "lantern";
    writeContentModTestFile(source / "mod.yml", cookedManifest("lantern"));
    writeContentModTestFile(source / "tables" / "quests.yml", "- number: 150001\n  text: \"A quest\"\n");
    std::string frames = "schema_version: 1\nframe_width: 118\nframe_height: 158\ncolumns: 8\nframes: [";

    for (int index = 0; index < 100; ++index)
    {
        const std::string frame = "lantern_face" + std::to_string(100 + index);
        frames += (index == 0 ? "" : ", ") + frame;
        writeContentModTestFile(source / "assets" / "icons_x2" / (frame + ".png"), "frame");
    }

    // The manifest, the table, the atlas's list and frame 01 ship: four files, and as many others as the limit leaves.
    writeContentModTestFile(source / "assets" / "icons_x2" / "faces_lantern_face.yml", frames + "]\n");

    for (size_t index = 4; index < Engine::ModFileCountLimit; ++index)
    {
        writeContentModTestFile(source / "assets" / "fill" / (std::to_string(index) + ".txt"), "");
    }

    const std::string atLimit = Game::contentModFolderFileProblem(source);
    CHECK_MESSAGE(atLimit.empty(), atLimit);
    writeContentModTestFile(source / "assets" / "fill" / "more.txt", "");
    const std::string over = Game::contentModFolderFileProblem(source);
    CHECK_MESSAGE(over == "it ships 16385 files; a mod ships at most 16384", over);

    // The game serves the folder with its sources.
    std::filesystem::remove(source / "assets" / "fill" / "more.txt");
    Engine::InstalledContentOptions options;
    options.modsRoot = root;
    Engine::AssetFileSystem fs;
    REQUIRE(fs.initialize(root, root / "assets_dev", Engine::AssetScaleTier::X1, {}, "mm6", options));
    CHECK(fs.setPrivateMods({{"lantern", {"tables/quests.yml"}, {"assets"}}}));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod cook: a face atlas stands for the portrait frames it lists, and a release leaves them out")
{
    using namespace OpenYAMM::Game;
    CHECK(contentModFaceAtlasManifestName("Bloodmoon_Isle_Hunter01") == "faces_bloodmoon_isle_hunter.yml");
    CHECK(contentModFaceAtlasManifestName("pc23-56") == "faces_pc23.yml");
    CHECK(contentModFaceAtlasManifestName("ring").empty());
    CHECK(contentModFaceAtlasManifestName("07").empty());

    const std::string manifest = "schema_version: 1\nframe_width: 118\nframe_height: 158\ncolumns: 8\n"
                                 "frames: [Hunter01, hunter02, hunter03]\n";
    CHECK(contentModFaceAtlasFrames(manifest) == std::vector<std::string>{"hunter01", "hunter02", "hunter03"});
    CHECK(contentModFaceAtlasFrames("schema_version: 2\nframes: [a01]\n").empty());
    CHECK(contentModFaceAtlasFrames("frames: [").empty());

    const std::vector<std::string> files = {"assets/icons_x2/faces_hunter.yml", "assets/icons_x2/hunter01.png",
        "assets/icons_x2/hunter02.png", "assets/icons_x2/Hunter03.png", "assets/icons_x2/ring.png",
        "assets/icons_x2/deeper/faces_other.yml"};
    const std::set<std::string> leftOut = contentModFaceAtlasFramesLeftOut(files,
        [&manifest, &files](const std::string &file) { return file == files.front() ? manifest : std::string(); });
    CHECK(leftOut.contains("assets/icons_x2/hunter02.png"));
    CHECK(leftOut.contains("assets/icons_x2/hunter03.png"));
    CHECK_FALSE(leftOut.contains("assets/icons_x2/hunter01.png"));
    CHECK_FALSE(leftOut.contains("assets/icons_x2/ring.png"));
}

TEST_CASE("content mod cook: a save's fingerprint is the same on Android and desktop, and for the release ZIP")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path root = makeCookRoot();
    const std::filesystem::path mod = root / "mods" / "lantern";
    const std::string manifestText = cookedManifest("lantern");
    writeContentModTestFile(mod / "mod.yml", manifestText);
    writeContentModTestFile(mod / "tables" / "quests.yml", "- number: 150001\n  text: \"A quest\"\n");
    writeContentModTestFile(mod / "assets" / "lamp.oytex", "desktop");
    writeContentModTestFile(mod / "cooked" / "android" / "assets" / "lamp.oytex", "android");
    writeContentModTestFile(mod / "assets" / "icons_x2" / "faces_hunter.yml",
        "schema_version: 1\nframe_width: 2\nframe_height: 2\ncolumns: 8\nframes: [hunter01, hunter02]\n");
    writeContentModTestFile(mod / "assets" / "icons_x2" / "hunter01.png", "frame 1");
    writeContentModTestFile(mod / "assets" / "icons_x2" / "hunter02.png", "frame 2");

    writeContentModTestFile(mod / "assets/textures_x4/lant_wall.png", "master");
    writeContentModTestFile(mod / "assets/textures_x4/lant_wall.oytex", "wall");
    writeContentModTestFile(mod / "cooked/android/assets/textures_x2/lant_wall.oytex", "mobile wall");

    const auto fingerprint = [&](bool overlay)
    {
        InstalledContentOptions options;
        options.modsRoot = root / "mods";
        options.contentModAndroidOverlay = overlay;
        AssetFileSystem fs;
        REQUIRE(fs.initialize(root, root / "assets_dev", AssetScaleTier::X1, AssetScaleProfile(), "mm6", options));
        REQUIRE(fs.setPrivateMods(
            {{"lantern", {"tables/quests.yml"}, {"assets", std::string(ModAndroidOverlayFolder)}}}));
        const std::optional<std::string> digest = Game::contentModGameplayFingerprint(fs, "lantern", manifestText);
        REQUIRE(digest);
        return *digest;
    };

    const std::string desktop = fingerprint(false);
    CHECK(fingerprint(true) == desktop);

    // `oymap mod zip` leaves out the frames the atlas holds after the first: the same mod.
    std::filesystem::remove(mod / "assets" / "icons_x2" / "hunter02.png");
    std::filesystem::remove(mod / "assets/textures_x4/lant_wall.png");
    CHECK(fingerprint(false) == desktop);

    // The Android overlay is the mod's too: another cook is another mod.
    writeContentModTestFile(mod / "cooked" / "android" / "assets" / "lamp.oytex", "android, cooked again");
    CHECK(fingerprint(true) != desktop);
    std::filesystem::remove_all(root);
}
