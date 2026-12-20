#include "cli/Commands.h"
#include "core/Mods.h"
#include "core/OutdoorModelCopies.h"
#include "engine/render/CookedTextureHeader.h"
#include "engine/update/Sha256.h"

#include "doctest/doctest.h"

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <random>
#include <sstream>
#include <string>
#include <vector>

// The modder's path after the second round of reviews (package SP2 of the content mod finish, 2026-12-20): a release's
// audit of a map with copied shipped models, a loading picture edited after its cook, a mod sound without its clip,
// a translation add-on's texts from the mod it translates, records only in declared ranges, and a project's preview
// built against the mount.
namespace
{
using namespace OpenYAMM::Studio;

const std::filesystem::path Sp2Repository = std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR).parent_path();
const std::filesystem::path Sp2Example =
    Sp2Repository / "examples" / "mods" / "bloodmoon_isle" / "mods" / "bloodmoon_isle";
const std::filesystem::path Sp2AddOns = Sp2Repository / "tests" / "fixtures" / "mod_addons";

std::filesystem::path sp2Scratch(const std::string &name)
{
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("oymap_sp2_" + name + "_" + std::to_string(std::random_device{}()));
    std::filesystem::create_directories(root);
    return root;
}

void sp2Write(const std::filesystem::path &path, const std::string &bytes)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << bytes;
}

std::string sp2Read(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    std::ostringstream bytes;
    bytes << file.rdbuf();
    return bytes.str();
}

bool sp2Any(const std::vector<std::string> &lines, const std::string &part)
{
    return std::any_of(lines.begin(), lines.end(),
        [&part](const std::string &line) { return line.find(part) != std::string::npos; });
}

std::string sp2Joined(const std::vector<std::string> &lines)
{
    std::string text;

    for (const std::string &line : lines)
    {
        text += line + "\n";
    }

    return text;
}

ModCheckReport sp2Check(const std::filesystem::path &folder, const std::filesystem::path &modsRoot = {})
{
    ModCheckRequest request;
    request.modFolder = folder;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    request.modsRoot = modsRoot;
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    return report;
}

// A cooked texture's header with the codec and the hash of its source (ModCookCheckTests.cpp has the layout).
std::string sp2Cooked(uint64_t codec, uint64_t sourceHash)
{
    std::array<uint64_t, 15> fields = {};
    fields[0] = OpenYAMM::Engine::CookedTextureMagic;
    fields[1] = OpenYAMM::Engine::CookedTextureVersion;
    fields[2] = codec;
    fields[7] = 1;
    fields[8] = sourceHash;
    std::string bytes(sizeof(fields), '\0');
    std::memcpy(bytes.data(), fields.data(), sizeof(fields));
    return bytes;
}

// The source hash tools/cook_mod.py records in a loading picture's page: the first 64 bits of the SHA-256 of the
// picture's SHA-256 text.
uint64_t sp2PageHash(const std::string &picture)
{
    const std::string combined = OpenYAMM::Engine::sha256Hex(picture.data(), picture.size());
    return std::stoull(OpenYAMM::Engine::sha256Hex(combined.data(), combined.size()).substr(0, 16), nullptr, 16);
}

// The start of a PNG file to its IHDR chunk; `tail` makes two pictures differ.
std::string sp2Png(const std::string &tail)
{
    const auto bigEndian = [](uint32_t value)
    {
        return std::string{static_cast<char>(value >> 24), static_cast<char>(value >> 16),
            static_cast<char>(value >> 8), static_cast<char>(value)};
    };
    return std::string("\x89PNG\r\n\x1a\n", 8) + bigEndian(13) + "IHDR" + bigEndian(1600) + bigEndian(900)
        + std::string("\x08\x06\x00\x00\x00", 5) + tail;
}

// The example's new maps installed into a staged mount as the registry's review does (openyamm-mods
// tools/review_mount.py): each map with its companions, its script to events/maps/; `withCopies` adds the map's
// model copy list (maps/<stem>.model_copies.yml).
std::filesystem::path sp2ReviewMount(const std::filesystem::path &root, bool withCopies)
{
    const std::filesystem::path mount = root / (withCopies ? "mount_copies" : "mount_plain");
    std::vector<std::string> tables;
    std::vector<std::string> warnings;
    std::string error;
    REQUIRE_MESSAGE(stageContentMod(Sp2Example, OPENYAMM_DEV_ASSETS_DIR, mount, tables, warnings, error), error);
    std::vector<std::string> suffixes = {".odm", ".scene.yml", ".lighting", ".lamps", ".landshade", ".nav", ".render"};

    if (withCopies)
    {
        suffixes.push_back(ModelCopiesFileSuffix);
    }

    const std::filesystem::path maps = mount / "worlds" / "mm7" / "maps";
    std::filesystem::create_directories(maps);

    for (const std::string &suffix : suffixes)
    {
        const std::filesystem::path source = Sp2Example / "maps" / ("bloodmoonisle" + suffix);

        if (std::filesystem::is_regular_file(source))
        {
            std::filesystem::copy_file(source, maps / source.filename());
        }
    }

    sp2Write(mount / "worlds" / "mm7" / "events" / "maps" / "bloodmoonisle.lua",
        sp2Read(Sp2Example / "maps" / "bloodmoonisle.lua"));
    return mount;
}
}

TEST_CASE("mod path sp2: a release's map with copied shipped models passes the strict audit with its copy list")
{
    const std::filesystem::path copies = Sp2Example / "maps" / ("bloodmoonisle" + std::string(ModelCopiesFileSuffix));
    REQUIRE_MESSAGE(std::filesystem::is_regular_file(copies), "the example lacks its copy list: run its pack.sh");
    // The pack writes it and it is no file the check reports as undeclared.
    CHECK(sp2Read(copies).find("(oymap mod pack --format 2)") != std::string::npos);
    const ModCheckReport report = sp2Check(Sp2Example, Sp2Example.parent_path());
    INFO(sp2Joined(report.warnings));
    CHECK_FALSE(sp2Any(report.warnings, ModelCopiesFileSuffix));

    const std::filesystem::path root = sp2Scratch("audit");
    const std::string assets = OPENYAMM_DEV_ASSETS_DIR;

    // Without the list the boat's overlaps, Evenmorn's own, are faults of the map.
    const std::filesystem::path plain = sp2ReviewMount(root, false);
    CHECK(runAudit({"bloodmoonisle.odm", "--world", "mm7", "--assets", assets, "--mount", plain.string(), "--strict"})
        != 0);

    // With it the audit compares the boat with the shipped model face by face and passes.
    const std::filesystem::path listed = sp2ReviewMount(root, true);
    CHECK(runAudit({"bloodmoonisle.odm", "--world", "mm7", "--assets", assets, "--mount", listed.string(), "--strict"})
        == 0);

    // A list that names a model the map does not hold as copied hides nothing: the copy is compared with the shipped
    // faces, so a list naming other shipped models leaves the boat's pairs faults.
    std::string text = sp2Read(listed / "worlds" / "mm7" / "maps" / copies.filename());
    const size_t source = text.find("Boat 201_S");
    REQUIRE(source != std::string::npos);
    text.replace(source, 10, "Boat 299_S");
    sp2Write(listed / "worlds" / "mm7" / "maps" / copies.filename(), text);
    CHECK(runAudit({"bloodmoonisle.odm", "--world", "mm7", "--assets", assets, "--mount", listed.string(), "--strict"})
        != 0);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path sp2: a loading picture edited after its cook stops the check and the ZIP")
{
    const std::filesystem::path root = sp2Scratch("page");
    const std::filesystem::path folder = root / "page_mod";
    sp2Write(folder / "mod.yml",
        "format: 2\nid: page_mod\nname: Page Mod\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
        "tables:\n  - {table: loading_pictures, append: tables/loading_pictures.yml}\n");
    sp2Write(folder / "tables" / "loading_pictures.yml", "- {map: page_mod_isle.odm, picture: page_mod_loading}\n");
    const std::filesystem::path picture = folder / "assets" / "icons_x2" / "page_mod_loading.png";
    const std::filesystem::path desktop = folder / "assets" / "icons_x2" / "page_mod_loading.oytex";
    const std::filesystem::path android =
        folder / "cooked" / "android" / "assets" / "icons_x2" / "page_mod_loading.oytex";
    const std::string painted = sp2Png("as cooked");
    sp2Write(picture, painted);
    sp2Write(desktop, sp2Cooked(1, sp2PageHash(painted)));
    sp2Write(android, sp2Cooked(9, sp2PageHash(painted)));

    ModCheckReport report = sp2Check(folder);
    CHECK_FALSE(sp2Any(report.problems, "page_mod_loading"));
    ModZipResult zip;
    std::string error;
    REQUIRE_MESSAGE(zipMod(folder, root / "dist", zip, error), error);

    // Painted again and not cooked: the ZIP would leave out the new picture and ship the old page.
    sp2Write(picture, sp2Png("painted again"));
    report = sp2Check(folder);
    CHECK(sp2Any(report.problems, "assets/icons_x2/page_mod_loading.oytex: older than its picture "
        "assets/icons_x2/page_mod_loading.png, which oymap mod zip leaves out"));
    CHECK_FALSE(zipMod(folder, root / "dist_stale", zip, error));
    CHECK(error.find("older than its picture") != std::string::npos);
    CHECK_FALSE(std::filesystem::exists(root / "dist_stale"));

    // A page without its picture is taken as it is.
    std::filesystem::remove(picture);
    report = sp2Check(folder);
    CHECK_FALSE(sp2Any(report.problems, "page_mod_loading"));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path sp2: a mod's sound needs its clip, as the game's sound catalogue requires")
{
    const std::filesystem::path root = sp2Scratch("sound");
    const std::filesystem::path folder = root / "sound_mod";
    sp2Write(folder / "mod.yml",
        "format: 2\nid: sound_mod\nname: Sound Mod\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
        "idRanges:\n  sounds: {begin: 38101, end: 38109}\n"
        "tables:\n  - {table: sounds, append: tables/sounds.yml}\n");
    sp2Write(folder / "tables" / "sounds.yml", "- {number: 38101, name: sound_mod_bell, positional: 3D}\n");

    ModCheckReport report = sp2Check(folder);
    INFO(sp2Joined(report.problems));
    CHECK(sp2Any(report.problems, "tables/sounds.yml"));
    CHECK(sp2Any(report.problems, "assets/audio/sound_mod_bell.wav"));

    sp2Write(folder / "assets" / "audio" / "sound_mod_bell.wav", "RIFF");
    report = sp2Check(folder);
    INFO(sp2Joined(report.problems));
    CHECK_FALSE(sp2Any(report.problems, "sound_mod_bell"));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path sp2: a translation add-on's texts are those of the mod it translates")
{
    // The registry's add-on fixtures, with the target's two maps as placeholder files (the fixture leaves them out;
    // nothing here reads them).
    const std::filesystem::path mods = sp2Scratch("addons");
    std::filesystem::copy(Sp2AddOns, mods, std::filesystem::copy_options::recursive);
    sp2Write(mods / "isle_target" / "maps" / "targetisle.odm", "placeholder");
    sp2Write(mods / "isle_target" / "maps" / "targetcave.blv", "placeholder");
    const std::filesystem::path addOn = mods / "isle_target_de";
    const ModCheckReport report = sp2Check(addOn, mods);
    INFO(sp2Joined(report.problems));
    INFO(sp2Joined(report.warnings));
    CHECK_FALSE(sp2Any(report.warnings, "stale"));

    // The add-on's template holds the target's entries (its header names both).
    std::string targetPot;
    std::string addOnPot;
    std::vector<std::string> warnings;
    std::string error;
    REQUIRE_MESSAGE(contentModPot(mods / "isle_target", OPENYAMM_DEV_ASSETS_DIR, targetPot, warnings, error, mods),
        error);
    REQUIRE_MESSAGE(contentModPot(addOn, OPENYAMM_DEV_ASSETS_DIR, addOnPot, warnings, error, mods), error);
    CHECK(addOnPot.find("msgid \"Target Isle\"") != std::string::npos);
    CHECK(addOnPot.find("translated by the add-on isle_target_de") != std::string::npos);
    CHECK(addOnPot.substr(addOnPot.find("\n\n")) == targetPot.substr(targetPot.find("\n\n")));

    // Without the target there is nothing to extract from: refused, never an empty template.
    const std::filesystem::path empty = sp2Scratch("addon");
    addOnPot.clear();
    CHECK_FALSE(contentModPot(addOn, OPENYAMM_DEV_ASSETS_DIR, addOnPot, warnings, error, empty));
    CHECK(error.find("isle_target") != std::string::npos);
    CHECK(addOnPot.empty());
    std::filesystem::remove_all(empty);

    // A catalogue entry the target does not have is stale, named against the target.
    std::ofstream(addOn / "languages" / "de" / "text" / "mod.po", std::ios::app)
        << "\nmsgctxt \"map:gone.name\"\nmsgid \"Gone Isle\"\nmsgstr \"Fort\"\n";
    const ModCheckReport stale = sp2Check(addOn, mods);
    CHECK(sp2Any(stale.warnings, "the mod it translates, isle_target, does not have (stale"));
    std::filesystem::remove_all(mods);
}

TEST_CASE("mod path sp2: a record the mod adds lies in a range it declares, as the game refuses it otherwise")
{
    const std::filesystem::path root = sp2Scratch("ranges");
    const std::filesystem::path folder = root / "range_mod";
    sp2Write(folder / "mod.yml",
        "format: 2\nid: range_mod\nname: Range Mod\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
        "idRanges:\n  sounds: {begin: 38101, end: 38109}\n"
        "tables:\n  - {table: sounds, append: tables/sounds.yml}\n");
    sp2Write(folder / "assets" / "audio" / "range_mod_bell.wav", "RIFF");
    sp2Write(folder / "tables" / "sounds.yml", "- {number: 38101, name: range_mod_bell, positional: 3D}\n");
    ModCheckReport report = sp2Check(folder);
    CHECK_MESSAGE(report.clean(), sp2Joined(report.problems));

    // Without the block the record is refused, whatever number it takes.
    std::string manifest = sp2Read(folder / "mod.yml");
    manifest.erase(manifest.find("idRanges:"), manifest.find("tables:") - manifest.find("idRanges:"));
    sp2Write(folder / "mod.yml", manifest);
    report = sp2Check(folder);
    CHECK_FALSE(report.clean());
    CHECK(sp2Any(report.problems, "needs a range of the mod's own: declare idRanges sounds"));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path sp2: a world's range holds the lookups its contributions add rows to, as the game reads it")
{
    if (!std::filesystem::is_regular_file(std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR) / "worlds" / "xeen"
            / "world.yml"))
    {
        MESSAGE("no Xeen world in the development assets: skipped");
        return;
    }

    // Xeen's npc_topics 40000-49999 also number its npc_topic_text.txt rows, in the npc_texts lookup.
    const std::filesystem::path root = sp2Scratch("world_lookup");
    const std::filesystem::path folder = root / "lookup_mod";
    sp2Write(folder / "mod.yml",
        "format: 2\nid: lookup_mod\nname: Lookup Mod\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
        "idRanges:\n  npc_texts: {begin: 40100, end: 40149}\n");
    const ModCheckReport report = sp2Check(folder);
    INFO(sp2Joined(report.problems));
    CHECK(sp2Any(report.problems, "world xeen"));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path sp2: a project's audit builds its preview against the mount, where the mod's records are")
{
    const std::filesystem::path root = sp2Scratch("preview");
    const std::filesystem::path project = root / "isle";
    std::filesystem::copy(Sp2Repository / "examples" / "mods" / "bloodmoon_isle" / "studio" / "isle", project,
        std::filesystem::copy_options::recursive);
    std::filesystem::remove_all(project / "bake");
    std::vector<std::string> tables;
    std::vector<std::string> warnings;
    std::string error;
    REQUIRE_MESSAGE(stageContentMod(Sp2Example, OPENYAMM_DEV_ASSETS_DIR, root / "mount", tables, warnings, error),
        error);
    const std::string assets = OPENYAMM_DEV_ASSETS_DIR;

    // The isle's surf names the mod's sound: without the mount the preview does not build.
    CHECK(runAudit({project.string(), "--assets", assets}) != 0);
    CHECK(runAudit({project.string(), "--assets", assets, "--mount", (root / "mount").string()}) == 0);
    std::filesystem::remove_all(root);
}
