#include "engine/AssetFileSystem.h"
#include "engine/ModFileRules.h"
#include "engine/update/Sha256.h"
#include "game/content/ContentModArchive.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/NamedMods.h"
#include "game/maps/SaveGame.h"
#include "game/mods/ModRegistry.h"
#include "game/mods/ModRegistryClient.h"
#include "game/ui/ModsPageText.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <vector>

// The releases saves need (package VR of docs/plans/modding_finish/FINISH_PLAN.md, review R4#3): every release a
// save names is kept in mods/.archive when an update, removal or restore pushes it out of .previous, pruned when no
// save names it, and restored for a save from there (or from the mod registry by exact version and fingerprint).
namespace
{
using namespace OpenYAMM;
using namespace OpenYAMM::Game;

const std::filesystem::path RegistryFixture =
    std::filesystem::path(OPENYAMM_SOURCE_DIR) / "tests/fixtures/mod_registry";

std::filesystem::path temporaryRoot(const std::string &name)
{
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path root =
        std::filesystem::temp_directory_path() / ("openyamm_mod_archive_" + name + "_" + std::to_string(ticks));
    std::filesystem::create_directories(root);
    return root;
}

void writeText(const std::filesystem::path &path, const std::string &text)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary | std::ios::trunc);
    file << text;
}

std::string readText(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    return std::string(std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>());
}

bool contains(const std::string &text, const std::string &part)
{
    return text.find(part) != std::string::npos;
}

// Each mod its own block of QBits, so that any set of them can be on together (review S5#4).
uint32_t firstQBitOf(const std::string &id)
{
    uint32_t block = 0;

    for (const char character : id)
    {
        block = (block * 37 + uint32_t(uint8_t(character))) % 400;
    }

    return 150001 + block * 100;
}

std::string manifestOf(const std::string &id, const std::string &version)
{
    const uint32_t first = firstQBitOf(id);
    return "format: 2\nid: " + id + "\nname: \"Mod " + id + "\"\nversion: \"" + version + "\"\napi: \"1.0\"\n"
        "save_schema: 1\nidRanges:\n  qbits: {begin: " + std::to_string(first) + ", end: "
        + std::to_string(first + 98) + "}\ntables:\n"
        "  - {table: quests, append: tables/quests.yml}\nscripts: [scripts/global.lua]\nbindings:\n"
        "  - {kind: sky, file: rendering/sky.yml}\n";
}

// The source folder of a mod at `version`, with an asset and an Android overlay file.
std::filesystem::path writeMod(const std::filesystem::path &root, const std::string &id, const std::string &version)
{
    const std::filesystem::path folder = root / "source" / (id + "-" + version) / id;
    std::filesystem::remove_all(folder);
    writeText(folder / "mod.yml", manifestOf(id, version));
    writeText(folder / "tables/quests.yml",
        "- number: " + std::to_string(firstQBitOf(id)) + "\n  text: \"A quest of " + id + " " + version + "\"\n");
    writeText(folder / "scripts/global.lua", "-- " + version + "\n");
    writeText(folder / "rendering/sky.yml", "version: 1\n");
    writeText(folder / ("assets/audio/" + id + "_bell.wav"), "RIFF " + version);
    writeText(folder / ("assets/textures/" + id + "_lamp.oytex"), "desktop " + version);
    writeText(folder / ("cooked/android/assets/textures/" + id + "_lamp.oytex"), "overlay " + version);
    return folder;
}

std::string versionIn(const std::filesystem::path &folder)
{
    const std::string text = readText(folder / "mod.yml");
    const size_t at = text.find("version: \"");
    return at == std::string::npos ? std::string() : text.substr(at + 10, text.find('"', at + 10) - at - 10);
}

SavedContentMod releaseIn(const std::filesystem::path &folder)
{
    std::string error;
    const std::optional<std::string> fingerprint = contentModFolderFingerprint(folder, error);
    REQUIRE_MESSAGE(fingerprint, error);
    const std::string id = folder.filename().string();
    return SavedContentMod{id, versionIn(folder), 1, 0, 1, *fingerprint};
}

void writeSave(const std::filesystem::path &saves, const std::string &name, const std::vector<SavedContentMod> &mods)
{
    GameSaveData save;
    save.mapFileName = "out09.odm";
    save.saveName = name;
    save.contentMods.mods = mods;
    save.previewBmp.assign(480 * 360 * 3 + 54, 7);
    std::string error;
    std::filesystem::create_directories(saves);
    REQUIRE_MESSAGE(saveGameDataToPath(saves / (name + ".oysav"), save, error), error);
}

TEST_CASE("content mod saves: recovery is verified, deduplicated and survives slot rotation")
{
    const auto root = temporaryRoot("recovery");
    const SavedContentMod old{"zz", "1.0", 1, 0, 1, std::string(64, 'a')};
    writeSave(root, "quicksave", {old});
    const auto slot = root / "quicksave.oysav";
    const std::string bytes = readText(slot);
    const std::string digest = Engine::sha256File(slot).value();
    const auto recovery = root / ("preupgrade_" + digest + ".oysav");
    std::string error;
    CHECK_FALSE(protectSave(slot, "stale", error));
    CHECK_FALSE(loadGameDataFromPath(slot, error, "stale"));
    CHECK_FALSE(std::filesystem::exists(recovery));
    std::filesystem::create_directory(recovery);
    GameSaveData next;
    next.mapFileName = "out09.odm";
    next.contentMods.mods = {{"zz", "1.1", 1, 1, 1, std::string(64, 'b')}};
    CHECK_FALSE(saveQuickSaveToPath(slot, next, 1, error));
    CHECK(readText(slot) == bytes);
    std::filesystem::remove(recovery);
    writeText(recovery.string() + ".writing", "partial");
    REQUIRE_MESSAGE(saveQuickSaveToPath(slot, next, 1, error), error);
    CHECK(readText(recovery) == bytes);
    CHECK_FALSE(saveGameDataToPath(recovery, next, error));
    CHECK(protectSave(recovery, digest, error));
    CHECK(scanSaveContentMods(root).fileCount == 2);
    CHECK(readText(recovery) == bytes);
    std::string map;
    bool available = false;
    CHECK(mostRecentSave(root, map, available) == slot);
    CHECK(available);
    std::filesystem::remove(slot);
    CHECK_FALSE(mostRecentSave(root, map, available));
    CHECK(available);
    std::filesystem::remove(recovery);
    CHECK_FALSE(mostRecentSave(root, map, available));
    CHECK_FALSE(available);
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod saves: corrupt rotating slots are preserved and do not block later saves")
{
    const auto root = temporaryRoot("corrupt_slots");
    GameSaveData save;
    save.mapFileName = "out09.odm";
    std::string error;
    for (const auto &name : {"autosave.oysav", "quicksave.oysav"})
    {
        const auto slot = root / name;
        writeText(slot, name);
        const auto backup = root / ("preupgrade_" + Engine::sha256File(slot).value() + ".oysav");
        REQUIRE_MESSAGE(saveQuickSaveToPath(slot, save, 1, error), error);
        CHECK(readText(backup) == name);
        CHECK(loadGameDataFromPath(slot, error));
    }
    std::filesystem::remove_all(root);
}

void install(const std::filesystem::path &source, const std::filesystem::path &mods,
    const std::filesystem::path &saves)
{
    ContentModInstallResult result;
    std::string error;
    REQUIRE_MESSAGE(installContentMod(source, mods, result, error, ContentModPublishStop::None,
                        contentModArchiveHooks(saves)),
        error);
}

std::vector<std::string> archivedVersions(const std::filesystem::path &mods, const std::string &id)
{
    std::vector<std::string> versions;

    for (const ContentModArchivedRelease &release : listContentModArchive(mods))
    {
        if (release.id == id)
        {
            versions.push_back(release.version);
        }
    }

    return versions;
}

// zz 1.0.0 (A), 1.1.0 (B), 1.2.0 (C) installed in turn, a save made on A and one on B; C is on.
struct ThreeReleases
{
    std::filesystem::path root;
    std::filesystem::path mods;
    std::filesystem::path saves;
    SavedContentMod a;
    SavedContentMod b;
    SavedContentMod c;
};

ThreeReleases threeReleases(const std::string &name)
{
    ThreeReleases fixture;
    fixture.root = temporaryRoot(name);
    fixture.mods = fixture.root / "mods";
    fixture.saves = fixture.root / "saves";
    std::string error;
    install(writeMod(fixture.root, "zz", "1.0.0"), fixture.mods, fixture.saves);
    REQUIRE_MESSAGE(setNamedModEnabled(fixture.mods, "zz", true, error), error);
    fixture.a = releaseIn(fixture.mods / "zz");
    writeSave(fixture.saves, "On A", {fixture.a});
    install(writeMod(fixture.root, "zz", "1.1.0"), fixture.mods, fixture.saves);
    fixture.b = releaseIn(fixture.mods / "zz");
    writeSave(fixture.saves, "On B", {fixture.b});
    install(writeMod(fixture.root, "zz", "1.2.0"), fixture.mods, fixture.saves);
    fixture.c = releaseIn(fixture.mods / "zz");
    return fixture;
}

ModRegistryClient::Options fixtureRegistry(const std::filesystem::path &mods, const std::filesystem::path &saves)
{
    ModRegistryClient::Options options;
    options.modsRoot = mods;
    options.cacheFolder = mods / ".registry";
    std::string key = readText(RegistryFixture / "test_key.pub");
    key.erase(std::remove(key.begin(), key.end(), '\n'), key.end());
    const std::optional<Engine::ManifestPublicKey> testKey = modRegistryTestKey(key);
    REQUIRE(testKey);
    options.keys = {*testKey};
    options.pFetcher = createFolderModRegistryFetcher(RegistryFixture / "site");
    options.worldMounted = [](const std::string &world) { return world == "mm6"; };
    options.publishHooks = contentModArchiveHooks(saves);
    return options;
}
}

TEST_CASE("content mod archive: a folder's fingerprint is the one the game takes of the mounted mod")
{
    const std::filesystem::path root = temporaryRoot("fingerprint");
    writeText(root / "assets_dev/engine/data_tables/spells.txt", "game-spells");
    writeText(root / "assets_dev/worlds/mm6/world.yml", "id: mm6\nname: MM6\n");
    const std::filesystem::path source = writeMod(root, "lantern", "1.0.0");
    writeText(source / "assets/icons_x2/lantern_ring.png", "a picture");
    writeText(source / "languages/cs/text/mod.po", "msgid \"\"\nmsgstr \"\"\n");
    std::filesystem::create_directories(root / "mods");
    std::filesystem::copy(source, root / "mods/lantern", std::filesystem::copy_options::recursive);

    Engine::InstalledContentOptions options;
    options.modsRoot = root / "mods";
    Engine::AssetFileSystem fs;
    REQUIRE(fs.initialize(root, root / "assets_dev", Engine::AssetScaleTier::X1, Engine::AssetScaleProfile(), "mm6",
        options));
    REQUIRE(fs.setPrivateMods({{"lantern",
        {"tables/quests.yml", "scripts/global.lua", "rendering/sky.yml", "languages/cs/text/mod.po"},
        {"assets", std::string(Engine::ModAndroidOverlayFolder)}}}));
    const std::optional<std::string> mounted =
        contentModGameplayFingerprint(fs, "lantern", readText(root / "mods/lantern/mod.yml"));
    REQUIRE(mounted);

    std::string error;
    const std::optional<std::string> folder = contentModFolderFingerprint(root / "mods/lantern", error);
    REQUIRE_MESSAGE(folder, error);
    CHECK(*folder == *mounted);

    // Any gameplay byte changes it; the translation does not.
    writeText(root / "mods/lantern/languages/cs/text/mod.po", "msgid \"\"\nmsgstr \"\"\n# other\n");
    CHECK(contentModFolderFingerprint(root / "mods/lantern", error) == folder);
    writeText(root / "mods/lantern/cooked/android/assets/textures/lantern_lamp.oytex", "another overlay");
    CHECK(contentModFolderFingerprint(root / "mods/lantern", error) != folder);
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod archive: names keep the version and a fingerprint prefix")
{
    const std::string fingerprint(64, 'a');
    CHECK(contentModArchiveName("1.2.3", fingerprint) == "1.2.3-aaaaaaaaaaaaaaaa");
    CHECK(contentModArchiveName("1.2.3", "abc").empty());
    CHECK(contentModArchiveName("../1", fingerprint).empty());
    CHECK(contentModArchiveName("1/2", fingerprint).empty());
    CHECK(contentModArchiveName("1.0", std::string(64, 'G')).empty());
}

TEST_CASE("content mod archive: A, then B, then C installed, then a save made on A restores A")
{
    const ThreeReleases fixture = threeReleases("abc");

    // A left .previous when C came in, and the save on A keeps it; B is the rollback slot.
    CHECK(versionIn(fixture.mods / "zz") == "1.2.0");
    CHECK(versionIn(fixture.mods / ".previous/zz") == "1.1.0");
    CHECK(archivedVersions(fixture.mods, "zz") == std::vector<std::string>{"1.0.0"});

    // Without the game's hooks (Map Studio's install) nothing more than .previous is kept.
    {
        const std::filesystem::path plain = temporaryRoot("plain");
        ContentModInstallResult result;
        std::string error;

        for (const char *pVersion : {"1.0.0", "1.1.0", "1.2.0"})
        {
            REQUIRE(installContentMod(writeMod(plain, "zz", pVersion), plain / "mods", result, error));
        }

        CHECK(listContentModArchive(plain / "mods").empty());
        std::filesystem::remove_all(plain);
    }

    // The plan for the save on A: from the archive.
    ContentModRestorePlan plan;
    std::string error;
    REQUIRE_MESSAGE(planContentModRestore(fixture.mods, {fixture.a}, plan, error), error);
    REQUIRE(plan.steps.size() == 1);
    CHECK(plan.steps[0].source == ContentModRestoreSource::Archive);
    CHECK(plan.steps[0].installedVersion == "1.2.0");
    CHECK_FALSE(plan.needsRegistry());
    CHECK_FALSE(plan.nothingToDo());

    plan.playthroughId = "current";
    writeSave(fixture.saves, "autosave_current", {fixture.c});
    writeSave(fixture.saves, "quicksave2_current", {fixture.c});
    const auto second = fixture.saves / "quicksave2_current.oysav";
    writeSave(fixture.saves, "quicksave_other", {fixture.c});
    const auto other = fixture.saves / "quicksave_other.oysav";
    const auto progress = fixture.saves / "autosave_current.oysav";
    const auto recovery = fixture.saves / ("preupgrade_" + Engine::sha256File(progress).value() + ".oysav");
    REQUIRE_MESSAGE(restoreContentMods(fixture.mods, fixture.saves, plan, nullptr, error), error);
    CHECK(readText(recovery) == readText(progress));
    const auto backup = [&](const auto &path)
    {
        return fixture.saves / ("preupgrade_" + Engine::sha256File(path).value() + ".oysav");
    };
    CHECK_FALSE(std::filesystem::exists(backup(other)));
    CHECK(readText(backup(second)) == readText(second));
    CHECK(releaseIn(fixture.mods / "zz") == fixture.a);
    CHECK(readText(fixture.mods / "enabled.yml") == formatEnabledModList({"zz"}));
    // C is the rollback slot now; B, pushed out of it, stays kept for its save.
    CHECK(versionIn(fixture.mods / ".previous/zz") == "1.2.0");
    CHECK(archivedVersions(fixture.mods, "zz") == std::vector<std::string>{"1.1.0"});

    // And back: the save on B from the archive, a save made on C from .previous.
    REQUIRE(planContentModRestore(fixture.mods, {fixture.b}, plan, error));
    CHECK(plan.steps[0].source == ContentModRestoreSource::Archive);
    REQUIRE(planContentModRestore(fixture.mods, {fixture.c}, plan, error));
    CHECK(plan.steps[0].source == ContentModRestoreSource::Previous);
    REQUIRE_MESSAGE(restoreContentMods(fixture.mods, fixture.saves, plan, nullptr, error), error);
    CHECK(releaseIn(fixture.mods / "zz") == fixture.c);
    REQUIRE(planContentModRestore(fixture.mods, {fixture.c}, plan, error));
    CHECK(plan.nothingToDo());
    std::filesystem::remove_all(fixture.root);
}

TEST_CASE("content mod archive: a restore puts the order right and turns off what the save lacks")
{
    const std::filesystem::path root = temporaryRoot("order");
    const std::filesystem::path mods = root / "mods";
    const std::filesystem::path saves = root / "saves";
    std::string error;

    for (const char *pId : {"aa", "bb", "cc"})
    {
        install(writeMod(root, pId, "1.0.0"), mods, saves);
    }

    // A format 1 mod stays where it is in the list.
    writeText(mods / "old/mod.yml", "format: 1\nid: old\nname: Old\nversion: \"1.0\"\n");
    REQUIRE(setEnabledModList(mods, {"old", "aa", "bb", "cc"}, error));
    const SavedContentMod bb = releaseIn(mods / "bb");
    const SavedContentMod aa = releaseIn(mods / "aa");

    // The three mods go on together: their numbers do not clash.
    NamedModCatalog before = readNamedModCatalog(mods);
    resolveNamedMods(before, {});
    CHECK(before.contentOrder == std::vector<std::string>{"aa", "bb", "cc"});

    // The save on bb then aa, and a release of aa 1.1.0 that is on now: the restore puts aa 1.0.0 back.
    writeSave(saves, "On bb and aa", {bb, aa});
    install(writeMod(root, "aa", "1.1.0"), mods, saves);
    ContentModRestorePlan plan;
    REQUIRE_MESSAGE(planContentModRestore(mods, {bb, aa}, plan, error), error);
    CHECK(plan.turnedOff == std::vector<std::string>{"cc"});
    CHECK(plan.enabled == std::vector<std::string>{"old", "bb", "aa"});
    CHECK(plan.steps[1].source == ContentModRestoreSource::Previous);
    CHECK_FALSE(plan.nothingToDo());
    REQUIRE_MESSAGE(restoreContentMods(mods, saves, plan, nullptr, error), error);
    CHECK(readText(mods / "enabled.yml") == formatEnabledModList({"old", "bb", "aa"}));

    // The next start: the folder read again, the selection decided as the game decides it, then mounted; the save
    // loads with what is on, each mod the release it names, served from its own folder.
    NamedModCatalog after = readNamedModCatalog(mods);
    resolveNamedMods(after, {});
    REQUIRE(after.contentSelectionProblem.empty());
    CHECK(after.contentOrder == std::vector<std::string>{"bb", "aa"});
    CHECK(after.find("cc")->state == NamedModState::Off);
    Engine::InstalledContentOptions options;
    options.modsRoot = mods;
    writeText(root / "assets_dev/engine/data_tables/spells.txt", "game-spells");
    writeText(root / "assets_dev/worlds/mm6/world.yml", "id: mm6\nname: MM6\n");
    Engine::AssetFileSystem fs;
    REQUIRE(fs.initialize(root, root / "assets_dev", Engine::AssetScaleTier::X1, Engine::AssetScaleProfile(), "mm6",
        options));
    REQUIRE(fs.setPrivateMods(after.privateRoots()));
    std::vector<SavedContentMod> mounted;

    for (const std::string &id : after.contentOrder)
    {
        const std::optional<std::string> fingerprint =
            contentModGameplayFingerprint(fs, id, readText(mods / id / "mod.yml"));
        REQUIRE(fingerprint);
        mounted.push_back(SavedContentMod{id, versionIn(mods / id), 1, 0, 1, *fingerprint});
        // Its effect: the quest its table adds is its own, at the version the save was made with.
        const std::optional<std::vector<uint8_t>> quests = fs.readPrivateModFile(id, "tables/quests.yml");
        REQUIRE(quests);
        CHECK(contains(std::string(quests->begin(), quests->end()),
            "number: " + std::to_string(firstQBitOf(id)) + "\n  text: \"A quest of " + id + " 1.0.0\""));
    }

    const std::optional<GameSaveData> save = loadGameDataFromPath(saves / "On bb and aa.oysav", error);
    REQUIRE_MESSAGE(save, error);

    for (const SavedContentModCheck &check : checkSavedContentMods(save->contentMods.mods, mounted))
    {
        CHECK_MESSAGE(check.status == SavedContentModStatus::Same, check.id);
    }

    std::filesystem::remove_all(root);
}

TEST_CASE("content mod archive: a removal keeps the release a save needs, and the save restores it")
{
    const std::filesystem::path root = temporaryRoot("removal");
    const std::filesystem::path mods = root / "mods";
    const std::filesystem::path saves = root / "saves";
    std::string error;
    install(writeMod(root, "zz", "1.0.0"), mods, saves);
    REQUIRE(setNamedModEnabled(mods, "zz", true, error));
    const SavedContentMod a = releaseIn(mods / "zz");
    writeSave(saves, "Campaign one", {a});
    writeSave(saves, "Campaign one later", {a});
    install(writeMod(root, "zz", "1.1.0"), mods, saves);

    // What the Mods page says before it removes 1.1.0, and before an update of 1.0.0.
    const SaveContentModsScan scan = scanSaveContentMods(saves);
    CHECK(scan.fileCount == 2);
    CHECK(scan.savesNaming("zz", "1.1.0").empty());
    CHECK(scan.savesNaming("zz", "1.0.0") == std::vector<std::string>{"Campaign one", "Campaign one later"});
    CHECK(contains(modAffectedSavesText("Mod zz", "1.1.0", {}), "No save was made with Mod zz 1.1.0."));
    const std::string affected = modAffectedSavesText("Mod zz", "1.0.0", scan.savesNaming("zz", "1.0.0"));
    CHECK_MESSAGE(contains(affected, "2 saves were made with Mod zz 1.0.0: Campaign one, Campaign one later."),
        affected);
    CHECK(contains(modAffectedSavesText("M", "1", {"a", "b", "c", "d", "e", "f"}), "a, b, c, d and 2 more"));

    // The removal: 1.1.0 into .previous, 1.0.0 out of it into the archive.
    REQUIRE_MESSAGE(removeContentMod(mods, "zz", error, contentModArchiveHooks(saves)), error);
    CHECK_FALSE(std::filesystem::exists(mods / "zz"));
    CHECK(versionIn(mods / ".previous/zz") == "1.1.0");
    CHECK(archivedVersions(mods, "zz") == std::vector<std::string>{"1.0.0"});

    ContentModRestorePlan plan;
    REQUIRE_MESSAGE(planContentModRestore(mods, {a}, plan, error), error);
    CHECK(plan.steps[0].source == ContentModRestoreSource::Archive);
    CHECK(plan.steps[0].installedVersion.empty());
    REQUIRE_MESSAGE(restoreContentMods(mods, saves, plan, nullptr, error), error);
    CHECK(releaseIn(mods / "zz") == a);
    CHECK(versionIn(mods / ".previous/zz") == "1.1.0");
    CHECK(listContentModArchive(mods).empty());
    CHECK_FALSE(std::filesystem::exists(mods / ContentModArchiveFolder));
    CHECK(readText(mods / "enabled.yml") == formatEnabledModList({"zz"}));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod archive: releases no save names are pruned, and nothing while a save does not read")
{
    const ThreeReleases fixture = threeReleases("prune");
    ContentModRestorePlan plan;
    std::string error;
    // A back in place, B archived; then C goes out too once 1.3.0 comes in, while no save names it.
    REQUIRE(planContentModRestore(fixture.mods, {fixture.a}, plan, error));
    REQUIRE(restoreContentMods(fixture.mods, fixture.saves, plan, nullptr, error));
    install(writeMod(fixture.root, "zz", "1.3.0"), fixture.mods, fixture.saves);
    CHECK(archivedVersions(fixture.mods, "zz") == std::vector<std::string>{"1.1.0"});

    // A folder put there by hand that no save names goes at the next prune.
    std::filesystem::copy(fixture.mods / ".previous/zz",
        fixture.mods / ContentModArchiveFolder / "zz" / contentModArchiveName("1.0.0", std::string(64, 'b')),
        std::filesystem::copy_options::recursive);
    CHECK(archivedVersions(fixture.mods, "zz").size() == 2);

    // A save that does not read: what it names is unknown, so nothing goes.
    writeText(fixture.saves / "broken.oysav", "not a save");
    CHECK(pruneContentModArchiveForSaves(fixture.mods, scanSaveContentMods(fixture.saves)) == 0);
    CHECK(archivedVersions(fixture.mods, "zz").size() == 2);
    std::filesystem::remove(fixture.saves / "broken.oysav");

    CHECK(pruneContentModArchiveForSaves(fixture.mods, scanSaveContentMods(fixture.saves)) == 1);
    CHECK(archivedVersions(fixture.mods, "zz") == std::vector<std::string>{"1.1.0"});

    // The save on B deleted: B goes, and the archive folder with it.
    std::filesystem::remove(fixture.saves / "On B.oysav");
    CHECK(pruneContentModArchiveForSaves(fixture.mods, scanSaveContentMods(fixture.saves)) == 1);
    CHECK_FALSE(std::filesystem::exists(fixture.mods / ContentModArchiveFolder));
    CHECK_FALSE(std::filesystem::exists(fixture.mods / ContentModStagingFolder));
    std::filesystem::remove_all(fixture.root);
}

TEST_CASE("content mod archive: a restore interrupted at each rename is recovered whole")
{
    for (const ContentModPublishStop stop : {ContentModPublishStop::Journal, ContentModPublishStop::OlderPreviousAside,
             ContentModPublishStop::InstalledAside, ContentModPublishStop::ReplacementIn})
    {
        CAPTURE(int(stop));
        const ThreeReleases fixture = threeReleases("interrupted");
        const std::string name = contentModArchiveName("1.0.0", fixture.a.fingerprint);
        std::string error;
        CHECK_FALSE(restoreArchivedContentMod(fixture.mods, "zz", name, error, stop,
            contentModArchiveHooks(fixture.saves)));

        const std::vector<ContentModRecovery> recoveries = recoverContentModPublications(fixture.mods);
        REQUIRE(recoveries.size() == 1);
        CHECK_MESSAGE(recoveries[0].recovered, recoveries[0].message);
        CHECK_FALSE(std::filesystem::exists(fixture.mods / ContentModStagingFolder));

        if (stop == ContentModPublishStop::ReplacementIn)
        {
            // In place: finished, C kept for a rollback, B (named by a save) into the archive.
            CHECK(releaseIn(fixture.mods / "zz") == fixture.a);
            CHECK(releaseIn(fixture.mods / ".previous/zz") == fixture.c);
            CHECK(archivedVersions(fixture.mods, "zz") == std::vector<std::string>{"1.1.0"});
        }
        else
        {
            // Undone: C stays, B is the rollback slot again, A is back in the archive.
            CHECK(releaseIn(fixture.mods / "zz") == fixture.c);
            CHECK(releaseIn(fixture.mods / ".previous/zz") == fixture.b);
            CHECK(archivedVersions(fixture.mods, "zz") == std::vector<std::string>{"1.0.0"});
        }

        std::filesystem::remove_all(fixture.root);
    }
}

TEST_CASE("content mod archive: a release kept nowhere comes from the registry by version and fingerprint")
{
    const std::filesystem::path root = temporaryRoot("registry");
    const std::filesystem::path mods = root / "mods";
    const std::filesystem::path saves = root / "saves";
    std::string error;

    // The save was made on the registry's rg_fixture 1.0.0; 1.1.0, which the registry does not list, is installed.
    const SavedContentMod wanted = releaseIn(RegistryFixture / "rg_fixture");
    const std::filesystem::path newer = root / "source/rg_fixture";
    std::filesystem::create_directories(newer.parent_path());
    std::filesystem::copy(RegistryFixture / "rg_fixture", newer, std::filesystem::copy_options::recursive);
    std::string manifest = readText(newer / "mod.yml");
    manifest.replace(manifest.find("\"1.0.0\""), 7, "\"1.1.0\"");
    writeText(newer / "mod.yml", manifest);
    install(newer, mods, saves);
    writeSave(saves, "Registry campaign", {wanted});

    ContentModRestorePlan plan;
    REQUIRE_MESSAGE(planContentModRestore(mods, {wanted}, plan, error), error);
    REQUIRE(plan.steps.size() == 1);
    CHECK(plan.steps[0].source == ContentModRestoreSource::Registry);
    CHECK(plan.needsRegistry());

    // Not without a registry, and the folder stays as it was.
    CHECK_FALSE(restoreContentMods(mods, saves, plan, nullptr, error));
    CHECK(versionIn(mods / "rg_fixture") == "1.1.0");

    // A save that names other bytes at that version: the download is refused before it is published.
    {
        ContentModRestorePlan other = plan;
        other.steps[0].mod.fingerprint = std::string(64, 'c');
        ModRegistryClient registry(fixtureRegistry(mods, saves));
        CHECK_FALSE(restoreContentMods(mods, saves, other, &registry, error));
        CHECK_MESSAGE(contains(error, "is not the release the save was made with"), error);
        CHECK(versionIn(mods / "rg_fixture") == "1.1.0");
        CHECK_FALSE(std::filesystem::exists(mods / ".previous/rg_fixture"));
    }

    ModRegistryClient registry(fixtureRegistry(mods, saves));
    REQUIRE_MESSAGE(restoreContentMods(mods, saves, plan, &registry, error), error);
    CHECK(releaseIn(mods / "rg_fixture") == wanted);
    CHECK(versionIn(mods / ".previous/rg_fixture") == "1.1.0");
    CHECK(readText(mods / "enabled.yml") == formatEnabledModList({"rg_fixture"}));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod archive: a save's mods are read from its summary, past its picture")
{
    const std::filesystem::path root = temporaryRoot("scan");
    const SavedContentMod mod{"zz", "1.0.0", 1, 0, 1, std::string(64, 'd')};
    constexpr size_t SaveCount = 100;

    for (size_t index = 0; index < SaveCount; ++index)
    {
        writeSave(root, "Save " + std::to_string(index), {mod});
    }

    std::string error;
    const std::optional<SaveContentModsSummary> one = loadSaveContentModsFromPath(root / "Save 7.oysav", error);
    REQUIRE_MESSAGE(one, error);
    CHECK(one->saveName == "Save 7");
    CHECK(one->contentMods == std::vector<SavedContentMod>{mod});

    // The cost the archive adds: every save's summary without its 500 KB picture.
    const auto started = std::chrono::steady_clock::now();
    const SaveContentModsScan scan = scanSaveContentMods(root);
    const double milliseconds =
        std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - started).count();
    MESSAGE("scanSaveContentMods: " << SaveCount << " saves in " << milliseconds << " ms");
    CHECK(scan.fileCount == SaveCount);
    CHECK(scan.saves.size() == SaveCount);
    CHECK(scan.unreadable.empty());
    std::filesystem::remove_all(root);
}
