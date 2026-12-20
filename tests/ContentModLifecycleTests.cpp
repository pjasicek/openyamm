#include "game/content/ContentModInstaller.h"
#include "game/content/ContentModListing.h"
#include "game/content/ModsFolderState.h"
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
#include <map>
#include <optional>
#include <string>
#include <vector>

// Install, lifecycle, save and Mods page fixes of the content mods (package EF-A of
// devdocs/plans/modding_finish/FINISH_PLAN.md, from the reviews in modding_finish/reviews_astra/): a restart after
// every replacement of a mod that is on (R1#1), the save writer held to the reader's limits (R1#2), every declared
// file checked before an install publishes (R1#9), interrupted publications recovered (R1#10, R2#9, R5#3), install
// messages that say the state a mod keeps (R2#8), listings in translation add-ons (R2#2, R4#4) and the Browse tab's
// preview of required versions (R4#6). The add-on fixtures in tests/fixtures/mod_addons are copies of the registry
// repository's tests/fixtures (openyamm-mods).
namespace
{
using namespace OpenYAMM;
using namespace OpenYAMM::Game;

const std::filesystem::path AddOnFixtures = std::filesystem::path(OPENYAMM_SOURCE_DIR) / "tests/fixtures/mod_addons";

std::filesystem::path temporaryRoot(const std::string &name)
{
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path root =
        std::filesystem::temp_directory_path() / ("openyamm_mod_lifecycle_" + name + "_" + std::to_string(ticks));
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

// A gameplay mod with a table, a global script and a sky binding.
std::string manifestOf(const std::string &id, const std::string &version)
{
    return "format: 2\nid: " + id + "\nname: \"Mod " + id + "\"\nversion: \"" + version + "\"\napi: \"1.0\"\n"
        "save_schema: 1\nidRanges:\n  qbits: {begin: 150001, end: 150099}\ntables:\n"
        "  - {table: quests, append: tables/quests.yml}\nscripts: [scripts/global.lua]\nbindings:\n"
        "  - {kind: sky, file: rendering/sky.yml}\n";
}

// Writes the source folder of a mod at `version` and returns it.
std::filesystem::path writeMod(const std::filesystem::path &root, const std::string &id, const std::string &version)
{
    const std::filesystem::path folder = root / "source" / (id + "-" + version);
    std::filesystem::remove_all(folder);
    writeText(folder / "mod.yml", manifestOf(id, version));
    writeText(folder / "tables/quests.yml", "- number: 150001\n  text: \"A quest of " + version + "\"\n");
    writeText(folder / "scripts/global.lua", "-- " + version + "\n");
    writeText(folder / "rendering/sky.yml", "version: 1\n");
    return folder;
}

void install(const std::filesystem::path &source, const std::filesystem::path &mods)
{
    ContentModInstallResult result;
    std::string error;
    REQUIRE_MESSAGE(installContentMod(source, mods, result, error), error);
}

// Every file of a folder by its path inside it, with its bytes.
std::map<std::string, std::string> folderFiles(const std::filesystem::path &folder)
{
    std::map<std::string, std::string> files;
    std::error_code error;

    for (std::filesystem::recursive_directory_iterator entry(folder, error), end; !error && entry != end;
         entry.increment(error))
    {
        if (entry->is_regular_file())
        {
            files[entry->path().lexically_relative(folder).generic_string()] = readText(entry->path());
        }
    }

    return files;
}

std::string versionIn(const std::filesystem::path &folder)
{
    const std::string text = readText(folder / "mod.yml");
    const size_t at = text.find("version: \"");
    return at == std::string::npos ? std::string() : text.substr(at + 10, text.find('"', at + 10) - at - 10);
}

// A mods folder with zz 1.1.0 installed and on, and 1.0.0 kept for a rollback.
std::filesystem::path modsWithTwoVersions(const std::filesystem::path &root)
{
    const std::filesystem::path mods = root / "mods";
    install(writeMod(root, "zz", "1.0.0"), mods);
    install(writeMod(root, "zz", "1.1.0"), mods);
    std::string error;
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "zz", true, error), error);
    return mods;
}
}

TEST_CASE("content mod lifecycle: an install with a missing script or binding is refused and the installed stays")
{
    const std::filesystem::path root = temporaryRoot("declared");
    const std::filesystem::path mods = modsWithTwoVersions(root);
    const std::map<std::string, std::string> before = folderFiles(mods / "zz");
    const std::string enabled = readText(mods / EnabledModListFileName);

    for (const char *pMissing : {"scripts/global.lua", "rendering/sky.yml"})
    {
        const std::filesystem::path update = writeMod(root, "zz", "1.2.0");
        std::filesystem::remove(update / pMissing);
        ContentModInstallResult result;
        std::string error;
        CHECK_FALSE(installContentMod(update, mods, result, error));
        CHECK_MESSAGE(contains(error, pMissing), error);
        CHECK_MESSAGE(contains(error, "missing"), error);
        CHECK(folderFiles(mods / "zz") == before);
        CHECK(versionIn(mods / ContentModPreviousFolder / "zz") == "1.0.0");
        CHECK(readText(mods / EnabledModListFileName) == enabled);
        CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder));
    }

    // A folder copied in by hand with a missing script is refused when the catalogue reads it, before mounting.
    std::filesystem::remove(mods / "zz/scripts/global.lua");
    const NamedModCatalog catalog = readNamedModCatalog(mods);
    REQUIRE(catalog.find("zz") != nullptr);
    CHECK_FALSE(catalog.find("zz")->contentManifest.has_value());
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod lifecycle: an install interrupted at each rename is recovered whole")
{
    const ContentModPublishStop stops[] = {ContentModPublishStop::Journal, ContentModPublishStop::OlderPreviousAside,
        ContentModPublishStop::InstalledAside, ContentModPublishStop::ReplacementIn};

    for (const ContentModPublishStop stop : stops)
    {
        CAPTURE(int(stop));
        const std::filesystem::path root = temporaryRoot("install_stop");
        const std::filesystem::path mods = modsWithTwoVersions(root);
        const std::map<std::string, std::string> installed = folderFiles(mods / "zz");
        const std::map<std::string, std::string> kept = folderFiles(mods / ContentModPreviousFolder / "zz");
        const std::string enabled = readText(mods / EnabledModListFileName);
        const std::filesystem::path update = writeMod(root, "zz", "1.2.0");
        ContentModInstallResult result;
        std::string error;

        // The process "ends" at the stop: the journal and every folder stay as they are.
        CHECK_FALSE(installContentMod(update, mods, result, error, stop));
        const std::string journal = "zz" + std::string(ContentModJournalSuffix);
        REQUIRE(std::filesystem::exists(mods / ContentModStagingFolder / journal));

        // The next start recovers it: the update undone, or finished once the new folder was in.
        const std::vector<ContentModRecovery> recoveries = recoverContentModPublications(mods);
        REQUIRE(recoveries.size() == 1);
        CHECK(recoveries[0].id == "zz");
        CHECK(recoveries[0].operation == "install");
        CHECK_MESSAGE(recoveries[0].recovered, recoveries[0].message);

        if (stop == ContentModPublishStop::ReplacementIn)
        {
            CHECK(recoveries[0].version == "1.2.0");
            CHECK(folderFiles(mods / "zz") == folderFiles(update));
            CHECK(folderFiles(mods / ContentModPreviousFolder / "zz") == installed);
        }
        else
        {
            CHECK(recoveries[0].version == "1.1.0");
            CHECK(folderFiles(mods / "zz") == installed);
            CHECK(folderFiles(mods / ContentModPreviousFolder / "zz") == kept);
        }

        // The enabled order is untouched, the installer's folders are gone, and the mod reads and is on.
        CHECK(readText(mods / EnabledModListFileName) == enabled);
        CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder));
        const NamedModCatalog catalog = readNamedModCatalog(mods);
        REQUIRE(catalog.find("zz") != nullptr);
        CHECK(catalog.find("zz")->contentManifest.has_value());
        CHECK(catalog.enabledIds == std::vector<std::string>{"zz"});
        CHECK(recoverContentModPublications(mods).empty());

        // And the next install goes through.
        REQUIRE_MESSAGE(installContentMod(writeMod(root, "zz", "1.3.0"), mods, result, error), error);
        CHECK(versionIn(mods / "zz") == "1.3.0");
        std::filesystem::remove_all(root);
    }

    // A first install that ended half way leaves no mod and no staging folder.
    const std::filesystem::path root = temporaryRoot("install_new");
    const std::filesystem::path mods = root / "mods";
    ContentModInstallResult result;
    std::string error;
    CHECK_FALSE(installContentMod(writeMod(root, "yy", "1.0.0"), mods, result, error,
        ContentModPublishStop::Journal));
    const std::vector<ContentModRecovery> recoveries = recoverContentModPublications(mods);
    REQUIRE(recoveries.size() == 1);
    CHECK(recoveries[0].recovered);
    CHECK(recoveries[0].version.empty());
    CHECK_FALSE(std::filesystem::exists(mods / "yy"));
    CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod lifecycle: an install recovers an interrupted one of the same mod first")
{
    const std::filesystem::path root = temporaryRoot("install_again");
    const std::filesystem::path mods = modsWithTwoVersions(root);
    ContentModInstallResult result;
    std::string error;
    CHECK_FALSE(installContentMod(writeMod(root, "zz", "1.2.0"), mods, result, error,
        ContentModPublishStop::InstalledAside));
    CHECK_FALSE(std::filesystem::exists(mods / "zz"));

    // `oymap mod install` or the Mods page without a restart in between: the installed 1.1.0 comes back first.
    REQUIRE_MESSAGE(installContentMod(writeMod(root, "zz", "1.2.0"), mods, result, error), error);
    CHECK(result.updated);
    CHECK(result.previousVersion == "1.1.0");
    CHECK(versionIn(mods / "zz") == "1.2.0");
    CHECK(versionIn(mods / ContentModPreviousFolder / "zz") == "1.1.0");
    CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod lifecycle: a rollback interrupted at each rename is recovered whole")
{
    const ContentModPublishStop stops[] = {ContentModPublishStop::Journal, ContentModPublishStop::InstalledAside,
        ContentModPublishStop::ReplacementIn};

    for (const ContentModPublishStop stop : stops)
    {
        CAPTURE(int(stop));
        const std::filesystem::path root = temporaryRoot("rollback_stop");
        const std::filesystem::path mods = modsWithTwoVersions(root);
        const std::map<std::string, std::string> installed = folderFiles(mods / "zz");
        const std::map<std::string, std::string> kept = folderFiles(mods / ContentModPreviousFolder / "zz");
        const std::string enabled = readText(mods / EnabledModListFileName);
        std::string error;
        CHECK_FALSE(rollbackContentMod(mods, "zz", error, stop));

        const std::vector<ContentModRecovery> recoveries = recoverContentModPublications(mods);
        REQUIRE(recoveries.size() == 1);
        CHECK(recoveries[0].operation == "rollback");
        CHECK_MESSAGE(recoveries[0].recovered, recoveries[0].message);
        const bool finished = stop == ContentModPublishStop::ReplacementIn;
        CHECK(recoveries[0].version == (finished ? "1.0.0" : "1.1.0"));
        CHECK(folderFiles(mods / "zz") == (finished ? kept : installed));
        CHECK(folderFiles(mods / ContentModPreviousFolder / "zz") == (finished ? installed : kept));
        CHECK(readText(mods / EnabledModListFileName) == enabled);
        CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder));
        std::filesystem::remove_all(root);
    }
}

TEST_CASE("content mod lifecycle: a publication that cannot be put back is reported and blocks the next one")
{
    const std::filesystem::path root = temporaryRoot("unrecoverable");
    const std::filesystem::path mods = modsWithTwoVersions(root);
    ContentModInstallResult result;
    std::string error;
    CHECK_FALSE(installContentMod(writeMod(root, "zz", "1.2.0"), mods, result, error,
        ContentModPublishStop::InstalledAside));

    // Both folders the journal could restore from are gone (deleted by hand, a disk error).
    std::filesystem::remove_all(mods / ContentModPreviousFolder / "zz");

    for (const std::filesystem::directory_entry &entry :
        std::filesystem::directory_iterator(mods / ContentModStagingFolder))
    {
        if (entry.is_directory())
        {
            std::filesystem::remove_all(entry.path());
        }
    }

    const std::vector<ContentModRecovery> recoveries = recoverContentModPublications(mods);
    REQUIRE(recoveries.size() == 1);
    CHECK_FALSE(recoveries[0].recovered);
    CHECK_FALSE(recoveries[0].message.empty());
    CHECK(std::filesystem::exists(mods / ContentModStagingFolder / ("zz" + std::string(ContentModJournalSuffix))));
    CHECK_FALSE(installContentMod(writeMod(root, "zz", "1.3.0"), mods, result, error));
    CHECK_MESSAGE(contains(error, "did not finish"), error);
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod lifecycle: replacing a mod that is on needs a restart, also under the same version")
{
    const std::filesystem::path root = temporaryRoot("restart");
    const std::filesystem::path mods = modsWithTwoVersions(root);
    install(writeMod(root, "yy", "1.0.0"), mods);
    const auto changesSince = [&mods](const ModsFolderState &start)
    { return modsFolderChanges(start, modsFolderState(readNamedModCatalog(mods))); };
    const auto updatedOnly = [](const std::vector<ModsFolderChange> &changes, const std::string &id)
    { return changes.size() == 1 && changes[0].id == id && changes[0].kind == ModChangeKind::Updated; };

    ModsFolderState start = modsFolderState(readNamedModCatalog(mods));
    CHECK(changesSince(start).empty());
    CHECK(changedActiveMods(start, mods).empty());

    // The same version installed again (other bytes or not): the mod that is on has other files.
    install(writeMod(root, "zz", "1.1.0"), mods);
    CHECK(updatedOnly(changesSince(start), "zz"));
    CHECK(changedActiveMods(start, mods) == std::vector<std::string>{"zz"});

    // A rollback.
    start = modsFolderState(readNamedModCatalog(mods));
    std::string error;
    REQUIRE_MESSAGE(rollbackContentMod(mods, "zz", error), error);
    CHECK(updatedOnly(changesSince(start), "zz"));
    CHECK(changedActiveMods(start, mods) == std::vector<std::string>{"zz"});

    // A file changed by hand, and a mod turned off whose folder then changed.
    start = modsFolderState(readNamedModCatalog(mods));
    writeText(mods / "zz/scripts/global.lua", "-- edited by hand, a longer line\n");
    CHECK(changedActiveMods(start, mods) == std::vector<std::string>{"zz"});
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "zz", false, error), error);
    CHECK(changedActiveMods(start, mods) == std::vector<std::string>{"zz"});
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "zz", true, error), error);

    // A mod that is off waits for nothing when its folder changes under the same version; its listing is the page's.
    start = modsFolderState(readNamedModCatalog(mods));
    install(writeMod(root, "yy", "1.0.0"), mods);
    writeText(mods / "zz/listing.yml", "summary: read by the Mods page as it is\n");
    CHECK(changesSince(start).empty());
    CHECK(changedActiveMods(start, mods).empty());

    // Removed while it was on.
    REQUIRE_MESSAGE(removeContentMod(mods, "zz", error), error);
    CHECK(changedActiveMods(start, mods) == std::vector<std::string>{"zz"});
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod lifecycle: install messages say the state a mod keeps")
{
    const std::filesystem::path root = temporaryRoot("messages");
    const std::filesystem::path mods = root / "mods";
    ContentModInstallResult result;
    std::string error;

    REQUIRE_MESSAGE(installContentMod(writeMod(root, "zz", "1.0.0"), mods, result, error), error);
    CHECK_FALSE(result.updated);
    CHECK_FALSE(result.enabled);
    CHECK(contains(modRegistryInstalledLine(result), "it stays off until it is turned on"));
    CHECK(contains(modInstalledText("Mod zz", false, false).body, "It stays off until you turn it on"));

    // An update of a mod that is off stays off.
    REQUIRE_MESSAGE(installContentMod(writeMod(root, "zz", "1.1.0"), mods, result, error), error);
    CHECK(result.updated);
    CHECK_FALSE(result.enabled);
    CHECK(contains(modRegistryInstalledLine(result), "(an update); 1.0.0 is kept for a rollback; it stays off"));
    CHECK(contains(modInstalledText("Mod zz", true, false).body, "It stays off, as it was."));

    // An update of a mod that is on stays on and loads at the next start.
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "zz", true, error), error);
    REQUIRE_MESSAGE(installContentMod(writeMod(root, "zz", "1.2.0"), mods, result, error), error);
    CHECK(result.updated);
    CHECK(result.enabled);
    CHECK(contains(modRegistryInstalledLine(result), "it stays on, and the new version loads at the next start"));
    CHECK(contains(modInstalledText("Mod zz", true, true).body, "It stays on"));
    CHECK(readNamedModCatalog(mods).enabledIds == std::vector<std::string>{"zz"});
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod save: the writer refuses what the reader refuses, and keeps the old file")
{
    const std::filesystem::path root = temporaryRoot("save");
    const std::filesystem::path path = root / "limit.oysav";
    GameSaveData save;
    save.mapFileName = "out09.odm";

    for (size_t index = 0; index < SavedContentModLimit; ++index)
    {
        save.contentMods.mods.push_back({"mod" + std::to_string(index), "1.0.0", 1, 0, 1, std::string(64, 'a')});
    }

    // 256 gameplay mods: written and read back whole.
    std::string error;
    CHECK(saveDataWriteProblem(save, 1024).empty());
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> loaded = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(loaded.has_value(), error);
    CHECK(loaded->contentMods.mods.size() == SavedContentModLimit);
    const std::string written = readText(path);

    // 257: refused before anything is written; the save it would replace stays byte for byte.
    GameSaveData tooMany = save;
    tooMany.contentMods.mods.push_back({"mod_more", "1.0.0", 1, 0, 1, std::string(64, 'b')});
    CHECK_FALSE(saveDataWriteProblem(tooMany, 1024).empty());
    CHECK_FALSE(saveGameDataToPath(path, tooMany, error));
    CHECK_MESSAGE(contains(error, "would not load again"), error);
    CHECK(readText(path) == written);

    // A record the reader would refuse for its contents, and the file size limit at its boundary.
    GameSaveData twice = save;
    twice.contentMods.mods[1].id = twice.contentMods.mods[0].id;
    CHECK_FALSE(saveDataWriteProblem(twice, 1024).empty());
    CHECK(saveDataWriteProblem(save, SaveFileSizeLimit).empty());
    CHECK_FALSE(saveDataWriteProblem(save, SaveFileSizeLimit + 1).empty());

    // Nothing is left beside the save.
    std::vector<std::string> names;

    for (const std::filesystem::directory_entry &entry : std::filesystem::directory_iterator(root))
    {
        names.push_back(entry.path().filename().string());
    }

    CHECK(names == std::vector<std::string>{"limit.oysav"});
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod translation add-on: a listing installs, is never mounted, and nothing else is let in")
{
    const std::filesystem::path root = temporaryRoot("addon");
    const std::filesystem::path mods = root / "mods";
    ContentModInstallResult result;
    std::string error;

    // Both registry fixtures install with their target absent: one with a listing and its picture, one without.
    REQUIRE_MESSAGE(installContentMod(AddOnFixtures / "isle_target_fr", mods, result, error), error);
    REQUIRE_MESSAGE(installContentMod(AddOnFixtures / "isle_target_de", mods, result, error), error);
    CHECK(std::filesystem::exists(mods / "isle_target_fr/listing/preview.png"));

    // The Mods page's listing reader opens it.
    const std::optional<ContentModListing> listing = parseContentModListing(
        readText(mods / "isle_target_fr" / ContentModListingFileName), error);
    REQUIRE_MESSAGE(listing, error);
    CHECK(listing->preview == "listing/preview.png");

    // Turned on without its target, each waits.
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "isle_target_fr", true, error), error);
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "isle_target_de", true, error), error);
    NamedModCatalog catalog = readNamedModCatalog(mods);
    REQUIRE(catalog.find("isle_target_fr") != nullptr);
    REQUIRE(catalog.find("isle_target_fr")->contentManifest.has_value());
    CHECK(catalog.find("isle_target_fr")->contentManifest->translationLanguages == std::vector<std::string>{"fr"});
    NamedModResolveContext context;
    context.worlds = std::vector<std::string>{"mm7"};
    resolveNamedMods(catalog, context);
    CHECK(catalog.translationOrder.empty());
    CHECK(catalog.find("isle_target_fr")->state == NamedModState::Waiting);
    CHECK(catalog.find("isle_target_fr")->code == ContentModProblemCode::WaitsMissing);

    // Mounted, an add-on serves its catalogue only: no listing file, no assets folder.
    catalog.translationOrder = {"isle_target_fr"};
    const std::vector<Engine::PrivateModRoot> roots = catalog.privateRoots();
    REQUIRE(roots.size() == 1);
    CHECK(roots[0].files == std::vector<std::string>{"languages/fr/text/mod.po"});
    CHECK(roots[0].directories.empty());

    // With its target installed and on before it, it translates.
    std::filesystem::copy(
        AddOnFixtures / "isle_target", mods / "isle_target", std::filesystem::copy_options::recursive);
    // The registry's target fixture has no map files; the game's reader needs them to be there.
    writeText(mods / "isle_target/maps/targetisle.odm", "odm");
    writeText(mods / "isle_target/maps/targetcave.blv", "blv");
    writeText(mods / EnabledModListFileName, "format: 1\nenabled: [isle_target, isle_target_fr]\n");
    catalog = readNamedModCatalog(mods);
    REQUIRE(catalog.find("isle_target") != nullptr);
    REQUIRE_MESSAGE(catalog.find("isle_target")->contentManifest.has_value(), catalog.find("isle_target")->reason);
    resolveNamedMods(catalog, context);
    CHECK(catalog.translationOrder == std::vector<std::string>{"isle_target_fr"});

    // Anything else in an add-on is refused: another file, a picture outside the rules, a folder under listing/.
    const std::vector<std::pair<std::string, std::string>> refused = {{"notes.txt", "notes.txt"},
        {"listing/Preview2.png", "listing/Preview2.png"}, {"listing/sub/a.png", "listing/sub/a.png"},
        {"listing/" + std::string(65, 'a') + ".png", "listing/aaaa"}, {"listing/extra.yml", "listing/extra.yml"}};

    for (const auto &[file, reason] : refused)
    {
        CAPTURE(file);
        const std::filesystem::path copy = root / "copy" / "isle_target_fr";
        std::filesystem::remove_all(root / "copy");
        std::filesystem::create_directories(root / "copy");
        std::filesystem::copy(AddOnFixtures / "isle_target_fr", copy, std::filesystem::copy_options::recursive);
        writeText(copy / file, "x");
        CHECK_FALSE(installContentMod(copy, mods, result, error));
        CHECK_MESSAGE(contains(error, reason), error);
    }

    // A picture name of the most characters is let in.
    const std::filesystem::path copy = root / "copy" / "isle_target_fr";
    std::filesystem::remove_all(root / "copy");
    std::filesystem::create_directories(root / "copy");
    std::filesystem::copy(AddOnFixtures / "isle_target_fr", copy, std::filesystem::copy_options::recursive);
    std::filesystem::copy_file(copy / "listing/preview.png", copy / ("listing/" + std::string(64, 'b') + ".png"));
    REQUIRE_MESSAGE(installContentMod(copy, mods, result, error), error);
    CHECK(isContentModAddOnListingFile("listing/preview-2_b.png"));
    CHECK_FALSE(isContentModAddOnListingFile("listing/.png"));
    CHECK_FALSE(isContentModAddOnListingFile("listing.yaml"));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod registry: a requirement's upper bound is read and the install preview lists what is missing")
{
    const std::string live = readText(std::filesystem::path(OPENYAMM_SOURCE_DIR)
        / "tests/fixtures/mod_registry/live/index.json");
    const auto withRequires = [&live](const std::string &requirements)
    {
        std::string text = live;
        const std::string from = "\"requires\": []";
        const size_t at = text.find(from);
        REQUIRE(at != std::string::npos);
        return text.replace(at, from.size(), "\"requires\": " + requirements);
    };
    std::string error;

    const std::optional<ModRegistryIndex> bounded = parseModRegistryIndex(
        withRequires("[{\"mod\": \"saltwatch\", \"version\": \"1.0.1\", \"below\": \"2.0\"}, "
                     "{\"mod\": \"harbour\", \"version\": \"1.0.0\", \"below\": null}]"),
        ModRegistrySiteUrl, error);
    REQUIRE_MESSAGE(bounded, error);
    const ModRegistryRelease *pRelease = nullptr;

    for (const ModRegistryMod &mod : bounded->mods)
    {
        for (const ModRegistryRelease &release : mod.releases)
        {
            pRelease = release.requirements.empty() ? pRelease : &release;
        }
    }

    REQUIRE(pRelease != nullptr);
    REQUIRE(pRelease->requirements.size() == 2);
    CHECK(pRelease->requirements[0].below == "2.0");
    CHECK(pRelease->requirements[1].below.empty());

    // A bound not above the least version, or a version that is no number, breaks the index.
    CHECK_FALSE(parseModRegistryIndex(withRequires("[{\"mod\": \"saltwatch\", \"version\": \"1.0.1\", \"below\": "
                                                   "\"1.0.1\"}]"),
        ModRegistrySiteUrl, error));
    CHECK_FALSE(parseModRegistryIndex(withRequires("[{\"mod\": \"saltwatch\", \"version\": \"one\"}]"),
        ModRegistrySiteUrl, error));

    // The preview: saltwatch at 2.0.0 is outside the range, harbour is not installed; an installed mod that needs
    // "isle" below 1.1 would stay off with the release 1.1.0 of isle.
    ModRegistryRelease release = *pRelease;
    release.version = "1.1.0";
    const std::map<std::string, ContentModVersion> versions = {{"saltwatch", {2, 0, 0}}};
    ContentModRequirement needsOldIsle;
    needsOldIsle.id = "isle";
    needsOldIsle.minimumVersion = {1, 0, 0};
    needsOldIsle.belowVersion = ContentModVersion{1, 1, 0};
    const ModRegistryInstallPreview preview =
        previewModRegistryInstall("isle", release, versions, {{"fishing", {needsOldIsle}}, {"saltwatch", {}}});
    REQUIRE(preview.missing.size() == 2);
    CHECK(preview.missing[0].code == ContentModProblemCode::RequiresVersionBelow);
    CHECK(preview.missing[1].code == ContentModProblemCode::RequiresMissing);
    REQUIRE(preview.dependents.size() == 1);
    CHECK(preview.dependents[0].id == "fishing");
    CHECK(preview.dependents[0].code == ContentModProblemCode::RequiresVersionBelow);

    // Everything installed in range: nothing to say.
    const ModRegistryInstallPreview fits = previewModRegistryInstall("isle", release,
        {{"saltwatch", {1, 4, 0}}, {"harbour", {1, 0, 0}}}, {{"fishing", {}}});
    CHECK(fits.missing.empty());
    CHECK(fits.dependents.empty());

    // The preview's sentences, whole with their ranges, also where the refusal leaves the upper bound out.
    const ModNameLookup name = [](const std::string &id) { return id; };
    CHECK(modInstallPreviewText(preview.missing[0], "", name)
        == "It needs saltwatch from 1.0.1 and below 2.0.0; you have 2.0.0: install a release in that range as well.");
    CHECK(modInstallPreviewText(preview.missing[1], "", name)
        == "It needs harbour 1.0.0 or later, which is not installed: install it as well.");
    CHECK(modInstallPreviewText(preview.dependents[0], preview.dependents[0].id, name)
        == "fishing needs isle from 1.0.0 and below 1.1.0: with 1.1.0, fishing stays off.");
    const ModRegistryInstallPreview absent = previewModRegistryInstall("isle", release, {}, {});
    REQUIRE(absent.missing.size() == 2);
    CHECK(modInstallPreviewText(absent.missing[0], "", name)
        == "It needs saltwatch from 1.0.1 and below 2.0.0, which is not installed: install it as well.");

    // The new refusal sentences.
    CHECK(contentModProblemText(ContentModProblemCode::RequiresVersionBelow,
              {{"mod", "isle"}, {"version", "1.0.0"}, {"below", "1.1.0"}, {"installed", "1.1.0"}}, name)
        == "It needs isle from 1.0.0 and below 1.1.0; 1.1.0 is installed.");
    CHECK(contentModProblemText(ContentModProblemCode::TooMany, {{"limit", "256"}}, name)
        == "256 gameplay mods are on already; a save records no more.");
    CHECK(contains(contentModProblemText(ContentModProblemCode::LuaApi, {{"api", "1.3"}, {"game", "1.0"}}, name),
        "mod Lua API 1.3"));
    CHECK(contains(contentModProblemText(ContentModProblemCode::LuaFeature,
                       {{"feature", "timers"}, {"revision", "2"}, {"game", "1"}}, name),
        "timers at revision 2"));
}
