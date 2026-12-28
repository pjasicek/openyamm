#include "game/content/ContentModInstaller.h"
#include "game/content/ContentModListing.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ModsFolderState.h"
#include "game/content/NamedMods.h"
#include "game/maps/SaveGame.h"
#include "game/ui/ModsPageText.h"
#include "tests/SaveIndoorResetCarryCuts.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <chrono>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <map>
#include <optional>
#include <string>
#include <vector>

// The player's side of content mods (package P of docs/plans/modding_finish/FINISH_PLAN.md): listing.yml, the
// refusals as codes with values, what a save records of its mods for the Load screen, and the Mods screen's writes to
// the mods folder.
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

std::filesystem::path temporaryFolder(const std::string &name)
{
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_mods_page_" + name + "_" + std::to_string(ticks));
    std::filesystem::create_directories(path);
    return path;
}

ContentModManifest contentMod(const std::string &id, const std::string &extra = "")
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: " + id + "\nname: Mod " + id
        + "\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n" + extra, id, error);
    REQUIRE_MESSAGE(manifest, error);
    return *manifest;
}

const ContentModRefusal &refusalOf(const ContentModSelection &selection, const std::string &id)
{
    const ContentModRefusal *pRefusal = selection.findRefusal(id);

    if (pRefusal == nullptr)
    {
        const auto waiting = std::find_if(selection.inactive.begin(), selection.inactive.end(),
            [&id](const ContentModRefusal &refusal) { return refusal.id == id; });
        pRefusal = waiting != selection.inactive.end() ? &*waiting : nullptr;
    }

    const std::string missing = id + " is neither refused nor waiting";
    REQUIRE_MESSAGE(pRefusal != nullptr, missing);
    return *pRefusal;
}

std::string argumentOf(const ContentModRefusal &refusal, const std::string &name)
{
    for (const auto &[key, value] : refusal.args)
    {
        if (key == name)
        {
            return value;
        }
    }

    return {};
}

std::string modName(const std::string &id)
{
    return "Mod " + id;
}

const std::string ValidListing = "summary: \"A short line about the mod.\"\n"
                                 "description: \"Twenty characters or more of description.\"\n"
                                 "tags: [quest, map]\n"
                                 "preview: listing/preview.png\n";

SavedContentMod savedMod(const std::string &id, const std::string &version)
{
    return {id, version, 1, 0, 1, std::string(64, 'a')};
}

std::vector<uint8_t> readBytes(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    return std::vector<uint8_t>(std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>());
}

void writeBytes(const std::filesystem::path &path, const std::vector<uint8_t> &bytes)
{
    std::ofstream file(path, std::ios::binary | std::ios::trunc);
    file.write(reinterpret_cast<const char *>(bytes.data()), std::streamsize(bytes.size()));
}

constexpr size_t SaveHeaderSize = 8 + sizeof(uint32_t);

uint32_t summarySizeOf(const std::vector<uint8_t> &bytes)
{
    uint32_t size = 0;
    std::memcpy(&size, bytes.data() + SaveHeaderSize, sizeof(size));
    return size;
}
}

TEST_CASE("content mod listing: the example mod's listing reads, and a listing that breaks the schema is refused")
{
    std::string error;
    const std::string example = readContentModTestFile(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "examples" / "mods"
        / "bloodmoon_isle" / "mods" / "bloodmoon_isle" / ContentModListingFileName);
    const std::optional<ContentModListing> listing = parseContentModListing(example, error);
    REQUIRE_MESSAGE(listing, error);
    CHECK(listing->example);
    CHECK(listing->preview == "listing/preview.png");
    CHECK_FALSE(listing->gallery.empty());
    CHECK_FALSE(listing->adds.empty());
    CHECK(listing->sourceUrl.starts_with("https://"));
    CHECK_FALSE(contentModListingParagraphs(listing->description).empty());

    // The least a listing holds; keys and links of a newer game are left out, and `example` marks an example mod.
    std::optional<ContentModListing> minimal = parseContentModListing(ValidListing, error);
    REQUIRE_MESSAGE(minimal, error);
    CHECK_FALSE(minimal->example);
    minimal = parseContentModListing(ValidListing + "example: true\nvideo: x\nlinks: {wiki: \"https://a.b\"}\n", error);
    REQUIRE_MESSAGE(minimal, error);
    CHECK(minimal->example);
    CHECK(minimal->sourceUrl.empty());

    const std::vector<std::pair<std::string, std::string>> broken = {
        {"summary: \"short\"\ndescription: \"Twenty characters or more of description.\"\ntags: [quest]\n"
         "preview: listing/preview.png\n", "summary"},
        {ValidListing + "adds: [\"ab\"]\n", "adds"},
        {ValidListing + "adds: [\"a line\\twith a tab\"]\n", "one line"},
        {"summary: \"A short line about the mod.\"\ndescription: \"Twenty characters or more of description.\"\n"
         "tags: [quest, weather]\npreview: listing/preview.png\n", "weather"},
        {"summary: \"A short line about the mod.\"\ndescription: \"Twenty characters or more of description.\"\n"
         "tags: [quest, quest]\npreview: listing/preview.png\n", "twice"},
        {"summary: \"A short line about the mod.\"\ndescription: \"Twenty characters or more of description.\"\n"
         "tags: [quest]\npreview: pictures/preview.png\n", "preview"},
        {ValidListing + "gallery:\n  - {image: listing/a.png}\n", "image and caption"},
        {ValidListing + "links: {source: \"http://plain.example\"}\n", "https"},
        {ValidListing + "example: maybe\n", "example"},
        {"description: \"Twenty characters or more of description.\"\n", "needs summary"},
    };

    for (const auto &[text, part] : broken)
    {
        CHECK_FALSE(parseContentModListing(text, error));
        CHECK_MESSAGE(textContains(error, part), error);
        CHECK(error.starts_with("listing.yml: "));
    }
}

TEST_CASE("content mod refusals: each carries a code and named values, and the player's sentence names the mods")
{
    ContentModSelectionContext context;
    context.worlds = {"mm6", "mm7"};
    context.packageIds = {"engine", "mm6", "mm7"};
    context.reservations = {contentIdReservation("ruleset maw", "qbits", 10001, 10099)};

    // A world this game lacks, a mod it requires that is off.
    ContentModSelection selection = resolveContentModSelection({contentMod("away", "worlds: [kore]\n")}, context);
    CHECK(refusalOf(selection, "away").code == ContentModProblemCode::World);
    CHECK(argumentOf(refusalOf(selection, "away"), "world") == "kore");

    context.installedOffIds = {"base"};
    selection = resolveContentModSelection({contentMod("addon", "requires:\n  - {mod: base, version: \"1.0\"}\n")},
        context);
    const ContentModRefusal &off = refusalOf(selection, "addon");
    CHECK(off.code == ContentModProblemCode::RequiresOff);
    CHECK(argumentOf(off, "mod") == "base");
    CHECK(contentModProblemText(off.code, off.args, modName) == "It needs Mod base, which is off.");
    CHECK(contentModProblemText(off.code, off.args, modName, true)
        == "It needs Mod base, which is off. Turn Mod base on above it and restart.");
    context.installedOffIds.clear();

    // Scripts run since the mod Lua API 1.0.
    selection = resolveContentModSelection({contentMod("script", "scripts: [events/a.lua]\n")}, context);
    CHECK(selection.gameplay == std::vector<std::string>{"script"});

    // Two mods whose ranges meet: the later one names the earlier; a range over a ruleset's names the ruleset.
    const ContentModManifest first = contentMod("first", "idRanges:\n  qbits: {begin: 200000, end: 200099}\n");
    const ContentModManifest second = contentMod("second", "idRanges:\n  qbits: {begin: 200050, end: 200150}\n");
    selection = resolveContentModSelection({first, second}, context);
    CHECK(selection.gameplay == std::vector<std::string>{"first"});
    const ContentModRefusal &clash = refusalOf(selection, "second");
    CHECK(clash.code == ContentModProblemCode::IdClash);
    CHECK(argumentOf(clash, "mod") == "first");
    CHECK(contentModProblemText(clash.code, clash.args, modName) == "Its numbers clash with Mod first.");

    selection = resolveContentModSelection(
        {contentMod("maw_like", "idRanges:\n  qbits: {begin: 10050, end: 10060}\n")}, context);
    const ContentModRefusal &reserved = refusalOf(selection, "maw_like");
    CHECK(reserved.code == ContentModProblemCode::IdReserved);
    CHECK(argumentOf(reserved, "owner") == "maw");

    // A translation add-on whose target is off waits, with the target named.
    std::string error;
    const std::optional<ContentModManifest> addOn = parseContentModManifest(
        "format: 2\nid: first_cs\nname: First in Czech\nversion: \"1.0\"\napi: \"1.0\"\ntranslation_for: first\n",
        "first_cs", error);
    REQUIRE_MESSAGE(addOn, error);
    context.installedOffIds = {"first"};
    selection = resolveContentModSelection({*addOn}, context);
    const ContentModRefusal &waits = refusalOf(selection, "first_cs");
    CHECK(waits.code == ContentModProblemCode::WaitsOff);
    CHECK(argumentOf(waits, "mod") == "first");

    // The reason stays English for the log, whatever the code.
    CHECK_FALSE(clash.reason.empty());
    CHECK(contentModProblemText("no_such_code", {}, modName).find("openyamm.log") != std::string::npos);
}

TEST_CASE("content mod saves: the load list compares a save's mods with those on, mod by mod")
{
    const std::vector<SavedContentMod> saved = {savedMod("saltwatch", "1.0.0"), savedMod("lantern", "1.2.0")};

    std::vector<SavedContentModCheck> checks = checkSavedContentMods(saved, saved);
    REQUIRE(checks.size() == 2);
    CHECK(std::all_of(checks.begin(), checks.end(),
        [](const SavedContentModCheck &check) { return check.status == SavedContentModStatus::Same; }));
    CHECK(contentModLoadRefusalText(checks, modName).empty());

    // One mod off, one at another version, one on that the save lacks.
    checks = checkSavedContentMods(saved, {savedMod("lantern", "1.3.0"), savedMod("frost", "0.9.0")});
    REQUIRE(checks.size() == 3);
    CHECK(checks[0].id == "saltwatch");
    CHECK(checks[0].status == SavedContentModStatus::NotOn);
    CHECK(checks[1].status == SavedContentModStatus::OtherVersion);
    CHECK(checks[1].currentVersion == "1.3.0");
    CHECK(checks[2].id == "frost");
    CHECK(checks[2].status == SavedContentModStatus::NotInSave);
    CHECK(savedContentModStatusText(checks[0], InstalledModState::Off) == "installed, off");
    CHECK(savedContentModStatusText(checks[0], InstalledModState::NotInstalled) == "not installed");
    CHECK(savedContentModStatusText(checks[1], InstalledModState::On) == "you have 1.3.0");
    CHECK(contentModLoadRefusalText(checks, modName)
        == "This save needs the mod Mod saltwatch 1.0.0, which is not on.");

    // Other files under the same version, and the same mods in another order.
    SavedContentMod changed = savedMod("saltwatch", "1.0.0");
    changed.fingerprint = std::string(64, 'b');
    checks = checkSavedContentMods(saved, {changed, savedMod("lantern", "1.2.0")});
    CHECK(checks[0].status == SavedContentModStatus::OtherFiles);
    checks = checkSavedContentMods(saved, {savedMod("lantern", "1.2.0"), savedMod("saltwatch", "1.0.0")});
    CHECK(std::any_of(checks.begin(), checks.end(),
        [](const SavedContentModCheck &check) { return check.status == SavedContentModStatus::Order; }));
}

TEST_CASE("content mod saves: the summary of version 237 names the mods, and a save of version 236 still does")
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.contentMods.mods = {savedMod("saltwatch", "1.0.0"), savedMod("lantern", "1.2.0")};
    const std::filesystem::path folder = temporaryFolder("save_summary");
    const std::filesystem::path path = folder / "mods.oysav";
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);

    // Version 237: the summary alone holds the mods, and the whole save the same.
    std::optional<GameSaveSummary> summary = loadGameSaveSummaryFromPath(path, error);
    REQUIRE_MESSAGE(summary, error);
    CHECK(summary->contentMods == save.contentMods.mods);
    std::optional<GameSaveData> loaded = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(loaded->contentMods == save.contentMods);

    // Version 236 kept the mods in the record at the save's end, before the numbers: the summary's mods block
    // (its size found against the same save without mods) moves there.
    GameSaveData plain = save;
    plain.contentMods.mods.clear();
    const std::filesystem::path plainPath = folder / "plain.oysav";
    REQUIRE_MESSAGE(saveGameDataToPath(plainPath, plain, error), error);
    std::vector<uint8_t> bytes = readBytes(path);
    SaveIndoorResetCarryCuts::eraseSharedPouch(save, bytes);
    SaveIndoorResetCarryCuts::eraseLootFilterSkillBonus(save, bytes);
    SaveIndoorResetCarryCuts::eraseSummaryLoneHero(bytes);
    const std::vector<size_t> historyCuts = SaveIndoorResetCarryCuts::questHistoryOffsets(save);

    for (auto it = historyCuts.rbegin(); it != historyCuts.rend(); ++it)
    {
        bytes.erase(bytes.begin() + std::ptrdiff_t(*it));
    }

    // Remove what version 245 added: the count of the mods' facts, both current scenes' part (GameSaveData has them
    // always) and the count of removed mods.
    bytes.resize(bytes.size() - 2 * sizeof(uint32_t) - 2 * (2 * sizeof(uint64_t) + 3 * sizeof(uint32_t) + 1));
    // Remove the v238 fixed owner count and the two pairs of map signatures.
    bytes.resize(bytes.size() - sizeof(uint32_t) - 4 * sizeof(uint64_t));
    const uint32_t previous = 237;
    std::memcpy(bytes.data() + 8, &previous, sizeof(previous));
    const auto release = parseContentModManifest(
        "format: 2\nid: saltwatch\nname: Saltwatch\nversion: '1.2'\napi: '1.1'\nsave_schema: 1\ncompatible_from: '1.0'",
        "saltwatch", error);
    REQUIRE_MESSAGE(release, error);
    ContentModSaveRecord target = save.contentMods;
    target.mods[0] = {"saltwatch", "1.2", 1, 1, 1, std::string(64, 'b')};
    const std::filesystem::path previousPath = folder / "previous.oysav";
    writeBytes(previousPath, bytes);
    loaded = loadGameDataFromPath(previousPath, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(loaded->contentMods == save.contentMods);
    CHECK(contentModSaveMismatch(loaded->contentMods, target, {*release}).empty());
    const uint32_t summarySize = summarySizeOf(bytes);
    const uint32_t blockSize = summarySize - (summarySizeOf(readBytes(plainPath)) - uint32_t(2 * sizeof(bool)))
        + uint32_t(sizeof(uint32_t));
    const size_t blockOffset = SaveHeaderSize + sizeof(uint32_t) + summarySize - blockSize;
    const std::vector<uint8_t> block(bytes.begin() + std::ptrdiff_t(blockOffset),
        bytes.begin() + std::ptrdiff_t(blockOffset + blockSize));
    bytes.erase(bytes.begin() + std::ptrdiff_t(blockOffset), bytes.begin() + std::ptrdiff_t(blockOffset + blockSize));
    const uint32_t legacySummarySize = summarySize - blockSize;
    std::memcpy(bytes.data() + SaveHeaderSize, &legacySummarySize, sizeof(legacySummarySize));
    // The record's mods come before its numbers' count (none), which ends the save.
    bytes.insert(bytes.end() - std::ptrdiff_t(sizeof(uint32_t)), block.begin(), block.end());
    const uint32_t version = 236;
    std::memcpy(bytes.data() + 8, &version, sizeof(version));
    const std::filesystem::path legacyPath = folder / "legacy.oysav";
    writeBytes(legacyPath, bytes);

    summary = loadGameSaveSummaryFromPath(legacyPath, error);
    REQUIRE_MESSAGE(summary, error);
    CHECK(summary->contentMods == save.contentMods.mods);
    loaded = loadGameDataFromPath(legacyPath, error);
    REQUIRE_MESSAGE(loaded, error);
    CHECK(loaded->contentMods == save.contentMods);
    CHECK(contentModSaveMismatch(loaded->contentMods, target, {*release}).empty());
    std::filesystem::remove_all(folder);
}

TEST_CASE("content mod page: the folder's changes since the start, and the order and removal it writes")
{
    const std::filesystem::path mods = temporaryFolder("folder");

    for (const std::string id : {"alpha", "beta", "gamma"})
    {
        writeContentModTestFile(mods / id / NamedModManifestFileName, "format: 2\nid: " + id + "\nname: " + id
            + "\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n");
    }

    writeContentModTestFile(mods / EnabledModListFileName, formatEnabledModList({"alpha", "beta"}));
    const ModsFolderState start = modsFolderState(readNamedModCatalog(mods));
    CHECK(start.enabledIds == std::vector<std::string>{"alpha", "beta"});
    CHECK(start.versions.at("gamma") == "1.0.0");
    CHECK(modsFolderChanges(start, start).empty());

    // Moving beta up moves alpha down; turning gamma on is a change of its own and moves nobody.
    std::string error;
    REQUIRE_MESSAGE(moveNamedMod(mods, "beta", -1, error), error);
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "gamma", true, error), error);
    std::vector<ModsFolderChange> changes = modsFolderChanges(start, modsFolderState(readNamedModCatalog(mods)));
    REQUIRE(changes.size() == 3);
    CHECK(changes[0].id == "alpha");
    CHECK(changes[0].kind == ModChangeKind::MovedDown);
    CHECK(changes[1].kind == ModChangeKind::MovedUp);
    CHECK(changes[2].kind == ModChangeKind::TurnedOn);
    CHECK(readNamedModCatalog(mods).enabledIds == std::vector<std::string>{"beta", "alpha", "gamma"});

    // Past the ends, and a mod the list lacks.
    CHECK(moveNamedMod(mods, "beta", -1, error));
    CHECK(readNamedModCatalog(mods).enabledIds.front() == "beta");
    CHECK_FALSE(moveNamedMod(mods, "delta", 1, error));

    // Turning alpha off takes it out of the order without moving beta.
    REQUIRE_MESSAGE(moveNamedMod(mods, "beta", 1, error), error);
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "alpha", false, error), error);
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "gamma", false, error), error);
    changes = modsFolderChanges(start, modsFolderState(readNamedModCatalog(mods)));
    REQUIRE(changes.size() == 1);
    CHECK(changes[0].id == "alpha");
    CHECK(changes[0].kind == ModChangeKind::TurnedOff);

    // Removal turns the mod off and keeps its folder in .previous, where a rollback finds it.
    REQUIRE_MESSAGE(removeContentMod(mods, "beta", error), error);
    CHECK_FALSE(std::filesystem::exists(mods / "beta"));
    CHECK(std::filesystem::exists(mods / ContentModPreviousFolder / "beta" / NamedModManifestFileName));
    CHECK(readNamedModCatalog(mods).enabledIds.empty());
    changes = modsFolderChanges(start, modsFolderState(readNamedModCatalog(mods)));
    CHECK(std::any_of(changes.begin(), changes.end(), [](const ModsFolderChange &change)
        { return change.id == "beta" && change.kind == ModChangeKind::Removed; }));
    CHECK_FALSE(removeContentMod(mods, "beta", error));
    REQUIRE_MESSAGE(rollbackContentMod(mods, "beta", error), error);
    CHECK(std::filesystem::exists(mods / "beta" / NamedModManifestFileName));

    // The files of a mod folder read without installing it, as for a ZIP put into the folder.
    std::map<std::string, std::string> files;
    REQUIRE_MESSAGE(readContentModPackageFiles(mods / "gamma", {NamedModManifestFileName, ContentModListingFileName},
        4096, files, error), error);
    CHECK(files.contains(NamedModManifestFileName));
    CHECK_FALSE(files.contains(ContentModListingFileName));
    std::filesystem::remove_all(mods);
}
