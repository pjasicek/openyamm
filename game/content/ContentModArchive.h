#pragma once

#include "game/content/ContentModInstaller.h"
#include "game/content/ContentModSelection.h"
#include "game/mods/ModRegistryClient.h"

#include <atomic>
#include <cstdint>
#include <filesystem>
#include <future>
#include <memory>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// The releases saves need (docs/NAMED_MODS.md, "Content mods", saves): a save loads only with the content mods it
// was made with, at their versions and bytes, in their order. The installer keeps one earlier folder per mod
// (.previous); every release some save still names is kept besides in <mods>/.archive/<id>/<version>-<fingerprint
// prefix>/ when an update, removal or restore pushes it out of .previous, and pruned at the next start once no save
// names it. The Load screen restores the mods a greyed save needs from there (or, when the player asks, from the mod
// registry by exact version and checksum), and the Mods page names the saves an update or removal leaves behind.

// One save that names content mods.
struct SaveContentModsEntry
{
    std::filesystem::path path;
    // Its name, or its file name when it has none.
    std::string name;
    std::vector<SavedContentMod> mods;
};

struct SaveContentModsScan
{
    // The saves that name content mods.
    std::vector<SaveContentModsEntry> saves;
    // Save files read in all.
    size_t fileCount = 0;
    // Saves that did not read (damaged, or written by a newer game): what they name is unknown.
    std::vector<std::filesystem::path> unreadable;
    // Why the folder was not read whole (it is missing or cannot be listed, a file's type cannot be told): the first
    // reason, empty when every file was listed.
    std::string listingProblem;

    // Whether every save was read: only then does a release no save names go. An incomplete scan keeps every release
    // (nothing is pruned, a release pushed out of .previous is archived).
    bool complete() const;
    // Why it is not complete, for the log; empty when it is.
    std::string incompleteReason() const;
    // Whether a save names this release (its version and full fingerprint).
    bool names(const std::string &id, const std::string &version, const std::string &fingerprint) const;
    // The saves that name the mod at this version, by name.
    std::vector<std::string> savesNaming(const std::string &id, const std::string &version) const;
};

// Every *.oysav in `savesFolder` (save slots, quicksaves and autosaves alike), read with loadSaveContentModsFromPath:
// the summary only, never the whole game state (version 236 aside). A missing folder, a listing or file type error and
// a save that does not read make the scan incomplete (SaveContentModsScan::complete).
SaveContentModsScan scanSaveContentMods(const std::filesystem::path &savesFolder);

// The fingerprint a save records of the format 2 gameplay mod in `folder` (contentModGameplayFingerprint), from the
// folder as it is, not mounted: its manifest, declared files, assets and Android overlay, as the game serves them.
// Nullopt with the reason when the folder does not read or is a translation add-on (saves name none).
std::optional<std::string> contentModFolderFingerprint(const std::filesystem::path &folder, std::string &errorMessage);

// The installer's hooks that keep a release in the archive when a save of `savesFolder` names it (the saves are read
// when a release is pushed out, and its fingerprint is taken only when a save names its version), and every release
// while the saves cannot all be read. A release that must be kept and whose fingerprint cannot be taken refuses the
// publication.
ContentModPublishHooks contentModArchiveHooks(const std::filesystem::path &savesFolder);

// What installing another release of `id` would replace, for the question every install asks (ModsPageText.h
// modInstallQuestion): the version installed now (empty when none), whether enabled.yml lists the id, and the saves
// made with the installed version, by name.
struct ContentModReplacement
{
    std::string installedVersion;
    bool listed = false;
    std::vector<std::string> affectedSaves;
};
ContentModReplacement contentModReplacement(const std::filesystem::path &modsRoot,
    const std::filesystem::path &savesFolder, const std::string &id);

// Whether `folder` holds the release a save names: its id and version, then (only then) its full fingerprint.
bool contentModFolderIsRelease(const std::filesystem::path &folder, const SavedContentMod &mod);

// Deletes the archived releases no save of the scan names; nothing when the scan is not complete. The number deleted.
size_t pruneContentModArchiveForSaves(const std::filesystem::path &modsRoot, const SaveContentModsScan &saves);

// Where a release a save needs comes from.
enum class ContentModRestoreSource
{
    // <mods>/<id> is that release already.
    Installed,
    // <mods>/.previous/<id> is: a rollback.
    Previous,
    // The archive keeps it.
    Archive,
    // Kept nowhere here: the mod registry, by its exact version, when the player asks.
    Registry,
};

struct ContentModRestoreStep
{
    SavedContentMod mod;
    ContentModRestoreSource source = ContentModRestoreSource::Registry;
    // The archive name, for Archive.
    std::string archiveName;
    // The version installed now, empty when the mod is not installed.
    std::string installedVersion;
};

// What switching the mods folder to a save's mods does.
struct ContentModRestorePlan
{
    std::string playthroughId;
    // The save's mods, in its order.
    std::vector<ContentModRestoreStep> steps;
    // Gameplay mods on now that the save was made without: switched off.
    std::vector<std::string> turnedOff;
    // enabled.yml afterwards: its entries that are no gameplay content mod (format 1 mods, translation add-ons) where
    // they are, then the save's mods in its order.
    std::vector<std::string> enabled;
    // Whether enabled differs from the list as it is (a mod switched on or off, or another order).
    bool enabledChanges = false;

    bool needsRegistry() const;
    // Whether the folder is that set already (nothing to move, enabled.yml as it is).
    bool nothingToDo() const;
};

// Plans the switch to `saved` (a save's mods), comparing each with the installed, previous and archived folders (a
// folder's full fingerprint is taken only when its version is the one the save names; an archived folder whose files
// are not the release its name stands for is no source). False with the reason when the mods folder cannot be read
// (enabled.yml malformed).
bool planContentModRestore(const std::filesystem::path &modsRoot, const std::vector<SavedContentMod> &saved,
    ContentModRestorePlan &plan, std::string &errorMessage);

// Where a restore's set journal waits while the restore runs: <mods>/.staging/<this>.
inline constexpr const char *ContentModRestoreJournalName = "restore.set";

// Carries out a plan as one switch of the whole set. First every release is made ready without publishing anything:
// a kept folder (.previous, the archive) has its full fingerprint taken again, a release kept nowhere is downloaded
// from pRegistry (only when the plan needs it: the index fetched when none is loaded) and staged with its fingerprint
// checked. Then, under a set journal (the enabled list before and after, each step), each release is published under
// the installer's own journal, and enabled.yml is written last. A failure or a cancel before enabled.yml is written
// undoes the publications done, so the mods that were on stay on as they were; an interrupted restore is finished
// (every release in place) or undone the same way by recoverContentModRestore. Every release that leaves <mods>/<id>
// stays in .previous, and in the archive while a save of `savesFolder` names it. `pCancel`, when given, is checked
// before the registry is asked, before every download and before every publication. `stopAfterPublications` (tests)
// ends the restore after that many publications as if the process had ended there. False with the reason.
bool restoreContentMods(const std::filesystem::path &modsRoot, const std::filesystem::path &savesFolder,
    const ContentModRestorePlan &plan, ModRegistryClient *pRegistry, std::string &errorMessage,
    const std::atomic<bool> *pCancel = nullptr, size_t stopAfterPublications = SIZE_MAX);

// What recoverContentModRestore did with a set journal an ended process left.
struct ContentModRestoreRecovery
{
    // Whether there was one.
    bool found = false;
    // True when the folder is a whole selection again: the restore's set (finished) or the one before it (undone).
    bool recovered = false;
    bool finished = false;
    std::string message;
};

// Finishes a restore whose releases were all in place, or undoes the publications of one that did not get that far,
// so the mods folder ends with a whole selection: the save's set and order, or the set that was on before. Run at
// start after recoverContentModPublications, and by restoreContentMods before it begins.
ContentModRestoreRecovery recoverContentModRestore(const std::filesystem::path &modsRoot);

// A restore on a worker thread (the Load screen's). It owns the registry client the restore downloads with and a
// cancel state that holds for the whole restore. Destroying it cancels the restore and waits for the worker first, so
// nothing the worker uses goes while it runs (leaving the Load screen, quitting the game).
class ContentModRestoreTask
{
public:
    ContentModRestoreTask(std::filesystem::path modsRoot, std::filesystem::path savesFolder, ContentModRestorePlan plan,
        std::unique_ptr<ModRegistryClient> pRegistry);
    ~ContentModRestoreTask();
    ContentModRestoreTask(const ContentModRestoreTask &) = delete;
    ContentModRestoreTask &operator=(const ContentModRestoreTask &) = delete;

    // Asks the worker to stop: no download or publication starts after it, and what was published is undone.
    void cancel();
    bool cancelRequested() const;
    // Whether it downloads from the mod registry.
    bool downloads() const;
    // The download in progress (stage Downloading), or Idle.
    ModRegistryClient::InstallStatus downloadStatus() const;
    // Whether the worker has ended; then succeeded() and error() hold.
    bool finished() const;
    bool succeeded();
    const std::string &error() const;

private:
    std::filesystem::path m_modsRoot;
    std::filesystem::path m_savesFolder;
    ContentModRestorePlan m_plan;
    std::unique_ptr<ModRegistryClient> m_pRegistry;
    std::atomic<bool> m_cancel = false;
    std::string m_error;
    std::optional<bool> m_succeeded;
    // Last: destroyed first (after the destructor has waited for it).
    std::future<bool> m_running;
};
}
