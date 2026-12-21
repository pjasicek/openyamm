#include "core/Mods.h"
#include "core/RgbaPng.h"
#include "engine/render/CookedTextureHeader.h"
#include "engine/update/Sha256.h"
#include "game/content/ContentModMedia.h"
#include "game/content/ContentModInstaller.h"

#include "doctest/doctest.h"

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <vector>

// The cook check of `oymap mod check` and `oymap mod zip` (tools/cook_mod.py; docs/modding/TEXTURES_AND_PROPS.md
// "Cooking"): a half cook and a stale Android overlay are refused and no release ZIP is made of them; PNG art is
// noted with its cost and never refused.
namespace
{
using namespace OpenYAMM::Studio;

// Codec ids of engine/render/TextureBlockCodec.h, as the check sorts them into profiles.
constexpr uint64_t CodecBc7 = 1;
constexpr uint64_t CodecEtc2Rgba = 4;
constexpr uint64_t CodecAstc4x4 = 9;

std::filesystem::path cookScratch(const std::string &name)
{
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("oymap_cook_" + name + "_" + std::to_string(std::random_device{}()));
    std::filesystem::create_directories(root);
    return root;
}

void writeFile(const std::filesystem::path &path, const std::string &bytes)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << bytes;
}

std::string readFile(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    std::ostringstream bytes;
    bytes << file.rdbuf();
    return bytes.str();
}

// A content mod with nothing but its manifest, in a folder named after its id.
std::filesystem::path emptyMod(const std::filesystem::path &root)
{
    const std::filesystem::path folder = root / "cook_mod";
    writeFile(folder / "mod.yml",
        "format: 2\nid: cook_mod\nname: Cook Mod\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n");
    return folder;
}

// A cooked texture's header (engine/render/CookedTexture.cpp: fifteen little-endian u64 fields) with the fields the
// check reads: codec, semantic, alpha cutoff, mip levels and the hash of its source.
std::string cookedTexture(uint64_t codec, uint64_t sourceHash, uint64_t semantic = 0, uint64_t levels = 1)
{
    std::array<uint64_t, 15> fields = {};
    fields[0] = OpenYAMM::Engine::CookedTextureMagic;
    fields[1] = OpenYAMM::Engine::CookedTextureVersion;
    fields[2] = codec;
    fields[3] = semantic;
    fields[7] = levels;
    fields[8] = sourceHash;
    std::string bytes(sizeof(fields), '\0');
    std::memcpy(bytes.data(), fields.data(), sizeof(fields));
    return bytes;
}

std::string littleEndian(uint32_t value)
{
    return {static_cast<char>(value), static_cast<char>(value >> 8), static_cast<char>(value >> 16),
        static_cast<char>(value >> 24)};
}

// The cook check reads the header including its CRC. The tail distinguishes different source hashes.
std::string pngOfSize(uint32_t width, uint32_t height, const std::string &tail = {})
{
    const std::vector<uint8_t> png = encodeRgbaPng(width, height, std::vector<uint8_t>(width * height * 4));
    return std::string(png.begin(), png.begin() + 33) + tail;
}

// A glTF binary whose images are `embedded` PNG files in its buffer and `uris` external files.
std::string glbWithImages(const std::vector<std::string> &embedded, const std::vector<std::string> &uris)
{
    std::string bin;
    std::string views;
    std::string images;

    for (size_t index = 0; index < embedded.size(); ++index)
    {
        views += std::string(index == 0 ? "" : ",") + "{\"buffer\":0,\"byteOffset\":" + std::to_string(bin.size())
            + ",\"byteLength\":" + std::to_string(embedded[index].size()) + "}";
        images += std::string(index == 0 ? "" : ",") + "{\"bufferView\":" + std::to_string(index)
            + ",\"mimeType\":\"image/png\"}";
        bin += embedded[index];
        bin.resize((bin.size() + 3) / 4 * 4, '\0');
    }

    for (const std::string &uri : uris)
    {
        images += std::string(images.empty() ? "" : ",") + "{\"uri\":\"" + uri + "\"}";
    }

    std::string json = "{\"asset\":{\"version\":\"2.0\"},\"images\":[" + images + "]";

    if (!bin.empty())
    {
        json += ",\"buffers\":[{\"byteLength\":" + std::to_string(bin.size()) + "}],\"bufferViews\":[" + views + "]";
    }

    json += "}";
    json.resize((json.size() + 3) / 4 * 4, ' ');
    std::string chunks = littleEndian(static_cast<uint32_t>(json.size())) + "JSON" + json;

    if (!bin.empty())
    {
        chunks += littleEndian(static_cast<uint32_t>(bin.size())) + std::string("BIN\0", 4) + bin;
    }

    return "glTF" + littleEndian(2) + littleEndian(static_cast<uint32_t>(12 + chunks.size())) + chunks;
}

ModCheckReport checked(const std::filesystem::path &folder)
{
    ModCheckRequest request;
    request.modFolder = folder;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    return report;
}

// How many of the lines hold every one of the words.
size_t linesWith(const std::vector<std::string> &lines, const std::vector<std::string> &words)
{
    return static_cast<size_t>(std::count_if(lines.begin(), lines.end(), [&words](const std::string &line)
        {
            return std::all_of(words.begin(), words.end(),
                [&line](const std::string &word) { return line.find(word) != std::string::npos; });
        }));
}

std::string joined(const std::vector<std::string> &lines)
{
    std::string text;

    for (const std::string &line : lines)
    {
        text += line + "\n";
    }

    return text;
}

// The source hash tools/cook_mod.py writes into a face atlas: the first 64 bits of the SHA-256 over its frames'
// SHA-256 texts, in order.
uint64_t faceSetSourceHash(const std::vector<std::string> &frames)
{
    std::string combined;

    for (const std::string &frame : frames)
    {
        combined += OpenYAMM::Engine::sha256Hex(frame.data(), frame.size());
    }

    return std::stoull(OpenYAMM::Engine::sha256Hex(combined.data(), combined.size()).substr(0, 16), nullptr, 16);
}
}

TEST_CASE("mod cook check: a texture cooked for both profiles is clean; a half cook is refused and makes no ZIP")
{
    const std::filesystem::path root = cookScratch("half");
    const std::filesystem::path folder = emptyMod(root);
    const std::string texture = "models/textures/stone.oytex";
    writeFile(folder / "assets" / texture, cookedTexture(CodecBc7, 77));
    writeFile(folder / "cooked" / "android" / "assets" / texture, cookedTexture(CodecEtc2Rgba, 77));

    ModCheckReport report = checked(folder);
    CHECK_MESSAGE(report.clean(), joined(report.problems));
    CHECK(report.notes.empty());
    // Both profiles are the mod's files: neither is reported as a file the game does not serve.
    CHECK(linesWith(report.warnings, {"stone.oytex"}) == 0);
    ModZipResult zip;
    std::string error;
    REQUIRE_MESSAGE(zipMod(folder, root / "dist", zip, error), error);
    CHECK(zip.fileCount == 3);

    // The desktop texture alone, which is what breaks on Android.
    std::filesystem::remove(folder / "cooked" / "android" / "assets" / texture);
    report = checked(folder);
    CHECK_FALSE(report.clean());
    CHECK(linesWith(report.problems, {"assets/" + texture, "no Android counterpart in cooked/android/assets/",
        "a half cook", "tools/cook_mod.py " + folder.generic_string()}) == 1);
    CHECK(report.problems.size() == 1);
    CHECK_FALSE(zipMod(folder, root / "dist_half", zip, error));
    CHECK(error.find("no Android counterpart") != std::string::npos);
    CHECK_FALSE(std::filesystem::exists(root / "dist_half"));

    // The Android texture alone.
    std::filesystem::rename(folder / "assets" / texture, root / "stone.oytex");
    writeFile(folder / "cooked" / "android" / "assets" / texture, cookedTexture(CodecEtc2Rgba, 77));
    report = checked(folder);
    CHECK(linesWith(report.problems, {"cooked/android/assets/" + texture, "no desktop counterpart in assets/",
        "a half cook"}) == 1);
    CHECK(report.problems.size() == 1);
    CHECK_FALSE(zipMod(folder, root / "dist_half", zip, error));
    CHECK(error.find("no desktop counterpart") != std::string::npos);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod cook check: a stale Android overlay, a texture in the other profile's place and a broken one are "
          "refused")
{
    const std::filesystem::path root = cookScratch("stale");
    const std::filesystem::path folder = emptyMod(root);
    const std::filesystem::path desktop = folder / "assets" / "models" / "textures";
    const std::filesystem::path android = folder / "cooked" / "android" / "assets" / "models" / "textures";

    // Cooked from another source than its desktop counterpart: the overlay was not cooked again after a change.
    writeFile(desktop / "source.oytex", cookedTexture(CodecBc7, 100));
    writeFile(android / "source.oytex", cookedTexture(CodecEtc2Rgba, 99));
    // Cooked for another use: a colour texture against a normal map, and one with mips against one without.
    writeFile(desktop / "use.oytex", cookedTexture(CodecBc7, 5, 0));
    writeFile(android / "use.oytex", cookedTexture(CodecEtc2Rgba, 5, 1));
    writeFile(desktop / "mips.oytex", cookedTexture(CodecBc7, 6, 0, 9));
    writeFile(android / "mips.oytex", cookedTexture(CodecEtc2Rgba, 6, 0, 1));
    // A pair that is right, beside them.
    writeFile(desktop / "fresh.oytex", cookedTexture(CodecBc7, 8, 0, 9));
    writeFile(android / "fresh.oytex", cookedTexture(CodecEtc2Rgba, 8, 0, 7));

    ModCheckReport report = checked(folder);
    CHECK_FALSE(report.clean());

    for (const char *pName : {"source.oytex", "use.oytex", "mips.oytex"})
    {
        CAPTURE(pName);
        CHECK(linesWith(report.problems, {std::string("assets/models/textures/") + pName,
            "its Android counterpart was cooked from another source or for another use", "a stale cook",
            "tools/cook_mod.py"}) == 1);
    }

    CHECK(linesWith(report.problems, {"fresh.oytex"}) == 0);
    CHECK_MESSAGE(report.problems.size() == 3, joined(report.problems));
    ModZipResult zip;
    std::string error;
    CHECK_FALSE(zipMod(folder, root / "dist", zip, error));
    CHECK(error.find("a stale cook") != std::string::npos);
    CHECK(error.find("and 2 more: oymap mod check") != std::string::npos);

    // A desktop texture copied into the overlay (and the other way round) is named as such, not as a pair.
    std::filesystem::remove_all(desktop);
    std::filesystem::remove_all(android);
    writeFile(desktop / "swap.oytex", cookedTexture(CodecEtc2Rgba, 3));
    writeFile(android / "swap.oytex", cookedTexture(CodecBc7, 3));
    report = checked(folder);
    CHECK(linesWith(report.problems, {"assets/models/textures/swap.oytex", "cooked for the Android profile",
        "in the desktop profile's place"}) == 1);
    CHECK(linesWith(report.problems, {"cooked/android/assets/models/textures/swap.oytex",
        "cooked for the desktop profile", "in the android profile's place"}) == 1);
    CHECK_MESSAGE(report.problems.size() == 2, joined(report.problems));

    // A file that is no cooked texture of this version.
    writeFile(desktop / "swap.oytex", "not a texture");
    writeFile(android / "swap.oytex", cookedTexture(CodecEtc2Rgba, 3));
    report = checked(folder);
    CHECK(linesWith(report.problems, {"assets/models/textures/swap.oytex", "not a cooked texture of version",
        "cook it again"}) == 1);
    CHECK_MESSAGE(report.problems.size() == 1, joined(report.problems));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod cook check: PNG art is noted with its cost and the cook command, never refused, and it ships")
{
    const std::filesystem::path root = cookScratch("png");
    const std::filesystem::path folder = emptyMod(root);
    // A model with two PNG textures in its GLB, and a portrait set of 40 frames with no atlas.
    writeFile(folder / "assets" / "models" / "idol.glb",
        glbWithImages({pngOfSize(1024, 1024), pngOfSize(512, 512)}, {}));

    for (int frame = 1; frame <= 40; ++frame)
    {
        const std::string number = (frame < 10 ? "0" : "") + std::to_string(frame);
        writeFile(folder / "assets" / "icons_x2" / ("cook_mod_hero" + number + ".png"), pngOfSize(96, 112));
    }

    // What the game's own packs keep as PNG too gets no note: a single icon, a listing picture.
    writeFile(folder / "assets" / "icons_x2" / "cook_mod_ring.png", pngOfSize(128, 128));
    writeFile(folder / "assets" / "icons_x2" / "cook_mod_pair01.png", pngOfSize(96, 112));
    writeFile(folder / "assets" / "icons_x2" / "cook_mod_pair02.png", pngOfSize(96, 112));

    const ModCheckReport report = checked(folder);
    CHECK_MESSAGE(report.clean(), joined(report.problems));
    CHECK_MESSAGE(report.notes.size() == 2, joined(report.notes));
    // 1024x1024 and 512x512 as RGBA8 with mips: 5 MiB * 4 / 3.
    CHECK(linesWith(report.notes, {"assets/models/idol.glb: 2 PNG textures in the GLB", "about 6.7 MiB of GPU memory",
        "tools/install_model.py --mod " + folder.generic_string(), "TEXTURES_AND_PROPS.md"}) == 1);
    CHECK(linesWith(report.notes, {"assets/icons_x2/cook_mod_hero01.png ...: 40 portrait frames of 96x112",
        "without a face atlas", "42 KiB", "tools/cook_mod.py " + folder.generic_string()}) == 1);

    // The report's JSON carries the notes for the registry's check.
    JsonWriter writer(false);
    writer.beginObject();
    writeModCheckReport(report, writer);
    writer.endObject();
    const std::string json = writer.take();
    CHECK(json.find("\"notes\":[\"") != std::string::npos);
    CHECK(json.find("40 portrait frames") != std::string::npos);

    // Uncooked art ships as it is: every file is in the ZIP, and the game's installer takes it.
    ModZipResult zip;
    std::string error;
    REQUIRE_MESSAGE(zipMod(folder, root / "dist", zip, error), error);
    CHECK(zip.fileCount == 45);
    OpenYAMM::Game::ContentModInstallResult installed;
    REQUIRE_MESSAGE(OpenYAMM::Game::installContentMod(zip.file, root / "mods", installed, error), error);
    CHECK(std::filesystem::is_regular_file(root / "mods" / "cook_mod" / "assets" / "icons_x2" / "cook_mod_hero40.png"));

    // One frame fewer is no portrait set (the cook's rule: at least 40 frames numbered from 01): no note.
    std::filesystem::remove(folder / "assets" / "icons_x2" / "cook_mod_hero40.png");
    CHECK(linesWith(checked(folder).notes, {"portrait frames"}) == 0);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod cook check: only the x4 and x2 cooks of a wall ship, with one source and matching logical size")
{
    const std::filesystem::path root = cookScratch("wall");
    const std::filesystem::path folder = emptyMod(root);
    const auto master = folder / "assets/textures_x4/cook_wall.png";
    const auto desktop = folder / "assets/textures_x4/cook_wall.oytex";
    const auto mobile = folder / "cooked/android/assets/textures_x2/cook_wall.oytex";
    const std::string png = pngOfSize(128, 64);
    writeFile(master, png);
    ModZipResult zip;
    std::string error;
    CHECK_FALSE(zipMod(folder, root / "dist", zip, error));
    CHECK(error.find("missing surface cook") != std::string::npos);
    const auto misplaced = folder / "assets/textures_x2/cook_wall.png";
    writeFile(misplaced, png);
    CHECK(linesWith(checked(folder).problems, {"PNG masters directly in assets/textures_x4/"}) == 1);
    std::filesystem::remove(misplaced);

    const uint64_t hash = std::stoull(OpenYAMM::Engine::sha256Hex(png.data(), png.size()).substr(0, 16), nullptr, 16);
    const auto surface = [hash](uint64_t codec, uint64_t width, uint64_t levels)
    {
        std::array<uint64_t, 15> fields = {OpenYAMM::Engine::CookedTextureMagic,
            OpenYAMM::Engine::CookedTextureVersion, codec, 1, 0, width, width / 2, levels, hash, 0, 0, 1};
        return std::string(reinterpret_cast<const char *>(fields.data()), sizeof(fields)) + "x";
    };
    writeFile(desktop, surface(CodecBc7, 128, 8));
    writeFile(mobile, surface(CodecAstc4x4, 128, 8));
    CHECK(linesWith(checked(folder).problems, {"half-size x2"}) == 1);
    writeFile(mobile, surface(CodecAstc4x4, 64, 7));
    const auto report = checked(folder);
    REQUIRE_MESSAGE(report.clean(), joined(report.problems));
    REQUIRE_MESSAGE(zipMod(folder, root / "dist", zip, error), error);
    CHECK(zip.fileCount == 3);
    writeFile(master, png + "changed");
    CHECK_FALSE(zipMod(folder, root / "stale", zip, error));
    CHECK(error.find("stale cook") != std::string::npos);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod cook check: a loading picture's cooked page replaces its PNG in the ZIP and the save's fingerprint")
{
    const std::filesystem::path root = cookScratch("page");
    const std::filesystem::path folder = root / "cook_mod";
    writeFile(folder / "mod.yml",
        "format: 2\nid: cook_mod\nname: Cook Mod\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
        "tables:\n  - {table: loading_pictures, append: tables/loading_pictures.yml}\n");
    writeFile(folder / "tables" / "loading_pictures.yml", "- {map: cook_mod_isle.odm, picture: cook_mod_loading}\n");
    const std::filesystem::path icons = folder / "assets" / "icons_x2";
    // The page records its picture's hash, as tools/cook_mod.py writes it (a stale page is refused:
    // ModPathSp2Tests.cpp).
    const std::string painting = pngOfSize(1600, 900, "the painting");
    writeFile(icons / "cook_mod_loading.png", painting);
    writeFile(icons / "cook_mod_loading.oytex", cookedTexture(CodecBc7, faceSetSourceHash({painting})));
    writeFile(folder / "cooked" / "android" / "assets" / "icons_x2" / "cook_mod_loading.oytex",
        cookedTexture(CodecAstc4x4, faceSetSourceHash({painting})));
    // An icon with no cooked page, and a PNG beside a cooked texture that is no loading picture: both ship.
    writeFile(icons / "cook_mod_ring.png", pngOfSize(128, 128));
    writeFile(icons / "cook_mod_banner.png", pngOfSize(256, 64));
    writeFile(icons / "cook_mod_banner.oytex", cookedTexture(CodecBc7, 42));
    writeFile(folder / "cooked" / "android" / "assets" / "icons_x2" / "cook_mod_banner.oytex",
        cookedTexture(CodecAstc4x4, 42));

    ModZipResult zip;
    std::string error;
    REQUIRE_MESSAGE(zipMod(folder, root / "dist", zip, error), error);
    // mod.yml, the table, both pages, the ring, the banner's PNG and both of its textures.
    CHECK(zip.fileCount == 8);
    OpenYAMM::Game::ContentModInstallResult installed;
    REQUIRE_MESSAGE(OpenYAMM::Game::installContentMod(zip.file, root / "mods", installed, error), error);
    const std::filesystem::path installedIcons = root / "mods" / "cook_mod" / "assets" / "icons_x2";
    CHECK_FALSE(std::filesystem::exists(installedIcons / "cook_mod_loading.png"));
    CHECK(std::filesystem::is_regular_file(installedIcons / "cook_mod_loading.oytex"));
    CHECK(std::filesystem::is_regular_file(installedIcons / "cook_mod_ring.png"));
    CHECK(std::filesystem::is_regular_file(installedIcons / "cook_mod_banner.png"));

    // What the ZIP leaves out is what the save's fingerprint leaves out (contentModGameplayFingerprint takes the same
    // contentModCookedSourcesLeftOut; tests/ContentModMediaTests.cpp checks the fingerprints themselves).
    const auto readText = [&folder](const std::string &file) { return readFile(folder / file); };
    const std::set<std::string> leftOut = OpenYAMM::Game::contentModCookedSourcesLeftOut(
        readText("mod.yml"), {"tables/loading_pictures.yml", "assets/icons_x2/cook_mod_loading.png",
            "assets/icons_x2/cook_mod_loading.oytex", "assets/icons_x2/cook_mod_banner.png",
            "assets/icons_x2/cook_mod_banner.oytex"}, readText);
    CHECK(leftOut == std::set<std::string>{"assets/icons_x2/cook_mod_loading.png"});

    // Without its page the PNG is the picture: it ships.
    std::filesystem::remove(icons / "cook_mod_loading.oytex");
    std::filesystem::remove(folder / "cooked" / "android" / "assets" / "icons_x2" / "cook_mod_loading.oytex");
    REQUIRE_MESSAGE(zipMod(folder, root / "dist_png", zip, error), error);
    CHECK(zip.fileCount == 7);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod cook check: a face atlas covers its frames in the ZIP; changed frames make it stale; a model needs its "
          "cooked textures")
{
    const std::filesystem::path root = cookScratch("atlas");
    const std::filesystem::path folder = emptyMod(root);
    const std::filesystem::path icons = folder / "assets" / "icons_x2";
    const std::filesystem::path androidIcons = folder / "cooked" / "android" / "assets" / "icons_x2";
    std::vector<std::string> frames;
    std::string manifest = "schema_version: 1\nframes:\n";

    for (int frame = 1; frame <= 40; ++frame)
    {
        const std::string name = std::string("cook_mod_hero") + (frame < 10 ? "0" : "") + std::to_string(frame);
        frames.push_back(pngOfSize(96, 112, "frame " + std::to_string(frame)));
        writeFile(icons / (name + ".png"), frames.back());
        manifest += "  - " + name + "\n";
    }

    writeFile(icons / "faces_cook_mod_hero.yml", manifest);
    writeFile(icons / "faces_cook_mod_hero.oytex", cookedTexture(CodecBc7, faceSetSourceHash(frames)));
    writeFile(androidIcons / "faces_cook_mod_hero.oytex", cookedTexture(CodecAstc4x4, faceSetSourceHash(frames)));

    ModCheckReport report = checked(folder);
    CHECK_MESSAGE(report.clean(), joined(report.problems));
    CHECK_MESSAGE(report.notes.empty(), joined(report.notes));

    // The ZIP holds the manifest, both atlases, mod.yml and the first frame; frames 02 to 40 are drawn from the atlas.
    ModZipResult zip;
    std::string error;
    REQUIRE_MESSAGE(zipMod(folder, root / "dist", zip, error), error);
    CHECK(zip.fileCount == 5);
    OpenYAMM::Game::ContentModInstallResult installed;
    REQUIRE_MESSAGE(OpenYAMM::Game::installContentMod(zip.file, root / "mods", installed, error), error);
    const std::filesystem::path installedIcons = root / "mods" / "cook_mod" / "assets" / "icons_x2";
    CHECK(std::filesystem::is_regular_file(installedIcons / "cook_mod_hero01.png"));
    CHECK_FALSE(std::filesystem::exists(installedIcons / "cook_mod_hero02.png"));
    CHECK(std::filesystem::is_regular_file(
        root / "mods" / "cook_mod" / "cooked" / "android" / "assets" / "icons_x2" / "faces_cook_mod_hero.oytex"));
    // The installed release, with only the first frame left, still checks clean: fewer than 40 frames are no set.
    report = checked(root / "mods" / "cook_mod");
    CHECK_MESSAGE(report.clean(), joined(report.problems));
    CHECK_MESSAGE(report.notes.empty(), joined(report.notes));

    // A frame repainted after the cook: both atlases are older than their frames.
    writeFile(icons / "cook_mod_hero07.png", pngOfSize(96, 112, "repainted"));
    report = checked(folder);
    CHECK(linesWith(report.problems, {"assets/icons_x2/faces_cook_mod_hero.oytex", "older than its frames",
        "a stale cook", "tools/cook_mod.py"}) == 1);
    CHECK_MESSAGE(report.problems.size() == 1, joined(report.problems));
    CHECK_FALSE(zipMod(folder, root / "dist_stale", zip, error));
    CHECK(error.find("older than its frames") != std::string::npos);
    writeFile(icons / "cook_mod_hero07.png", frames[6]);
    CHECK(checked(folder).clean());

    // A manifest whose atlas is gone (the HUD reads both), and the Android atlas left without its counterpart.
    std::filesystem::remove(icons / "faces_cook_mod_hero.oytex");
    report = checked(folder);
    CHECK(linesWith(report.problems, {"assets/icons_x2/faces_cook_mod_hero.yml",
        "its atlas faces_cook_mod_hero.oytex is missing"}) == 1);
    CHECK(linesWith(report.problems, {"cooked/android/assets/icons_x2/faces_cook_mod_hero.oytex",
        "no desktop counterpart"}) == 1);
    // Without its atlas the set is uncooked art again: noted.
    CHECK(linesWith(report.notes, {"40 portrait frames", "without a face atlas"}) == 1);
    writeFile(icons / "faces_cook_mod_hero.oytex", cookedTexture(CodecBc7, faceSetSourceHash(frames)));
    CHECK(checked(folder).clean());

    // A cooked model names its textures by path: one present in both profiles, one missing.
    writeFile(folder / "assets" / "models" / "textures" / "aa.oytex", cookedTexture(CodecBc7, 1));
    writeFile(folder / "cooked" / "android" / "assets" / "models" / "textures" / "aa.oytex",
        cookedTexture(CodecEtc2Rgba, 1));
    writeFile(folder / "assets" / "models" / "idol.glb",
        glbWithImages({}, {"textures/aa.oytex", "textures/bb.oytex"}));
    report = checked(folder);
    CHECK(linesWith(report.problems, {"assets/models/idol.glb", "its texture textures/bb.oytex is missing"}) == 1);
    CHECK(linesWith(report.problems, {"aa.oytex"}) == 0);
    CHECK_MESSAGE(report.problems.size() == 1, joined(report.problems));
    CHECK(report.notes.empty());
    std::filesystem::remove_all(root);
}
