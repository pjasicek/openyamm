#pragma once

#include "engine/ModFileRules.h"
#include "game/content/ContentModManifest.h"

#include <array>
#include <cstdint>
#include <filesystem>
#include <functional>
#include <map>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace OpenYAMM::Game
{
// A mods folder on disk (docs/NAMED_MODS.md), shared by the game, its Mods page and Map Studio (`oymap mod
// install`, `mod check`): how a content mod's folder is read, the enabled list, and the installer that brings a mod
// folder or ZIP into the mods folder. The installer checks everything before anything is published, publishes by
// renames only and never changes enabled.yml: a new mod stays off, an update keeps its state.
inline constexpr const char *NamedModManifestFileName = "mod.yml";
inline constexpr const char *EnabledModListFileName = "enabled.yml";
// The installer's folders inside the mods folder. The catalogue reads no folder whose name starts with a dot.
inline constexpr const char *ContentModStagingFolder = ".staging";
inline constexpr const char *ContentModPreviousFolder = ".previous";
// Releases that saves still name, kept as <archive>/<id>/<version>-<fingerprint prefix>/ (contentModArchiveName) when
// an install or removal pushes them out of .previous; the game prunes them (ContentModArchive.h).
inline constexpr const char *ContentModArchiveFolder = ".archive";
// A publication's journal, <staging>/<id><suffix>: written before the first rename of an install, a rollback or a
// removal and removed after the last, so that recoverContentModPublications can finish or undo one that a process
// left half done.
inline constexpr const char *ContentModJournalSuffix = ".publish";

// The file types a mod may hold and its count and size limits are engine/ModFileRules.h's: the installer refuses any
// other file, and so do the mod folder reader, the game's private folder serving and the mod registry's CI.
// The largest declared text file (a table, an operations file, a script, a catalogue) the reader reads.
inline constexpr uintmax_t ContentModTextFileLimit = 8u * 1024u * 1024u;

// Why the files of a mod folder (`modRoot` holds its mod.yml) would not install as they are, or empty: the
// installer's checks of every file (a link, a path or type it refuses, two names that differ only in case, a count
// or size over its limit; sources that `oymap mod zip` leaves out do not count), for `oymap mod check` and the
// registry's CI.
std::string contentModFolderFileProblem(const std::filesystem::path &modRoot);

// Lower case letters, digits and underscores, and not a name the mods folder uses itself (engine, worlds).
bool isValidNamedModId(const std::string &id);

// enabled.yml: `format: 1` and `enabled: [ids]` in mount order. Repeated ids are kept once, at their first place.
std::optional<std::vector<std::string>> parseEnabledModList(const std::string &yamlText, std::string &errorMessage);
std::string formatEnabledModList(const std::vector<std::string> &ids);

// Switches a mod on (appended to the end of enabled.yml) or off (taken out of it); the folder must hold it when it is
// switched on. False with the reason, and nothing written, when enabled.yml is malformed or the mod is not installed.
bool setNamedModEnabled(
    const std::filesystem::path &modsRoot,
    const std::string &id,
    bool enabled,
    std::string &errorMessage);

// Writes enabled.yml as `ids`, in that order (a restore of the mods a save needs). False with the reason, and nothing
// written, when one of them is not installed.
bool setEnabledModList(
    const std::filesystem::path &modsRoot,
    const std::vector<std::string> &ids,
    std::string &errorMessage);

// Whether a path inside a mod is one of the files of its Mods page listing that a translation add-on may carry:
// listing.yml, or listing/<name>.png (name: lower case letters, digits, '-' and '_', at most 64 characters). Only the
// Mods screen's listing reader opens them; the game never mounts them.
bool isContentModAddOnListingFile(const std::string &path);

// A format 2 mod's folder as the game reads it: its manifest (`folderName` must be its id) with the texts of its table
// and operations files, its new maps' files and its catalogues. The folder is private: one that holds engine/ or
// worlds/, a declared file (declaredContentModFiles: tables, map operations, new maps, scripts, bindings; what the game
// mounts) that is missing, a link or outside it, a text file over ContentModTextFileLimit, or any file the installer
// would refuse (contentModFolderFileProblem: type, case, count, size) is refused, and a translation add-on holds its
// manifest, its catalogues and its listing files (isContentModAddOnListingFile) only.
std::optional<ContentModManifest> readContentModFolder(
    const std::filesystem::path &modRoot,
    const std::string &manifestText,
    const std::string &folderName,
    std::string &errorMessage);

struct ContentModInstallResult
{
    std::string id;
    // mod.yml's format: 1 or 2.
    uint32_t format = 0;
    std::string version;
    // The folder it was published to: <mods>/<id>.
    std::filesystem::path folder;
    size_t fileCount = 0;
    uintmax_t byteCount = 0;
    // An update: the mod was installed before; its old folder is kept in <mods>/.previous/<id> for a rollback.
    bool updated = false;
    std::string previousVersion;
    // Whether enabled.yml lists the mod: the installer never changes it, so a new mod is off and an update keeps the
    // state the installed version had.
    bool enabled = false;
};

// Where a publication stops, for tests of an interrupted process (a crash, a power cut): the call returns false at
// that point as if the process had ended there, leaving every folder and the journal as they are. The game and the
// tools always pass None.
enum class ContentModPublishStop
{
    None,
    // The journal is written; nothing has moved yet.
    Journal,
    // An install over an installed mod: the older folder of .previous has moved out to be deleted.
    OlderPreviousAside,
    // The installed folder has moved aside (an install: into .previous; a rollback: into the staging folder).
    InstalledAside,
    // The new (install) or the earlier (rollback) folder has moved in as <mods>/<id>; a rollback has not yet moved the
    // folder it replaced to .previous.
    ReplacementIn,
    // A removal: enabled.yml no longer lists the mod (its folder is in .previous already); the older kept release
    // has not gone to the archive yet.
    EnabledListWritten,
};

// The hex digits of a save's fingerprint an archived release's folder name keeps.
inline constexpr size_t ContentModArchiveFingerprintDigits = 16;

// "<version>-<the first ContentModArchiveFingerprintDigits of fingerprint>": the folder name of a release in the
// archive. Empty when the version holds other characters than letters, digits, '.', '+' and '_', or the fingerprint is
// shorter or no lower case hex.
std::string contentModArchiveName(const std::string &version, const std::string &fingerprint);

// A release kept in <mods>/.archive/<id>/<name>.
struct ContentModArchivedRelease
{
    std::string id;
    std::string name;
    std::string version;
    std::string fingerprintPrefix;
    std::filesystem::path folder;

    // Whether it is the release of this version and (full) fingerprint.
    bool is(const std::string &releaseVersion, const std::string &fingerprint) const;
};

// The archive's releases, by id and name; a folder whose name is no archive name is left out (and left alone).
std::vector<ContentModArchivedRelease> listContentModArchive(const std::filesystem::path &modsRoot);

// What the game adds to a publication (ContentModArchive.h). Empty, as Map Studio passes it, nothing is kept beyond
// the one .previous folder and nothing more is checked.
struct ContentModPublishHooks
{
    // Asked, before anything moves, for the older .previous folder an install, a removal or a restore pushes out:
    // true with `name` set to the archive name (contentModArchiveName) to keep it under, true with `name` empty to
    // delete it, or false with the reason to refuse the whole publication (whether a save needs it cannot be told).
    std::function<bool(const std::string &id, const std::filesystem::path &folder, std::string &name,
        std::string &errorMessage)>
        archiveName;
    // An install's staged folder after the game's reader has checked it, before anything is published: false with
    // the reason refuses the install (a restore checks that a download is the release a save names).
    std::function<bool(const std::filesystem::path &stagedFolder, std::string &errorMessage)> checkStaged;
};

// Installs a mod folder or a ZIP (by its .zip extension) into `modsRoot`:
//   1. the input holds exactly one root mod.yml, at its top or under its one folder;
//   2. its files are listed and checked: paths inside it (no absolute path, no `..`, no backslash, no two names that
//      differ only in case), no links, only Engine::ModFileExtensions (below cooked/ only the Android overlay's
//      cooked textures), within the count and size limits (the overlay counts like every other file);
//   3. they are copied (a ZIP extracted) into <mods>/.staging/<id>-<n>/;
//   4. the staged folder is read with the game's own reader (readContentModFolder for format 2: every declared file
//      present, as the game mounts them; format 1's envelope);
//   5. hooks.checkStaged, when given, has the last word;
//   6. published by renames under a journal (ContentModJournalSuffix): the older <mods>/.previous/<id> out (into the
//      archive when hooks.archiveName names it, else deleted), <mods>/<id> to <mods>/.previous/<id>, then the staged
//      folder to <mods>/<id>.
// A journal an earlier install of the same id left behind is recovered first (recoverContentModPublications).
// enabled.yml is never touched. False with the reason, and the mods folder as it was, when a step fails; when even the
// installed folder cannot be moved back, the reason says so and where it waits (the next start puts it back).
bool installContentMod(
    const std::filesystem::path &source,
    const std::filesystem::path &modsRoot,
    ContentModInstallResult &result,
    std::string &errorMessage,
    ContentModPublishStop stop = ContentModPublishStop::None,
    const ContentModPublishHooks &hooks = {});

// An install's steps 1 to 5 without its publication (a restore stages every mod of a save before it publishes any):
// `folder` is the checked copy in <mods>/.staging; `result` has the id, format, version and counts.
struct ContentModStaged
{
    std::filesystem::path folder;
    ContentModInstallResult result;
};

// Steps 1 to 5 of installContentMod. False with the reason, and nothing left in the staging folder, when one fails.
bool stageContentMod(
    const std::filesystem::path &source,
    const std::filesystem::path &modsRoot,
    ContentModStaged &staged,
    std::string &errorMessage,
    const ContentModPublishHooks &hooks = {});
// Step 6 of installContentMod for a staged mod; the staged folder is gone afterwards, published or deleted.
bool publishStagedContentMod(
    const std::filesystem::path &modsRoot,
    const ContentModStaged &staged,
    ContentModInstallResult &result,
    std::string &errorMessage,
    ContentModPublishStop stop = ContentModPublishStop::None,
    const ContentModPublishHooks &hooks = {});
// Deletes a staged mod that is not published.
void discardStagedContentMod(const std::filesystem::path &modsRoot, const ContentModStaged &staged);

// Whether two folders hold the same files with the same bytes (no link, nothing else but folders and files).
bool sameContentModFolderFiles(const std::filesystem::path &left, const std::filesystem::path &right);

// Brings the archived release <mods>/.archive/<id>/<name> back as <mods>/<id>, as an install publishes (the installed
// folder to .previous, the older .previous out under hooks.archiveName), after the game's reader has read it again
// and hooks.checkStaged, when given, has accepted the archived folder (the game: its full fingerprint).
// The release leaves the archive; an interrupted restore puts it back there. enabled.yml is not touched. False with the
// reason when there is no such release, it does not read, or a step fails.
bool restoreArchivedContentMod(
    const std::filesystem::path &modsRoot,
    const std::string &id,
    const std::string &name,
    std::string &errorMessage,
    ContentModPublishStop stop = ContentModPublishStop::None,
    const ContentModPublishHooks &hooks = {});

// Deletes every archived release `keep` refuses, each moved whole out of the archive first; empty id folders go too.
// The number deleted.
size_t pruneContentModArchive(
    const std::filesystem::path &modsRoot,
    const std::function<bool(const ContentModArchivedRelease &release)> &keep);

// What recoverContentModPublications did with one journal.
struct ContentModRecovery
{
    std::string id;
    // The interrupted step: "install", "rollback" or "remove".
    std::string operation;
    // True when the mod's folders are whole again (the step finished or undone); false when a folder could not be
    // moved back, which `message` names with where it waits. The journal stays then, and the next start tries again.
    bool recovered = false;
    // The version installed as <mods>/<id> now; empty when none is.
    std::string version;
    // The English detail, for the log.
    std::string message;
};

// Finishes or undoes every publication that a process left half done (each journal in <mods>/.staging), before the
// mods folder is read: an interrupted install puts the installed folder back (or leaves no half-installed mod), an
// interrupted rollback either finishes or swaps back, an interrupted removal leaves the mod installed with the enabled
// list it had, or removed and off. Only a removal's recovery writes enabled.yml, so the order of the mods that are on
// stays. One entry per journal found.
std::vector<ContentModRecovery> recoverContentModPublications(const std::filesystem::path &modsRoot);

// Reads files of a mod folder or ZIP without installing it (the Mods page shows a dropped ZIP's mod.yml, listing and
// pictures): each of `paths` (inside the mod, from its root mod.yml) that the input holds within `sizeLimit` bytes,
// by path. A path the input lacks is left out. False with the reason when the input cannot be read or holds no single
// root mod.yml.
bool readContentModPackageFiles(
    const std::filesystem::path &source,
    const std::vector<std::string> &paths,
    uintmax_t sizeLimit,
    std::map<std::string, std::string> &files,
    std::string &errorMessage);

// The id and version the root mod.yml of a mod folder or ZIP names, without installing it (empty when it names none).
// False with the reason when the input holds no single root mod.yml.
bool readContentModPackageIdentity(
    const std::filesystem::path &source,
    std::string &id,
    std::string &version,
    std::string &errorMessage);

// Removes an installed mod: its folder moved to <mods>/.previous/<id> (the older one there out, into the archive when
// hooks.archiveName names it), so rollbackContentMod brings it back, then off in enabled.yml. Everything runs under a
// "remove" journal in .staging written before anything changes, with the enabled list as it was: an interrupted
// removal is finished (the folder had moved) or undone (it had not; the older folder and the list as they were). The
// journal stays until every move has succeeded. False with the reason, and the mods folder as it was, when it is not
// installed, enabled.yml does not read or a step fails.
bool removeContentMod(const std::filesystem::path &modsRoot, const std::string &id, std::string &errorMessage,
    const ContentModPublishHooks &hooks = {}, ContentModPublishStop stop = ContentModPublishStop::None);

// Moves a mod that is on `offset` places in enabled.yml (-1 earlier, 1 later), within the list. False with the reason,
// and nothing written, when enabled.yml is malformed or does not list it.
bool moveNamedMod(
    const std::filesystem::path &modsRoot,
    const std::string &id,
    int offset,
    std::string &errorMessage);

// Swaps <mods>/.previous/<id> back in as <mods>/<id>, under a journal; the folder it replaces becomes the previous
// one, so a second rollback undoes the first. enabled.yml is not touched. False with the reason when there is no
// previous folder or a step fails (the reason says where a folder waits when one could not be moved back).
bool rollbackContentMod(
    const std::filesystem::path &modsRoot,
    const std::string &id,
    std::string &errorMessage,
    ContentModPublishStop stop = ContentModPublishStop::None);
}
