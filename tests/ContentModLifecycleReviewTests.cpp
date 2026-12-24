#include "game/content/ContentModArchive.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/ModsFolderState.h"
#include "game/content/NamedMods.h"
#include "game/maps/SaveGame.h"
#include "game/mods/ModRegistry.h"
#include "game/mods/ModRegistryClient.h"
#include "game/ui/ModsPageText.h"

#include <doctest/doctest.h>

#ifndef _WIN32
#include <unistd.h>
#endif

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <memory>
#include <optional>
#include <string>
#include <thread>
#include <vector>

// The mod lifecycle fixes of the second review round (package EF2-L of docs/plans/modding_finish/FINISH_PLAN.md,
// findings in modding_finish/reviews_astra_2/FINDINGS.md): a save scan that does not finish keeps every release
// (S1#1, S2#4, S4#4, S5#3), archived releases trusted by their files, not their folder's name (S1#5, S2#5, S4#5), a
// restore of several mods that publishes all of them or none (S1#4), its cancel (S1#2, S2#10), a removal journaled
// before anything changes (S1#10, S2#6, S5#6), the restart check by the fingerprint saves record (S1#3, S5#5) and the
// one question before every install (S1#11, S2#11).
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
        std::filesystem::temp_directory_path() / ("openyamm_mod_review_" + name + "_" + std::to_string(ticks));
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

// A gameplay mod; each id its own QBits, so that any of them can be on together.
std::filesystem::path writeMod(const std::filesystem::path &root, const std::string &id, const std::string &version)
{
    const uint32_t first = id == "aa" ? 160001 : id == "bb" ? 160101 : 160201;
    const std::filesystem::path folder = root / "source" / (id + "-" + version) / id;
    std::filesystem::remove_all(folder);
    writeText(folder / "mod.yml", "format: 2\nid: " + id + "\nname: \"Mod " + id + "\"\nversion: \"" + version
            + "\"\napi: \"1.0\"\nsave_schema: 1\nidRanges:\n  qbits: {begin: " + std::to_string(first) + ", end: "
            + std::to_string(first + 98) + "}\ntables:\n  - {table: quests, append: tables/quests.yml}\n"
            "scripts: [scripts/global.lua]\n");
    writeText(folder / "tables/quests.yml",
        "- number: " + std::to_string(first) + "\n  text: \"A quest of " + version + "\"\n");
    writeText(folder / "scripts/global.lua", "-- " + version + "\n");
    writeText(folder / ("assets/audio/" + id + "_bell.wav"), "RIFF " + version);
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
    return SavedContentMod{folder.filename().string(), versionIn(folder), 1, 0, 1, *fingerprint};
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

    std::sort(versions.begin(), versions.end());
    return versions;
}

bool folderHasEntries(const std::filesystem::path &folder)
{
    std::error_code error;
    return std::filesystem::exists(folder, error) && !std::filesystem::is_empty(folder, error);
}

// aa 1.0.0 then 1.1.0 installed and on, 1.0.0 kept for a rollback, saves in `saves` (not created).
struct TwoReleases
{
    std::filesystem::path root;
    std::filesystem::path mods;
    std::filesystem::path saves;
    SavedContentMod first;
};

TwoReleases twoReleases(const std::string &name, const std::string &id = "aa")
{
    TwoReleases fixture;
    fixture.root = temporaryRoot(name);
    fixture.mods = fixture.root / "mods";
    fixture.saves = fixture.root / "saves";
    std::string error;
    install(writeMod(fixture.root, id, "1.0.0"), fixture.mods, fixture.saves);
    REQUIRE_MESSAGE(setNamedModEnabled(fixture.mods, id, true, error), error);
    fixture.first = releaseIn(fixture.mods / id);
    install(writeMod(fixture.root, id, "1.1.0"), fixture.mods, fixture.saves);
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

TEST_CASE("content mod lifecycle review: a save scan that does not finish keeps every release")
{
    // No saves folder: the scan says so, and is not complete.
    {
        const TwoReleases fixture = twoReleases("missing_saves");
        const SaveContentModsScan scan = scanSaveContentMods(fixture.saves);
        CHECK_FALSE(scan.complete());
        CHECK_MESSAGE(contains(scan.incompleteReason(), "saves"), scan.incompleteReason());

        // An update pushes 1.0.0 out of .previous: kept in the archive, not deleted.
        install(writeMod(fixture.root, "aa", "1.2.0"), fixture.mods, fixture.saves);
        CHECK(archivedVersions(fixture.mods, "aa") == std::vector<std::string>{"1.0.0"});
        CHECK(contentModFolderIsRelease(fixture.mods / ContentModArchiveFolder / "aa"
                / contentModArchiveName("1.0.0", fixture.first.fingerprint),
            fixture.first));

        // A prune while the saves cannot be read removes nothing.
        CHECK(pruneContentModArchiveForSaves(fixture.mods, scan) == 0);
        CHECK(archivedVersions(fixture.mods, "aa") == std::vector<std::string>{"1.0.0"});

        // Once the scan is whole and no save names it, it goes.
        std::filesystem::create_directories(fixture.saves);
        CHECK(pruneContentModArchiveForSaves(fixture.mods, scanSaveContentMods(fixture.saves)) == 1);
        std::filesystem::remove_all(fixture.root);
    }

    // A save that does not read, during a removal: the release in .previous goes to the archive.
    {
        const TwoReleases fixture = twoReleases("unreadable_save");
        writeText(fixture.saves / "broken.oysav", "not a save");
        std::string error;
        REQUIRE_MESSAGE(removeContentMod(fixture.mods, "aa", error, contentModArchiveHooks(fixture.saves)), error);
        CHECK(versionIn(fixture.mods / ".previous/aa") == "1.1.0");
        CHECK(archivedVersions(fixture.mods, "aa") == std::vector<std::string>{"1.0.0"});
        std::filesystem::remove_all(fixture.root);
    }

#ifndef _WIN32
    // A saves folder that cannot be listed (not as root, who lists anything; Windows has no such permission bits).
    if (geteuid() != 0)
    {
        const TwoReleases fixture = twoReleases("unlistable_saves");
        writeSave(fixture.saves, "Elsewhere", {});
        std::filesystem::permissions(fixture.saves, std::filesystem::perms::none);
        const SaveContentModsScan scan = scanSaveContentMods(fixture.saves);
        CHECK_FALSE(scan.complete());
        install(writeMod(fixture.root, "aa", "1.2.0"), fixture.mods, fixture.saves);
        CHECK(archivedVersions(fixture.mods, "aa") == std::vector<std::string>{"1.0.0"});
        std::filesystem::permissions(fixture.saves, std::filesystem::perms::owner_all);
        std::filesystem::remove_all(fixture.root);
    }
#endif

    // A release a save may need that cannot be fingerprinted: nothing is published.
    {
        const TwoReleases fixture = twoReleases("unreadable_release");
        writeSave(fixture.saves, "On 1.0.0", {fixture.first});
        std::filesystem::remove(fixture.mods / ".previous/aa/scripts/global.lua");
        ContentModInstallResult result;
        std::string error;
        CHECK_FALSE(installContentMod(writeMod(fixture.root, "aa", "1.2.0"), fixture.mods, result, error,
            ContentModPublishStop::None, contentModArchiveHooks(fixture.saves)));
        CHECK_MESSAGE(contains(error, "nothing was changed"), error);
        CHECK(versionIn(fixture.mods / "aa") == "1.1.0");
        CHECK(versionIn(fixture.mods / ".previous/aa") == "1.0.0");
        CHECK_FALSE(folderHasEntries(fixture.mods / ContentModStagingFolder));
        std::filesystem::remove_all(fixture.root);
    }
}

TEST_CASE("content mod lifecycle review: an archived release is trusted by its files, not its folder's name")
{
    const TwoReleases fixture = twoReleases("tampered");
    writeSave(fixture.saves, "On 1.0.0", {fixture.first});
    install(writeMod(fixture.root, "aa", "1.2.0"), fixture.mods, fixture.saves);
    const std::filesystem::path archived =
        fixture.mods / ContentModArchiveFolder / "aa" / contentModArchiveName("1.0.0", fixture.first.fingerprint);
    REQUIRE(contentModFolderIsRelease(archived, fixture.first));
    const std::string goodTable = readText(archived / "tables/quests.yml");

    // A table changed in the archive, same size.
    std::string table = goodTable;
    table.replace(table.find("A quest"), 7, "B quest");
    writeText(archived / "tables/quests.yml", table);
    CHECK_FALSE(contentModFolderIsRelease(archived, fixture.first));

    // The plan does not take it, a restore of it is refused, and the folder stays as it was.
    ContentModRestorePlan plan;
    std::string error;
    REQUIRE_MESSAGE(planContentModRestore(fixture.mods, {fixture.first}, plan, error), error);
    CHECK(plan.steps[0].source == ContentModRestoreSource::Registry);
    plan.steps[0].source = ContentModRestoreSource::Archive;
    plan.steps[0].archiveName = archived.filename().string();
    CHECK_FALSE(restoreContentMods(fixture.mods, fixture.saves, plan, nullptr, error));
    CHECK_MESSAGE(contains(error, "its files differ"), error);
    CHECK_FALSE(restoreArchivedContentMod(fixture.mods, "aa", archived.filename().string(), error,
        ContentModPublishStop::None, [&]()
        {
            ContentModPublishHooks hooks = contentModArchiveHooks(fixture.saves);
            const SavedContentMod wanted = fixture.first;
            hooks.checkStaged = [wanted](const std::filesystem::path &folder, std::string &problem)
            {
                problem = "not the release";
                return contentModFolderIsRelease(folder, wanted);
            };
            return hooks;
        }()));
    CHECK(versionIn(fixture.mods / "aa") == "1.2.0");
    CHECK(versionIn(fixture.mods / ".previous/aa") == "1.1.0");
    CHECK(readText(archived / "tables/quests.yml") == table);

    // The good 1.0.0 comes back into .previous by hand, and goes out again: the archive keeps the good copy, not the
    // changed one under the same name.
    std::filesystem::remove_all(fixture.mods / ".previous/aa");
    std::filesystem::copy(fixture.root / "source/aa-1.0.0/aa", fixture.mods / ".previous/aa",
        std::filesystem::copy_options::recursive);
    install(writeMod(fixture.root, "aa", "1.3.0"), fixture.mods, fixture.saves);
    CHECK(readText(archived / "tables/quests.yml") == goodTable);
    CHECK(contentModFolderIsRelease(archived, fixture.first));
    CHECK_FALSE(folderHasEntries(fixture.mods / ContentModStagingFolder));
    std::filesystem::remove_all(fixture.root);
}

TEST_CASE("content mod lifecycle review: a restore of several mods ends with the old set or the new one")
{
    const auto setUp = [](const std::string &name, TwoReleases &aa, SavedContentMod &bbFirst)
    {
        aa = twoReleases(name);
        install(writeMod(aa.root, "bb", "1.0.0"), aa.mods, aa.saves);
        std::string error;
        REQUIRE_MESSAGE(setNamedModEnabled(aa.mods, "bb", true, error), error);
        bbFirst = releaseIn(aa.mods / "bb");
        install(writeMod(aa.root, "bb", "1.1.0"), aa.mods, aa.saves);
        writeSave(aa.saves, "On both 1.0.0", {bbFirst, aa.first});
    };
    const auto versions = [](const std::filesystem::path &mods)
    { return versionIn(mods / "aa") + " " + versionIn(mods / "bb") + " " + readText(mods / "enabled.yml"); };

    // Stopped after the first publication, as if the process had ended: the next start undoes it.
    {
        TwoReleases fixture;
        SavedContentMod bb;
        setUp("restore_stop_one", fixture, bb);
        const std::string before = versions(fixture.mods);
        ContentModRestorePlan plan;
        std::string error;
        REQUIRE_MESSAGE(planContentModRestore(fixture.mods, {bb, fixture.first}, plan, error), error);
        REQUIRE(plan.steps.size() == 2);
        CHECK(plan.enabled == std::vector<std::string>{"bb", "aa"});
        CHECK_FALSE(restoreContentMods(fixture.mods, fixture.saves, plan, nullptr, error, nullptr, 1));
        CHECK(versionIn(fixture.mods / "bb") == "1.0.0");
        CHECK(std::filesystem::exists(fixture.mods / ContentModStagingFolder / ContentModRestoreJournalName));

        const ContentModRestoreRecovery recovery = recoverContentModRestore(fixture.mods);
        CHECK(recovery.found);
        CHECK_MESSAGE(recovery.recovered, recovery.message);
        CHECK_FALSE(recovery.finished);
        CHECK(versions(fixture.mods) == before);
        CHECK_FALSE(std::filesystem::exists(fixture.mods / ContentModStagingFolder));
        CHECK_FALSE(recoverContentModRestore(fixture.mods).found);
        std::filesystem::remove_all(fixture.root);
    }

    // Stopped after both, before enabled.yml: the next start finishes it, in the save's order.
    {
        TwoReleases fixture;
        SavedContentMod bb;
        setUp("restore_stop_two", fixture, bb);
        ContentModRestorePlan plan;
        std::string error;
        REQUIRE(planContentModRestore(fixture.mods, {bb, fixture.first}, plan, error));
        CHECK_FALSE(restoreContentMods(fixture.mods, fixture.saves, plan, nullptr, error, nullptr, 2));
        const ContentModRestoreRecovery recovery = recoverContentModRestore(fixture.mods);
        CHECK_MESSAGE(recovery.recovered, recovery.message);
        CHECK(recovery.finished);
        CHECK(versions(fixture.mods) == "1.0.0 1.0.0 " + formatEnabledModList({"bb", "aa"}));
        CHECK(releaseIn(fixture.mods / "aa") == fixture.first);
        CHECK(releaseIn(fixture.mods / "bb") == bb);
        std::filesystem::remove_all(fixture.root);
    }

    // The second release turns out not to be the save's: refused before anything is published.
    {
        TwoReleases fixture;
        SavedContentMod bb;
        setUp("restore_bad_second", fixture, bb);
        const std::string before = versions(fixture.mods);
        ContentModRestorePlan plan;
        std::string error;
        REQUIRE(planContentModRestore(fixture.mods, {bb, fixture.first}, plan, error));
        writeText(fixture.mods / ".previous/aa/scripts/global.lua", "-- 9.9.9\n");
        CHECK_FALSE(restoreContentMods(fixture.mods, fixture.saves, plan, nullptr, error));
        CHECK_MESSAGE(contains(error, "aa 1.0.0"), error);
        CHECK(versions(fixture.mods) == before);
        CHECK_FALSE(std::filesystem::exists(fixture.mods / ContentModStagingFolder / ContentModRestoreJournalName));
        std::filesystem::remove_all(fixture.root);
    }

    // A whole restore: both releases and the order, no journal left.
    {
        TwoReleases fixture;
        SavedContentMod bb;
        setUp("restore_whole", fixture, bb);
        ContentModRestorePlan plan;
        std::string error;
        REQUIRE(planContentModRestore(fixture.mods, {bb, fixture.first}, plan, error));
        REQUIRE_MESSAGE(restoreContentMods(fixture.mods, fixture.saves, plan, nullptr, error), error);
        CHECK(versions(fixture.mods) == "1.0.0 1.0.0 " + formatEnabledModList({"bb", "aa"}));
        CHECK_FALSE(std::filesystem::exists(fixture.mods / ContentModStagingFolder));
        std::filesystem::remove_all(fixture.root);
    }
}

TEST_CASE("content mod lifecycle review: a cancelled restore changes nothing, and its task waits for its worker")
{
    const std::filesystem::path root = temporaryRoot("cancel");
    const std::filesystem::path mods = root / "mods";
    const std::filesystem::path saves = root / "saves";
    std::string error;
    const SavedContentMod wanted = releaseIn(RegistryFixture / "rg_fixture");
    const std::filesystem::path newer = root / "source/rg_fixture";
    std::filesystem::create_directories(newer.parent_path());
    std::filesystem::copy(RegistryFixture / "rg_fixture", newer, std::filesystem::copy_options::recursive);
    std::string manifest = readText(newer / "mod.yml");
    manifest.replace(manifest.find("\"1.0.0\""), 7, "\"1.1.0\"");
    writeText(newer / "mod.yml", manifest);
    install(newer, mods, saves);
    REQUIRE(setNamedModEnabled(mods, "rg_fixture", true, error));
    writeSave(saves, "Registry campaign", {wanted});
    ContentModRestorePlan plan;
    REQUIRE_MESSAGE(planContentModRestore(mods, {wanted}, plan, error), error);
    REQUIRE(plan.needsRegistry());
    const auto untouched = [&]()
    {
        CHECK(versionIn(mods / "rg_fixture") == "1.1.0");
        CHECK_FALSE(std::filesystem::exists(mods / ".previous/rg_fixture"));
        CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder / ContentModRestoreJournalName));
    };

    // A cancel made before the registry's list is fetched holds for the whole restore (S2#10).
    {
        const std::atomic<bool> cancel = true;
        ModRegistryClient registry(fixtureRegistry(mods, saves));
        CHECK_FALSE(restoreContentMods(mods, saves, plan, &registry, error, &cancel));
        CHECK(error == "cancelled");
        untouched();
    }

    // The Load screen's task cancelled, then dropped at once (leaving Load, quitting): its destructor waits for the
    // worker, which ends with the old set or the whole new one.
    for (const bool cancelFirst : {true, false})
    {
        CAPTURE(cancelFirst);
        {
            ContentModRestoreTask task(mods, saves, plan,
                std::make_unique<ModRegistryClient>(fixtureRegistry(mods, saves)));

            if (cancelFirst)
            {
                task.cancel();
            }
        }

        CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder / ContentModRestoreJournalName));
        const std::string version = versionIn(mods / "rg_fixture");
        CHECK((version == "1.1.0" || releaseIn(mods / "rg_fixture") == wanted));

        if (version != "1.1.0")
        {
            // It got there first: put the folder back for the next round.
            REQUIRE_MESSAGE(rollbackContentMod(mods, "rg_fixture", error), error);
            std::filesystem::remove_all(mods / ".previous/rg_fixture");
            REQUIRE(setEnabledModList(mods, {"rg_fixture"}, error));
        }
    }

    // Not cancelled, the task restores.
    {
        ContentModRestoreTask task(mods, saves, plan,
            std::make_unique<ModRegistryClient>(fixtureRegistry(mods, saves)));
        const std::chrono::steady_clock::time_point deadline =
            std::chrono::steady_clock::now() + std::chrono::seconds(30);

        while (!task.finished() && std::chrono::steady_clock::now() < deadline)
        {
            std::this_thread::sleep_for(std::chrono::milliseconds(5));
        }

        REQUIRE(task.finished());
        CHECK_MESSAGE(task.succeeded(), task.error());
        CHECK(releaseIn(mods / "rg_fixture") == wanted);
    }

    std::filesystem::remove_all(root);
}

TEST_CASE("content mod lifecycle review: a removal interrupted at each step is recovered whole")
{
    for (const bool enabled : {true, false})
    {
        for (const ContentModPublishStop stop : {ContentModPublishStop::Journal,
                 ContentModPublishStop::OlderPreviousAside, ContentModPublishStop::InstalledAside,
                 ContentModPublishStop::EnabledListWritten})
        {
            CAPTURE(enabled);
            CAPTURE(int(stop));
            const TwoReleases fixture = twoReleases("removal_stop");
            writeSave(fixture.saves, "On 1.0.0", {fixture.first});
            std::string error;
            REQUIRE_MESSAGE(setEnabledModList(fixture.mods, enabled ? std::vector<std::string>{"aa"}
                                                                    : std::vector<std::string>{}, error),
                error);
            const std::string enabledBefore = readText(fixture.mods / "enabled.yml");
            CHECK_FALSE(removeContentMod(fixture.mods, "aa", error, contentModArchiveHooks(fixture.saves), stop));
            CHECK(error == "stopped as if the process had ended");

            const std::vector<ContentModRecovery> recoveries = recoverContentModPublications(fixture.mods);
            REQUIRE(recoveries.size() == 1);
            CHECK_MESSAGE(recoveries[0].recovered, recoveries[0].message);
            CHECK_FALSE(std::filesystem::exists(fixture.mods / ContentModStagingFolder));

            if (stop == ContentModPublishStop::Journal || stop == ContentModPublishStop::OlderPreviousAside)
            {
                // Undone: installed, the list as it was, 1.0.0 kept for a rollback.
                CHECK(versionIn(fixture.mods / "aa") == "1.1.0");
                CHECK(versionIn(fixture.mods / ".previous/aa") == "1.0.0");
                CHECK(readText(fixture.mods / "enabled.yml") == enabledBefore);
                CHECK(listContentModArchive(fixture.mods).empty());
            }
            else
            {
                // Finished: removed and off, 1.1.0 kept for a rollback, 1.0.0 (a save's) in the archive.
                CHECK_FALSE(std::filesystem::exists(fixture.mods / "aa"));
                CHECK(versionIn(fixture.mods / ".previous/aa") == "1.1.0");
                CHECK(readNamedModCatalog(fixture.mods).enabledIds.empty());
                CHECK(archivedVersions(fixture.mods, "aa") == std::vector<std::string>{"1.0.0"});
            }

            std::filesystem::remove_all(fixture.root);
        }
    }
}

TEST_CASE("content mod lifecycle review: the restart check sees an edit of the same size under kept times")
{
    const TwoReleases fixture = twoReleases("same_size_edit");
    NamedModCatalog catalog = readNamedModCatalog(fixture.mods);
    resolveNamedMods(catalog, {});
    REQUIRE(catalog.contentOrder == std::vector<std::string>{"aa"});

    // As mounting does: the fingerprint a save records, taken of the mounted mod.
    for (NamedModEntry &entry : catalog.mods)
    {
        std::string error;
        entry.contentManifest->gameplayFingerprint = *contentModFolderFingerprint(fixture.mods / entry.id, error);
    }

    const ModsFolderState start = modsFolderState(catalog);
    REQUIRE(start.fingerprints.contains("aa"));
    CHECK(changedActiveMods(start, fixture.mods).empty());

    // One byte of the script changed, the size and the time kept: the stamp alone does not see it.
    const std::filesystem::path script = fixture.mods / "aa/scripts/global.lua";
    const std::filesystem::file_time_type written = std::filesystem::last_write_time(script);
    const std::string before = readText(script);
    std::string after = before;
    after[3] = after[3] == '1' ? '7' : '1';
    writeText(script, after);
    std::filesystem::last_write_time(script, written);
    CHECK(modFilesStamp(fixture.mods / "aa") == start.fileStamps.at("aa"));
    CHECK(changedActiveMods(start, fixture.mods) == std::vector<std::string>{"aa"});

    // Put back byte for byte: as it was.
    writeText(script, before);
    std::filesystem::last_write_time(script, written);
    CHECK(changedActiveMods(start, fixture.mods).empty());

    // A translation catalogue is no gameplay file: no restart for it.
    writeText(fixture.mods / "aa/languages/cs/text/mod.po", "msgid \"\"\nmsgstr \"\"\n");
    CHECK(changedActiveMods(start, fixture.mods).empty());
    std::filesystem::remove_all(fixture.root);
}

TEST_CASE("content mod lifecycle review: the restart check's cost on the example mod" * doctest::skip())
{
    // Measured by hand (EF2-L): the time a Continue, Load or New Game spends to fingerprint the example.
    const std::filesystem::path example =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "examples/mods/bloodmoon_isle/mods/bloodmoon_isle";
    REQUIRE(std::filesystem::is_directory(example));
    std::string error;

    for (int round = 0; round < 3; ++round)
    {
        const std::chrono::steady_clock::time_point begin = std::chrono::steady_clock::now();
        const std::optional<std::string> fingerprint = contentModFolderFingerprint(example, error);
        const double milliseconds =
            std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - begin).count();
        REQUIRE_MESSAGE(fingerprint, error);
        MESSAGE("fingerprint of the example: " << milliseconds << " ms, stamp: " << [&]()
        {
            const std::chrono::steady_clock::time_point stampBegin = std::chrono::steady_clock::now();
            modFilesStamp(example);
            return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - stampBegin).count();
        }() << " ms");
    }
}

TEST_CASE("content mod lifecycle review: one question before every install says what it replaces")
{
    const TwoReleases fixture = twoReleases("question");
    writeSave(fixture.saves, "On 1.0.0", {fixture.first});
    std::string id;
    std::string version;
    std::string error;
    REQUIRE_MESSAGE(readContentModPackageIdentity(writeMod(fixture.root, "aa", "1.0.0"), id, version, error), error);
    CHECK(id == "aa");
    CHECK(version == "1.0.0");

    // Installed: 1.1.0 and on; no save names 1.1.0.
    ContentModReplacement replacement = contentModReplacement(fixture.mods, fixture.saves, "aa");
    CHECK(replacement.installedVersion == "1.1.0");
    CHECK(replacement.listed);
    CHECK(replacement.affectedSaves.empty());

    // A downgrade is always asked, and says it stays on.
    ModInstallQuestion question = modInstallQuestion("Mod aa", "1.1.0", "1.0.0", true, {}, {});
    CHECK(question.ask);
    CHECK_MESSAGE(contains(question.body, "is replaced with the older 1.0.0"), question.body);
    CHECK_MESSAGE(contains(question.body, "It stays on"), question.body);

    // The same version, other files or not: asked.
    question = modInstallQuestion("Mod aa", "1.1.0", "1.1.0", false, {}, {});
    CHECK(question.ask);
    CHECK(contains(question.body, "of the same version"));
    CHECK(contains(question.body, "It stays off, as it was."));

    // An update: asked when a save was made with the installed version, or something else is needed.
    CHECK_FALSE(modInstallQuestion("Mod aa", "1.1.0", "1.2.0", true, {}, {}).ask);
    question = modInstallQuestion("Mod aa", "1.0.0", "1.2.0", true, {"On 1.0.0"}, {});
    CHECK(question.ask);
    CHECK_MESSAGE(contains(question.body, "On 1.0.0"), question.body);
    CHECK(modInstallQuestion("Mod aa", "1.1.0", "1.2.0", true, {}, {"It needs Mod bb."}).ask);

    // Fresh: quiet unless enabled.yml lists the id already, which turns it on at the next start.
    CHECK_FALSE(modInstallQuestion("Mod cc", "", "1.0.0", false, {}, {}).ask);
    question = modInstallQuestion("Mod cc", "", "1.0.0", true, {}, {});
    CHECK(question.ask);
    CHECK_MESSAGE(contains(question.body, "it is on from the next start"), question.body);
    CHECK(contains(modInstalledText("Mod cc", false, true).body, "It is on"));
    CHECK(contains(modInstalledText("Mod cc", false, false).body, "It stays off until you turn it on"));

    // A ZIP or folder with no root mod.yml names no mod.
    writeText(fixture.root / "empty/readme.txt", "nothing");
    CHECK_FALSE(readContentModPackageIdentity(fixture.root / "empty", id, version, error));
    std::filesystem::remove_all(fixture.root);
}
