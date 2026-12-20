#pragma once

#include <filesystem>
#include <map>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
struct NamedModCatalog;

// What a mods folder holds that a start of the game reads: the enabled list, each installed mod's version, and the
// files of each mod that is on. The game keeps the state it started with; the Mods screen and the main menu compare
// the folder with it to tell what waits for a restart, and a game is not started or loaded while a mod that is on
// has other files than at the start (an update to the same version, a rollback, a file changed by hand).
struct ModsFolderState
{
    std::vector<std::string> enabledIds;
    // By id; a mod whose mod.yml cannot be read has an empty version.
    std::map<std::string, std::string> versions;
    // By id, for the mods in enabledIds: modFilesStamp of its folder.
    std::map<std::string, std::string> fileStamps;
    // By id, for the format 2 gameplay mods the catalogue mounted (state On, its gameplay fingerprint taken): the
    // fingerprint a save records of it (contentModGameplayFingerprint).
    std::map<std::string, std::string> fingerprints;
};

ModsFolderState modsFolderState(const NamedModCatalog &catalog);

// A digest of a mod folder's files as they lie on disk: each file's path, size and time of last change, and the bytes
// of its mod.yml; empty when the folder cannot be read. Every publication (an install, a rollback, an edit) writes or
// moves in files of other times, so it changes the stamp even under the same version. The Mods page's listing
// (listing.yml, listing/) is left out: the page reads it as it is.
std::string modFilesStamp(const std::filesystem::path &modFolder);

enum class ModChangeKind
{
    Installed,
    // Another version, or the same version with other files (while it is on).
    Updated,
    Removed,
    TurnedOn,
    TurnedOff,
    MovedUp,
    MovedDown,
};

struct ModsFolderChange
{
    std::string id;
    ModChangeKind kind = ModChangeKind::Installed;
};

// What changed between two states of a mods folder, one change a mod (its first of: installed, updated, turned on or
// off, moved among the mods that are on in both), by id, removed ones last.
std::vector<ModsFolderChange> modsFolderChanges(const ModsFolderState &start, const ModsFolderState &now);

// The mods that were on at `start` whose folder in `modsRoot` is gone or whose files changed since, whether or not
// they are on now: what a game would read in place of what this start mounted. A mounted gameplay mod is compared by
// the fingerprint saves record, taken of its folder again (its gameplay bytes: an edit of the same size under kept
// times counts, a translation does not); any other by its stamp. Empty when every one is as it was. The fingerprints
// read every gameplay byte (about 200 ms for the 53 MB example mod): the check before a game starts takes them; a
// hint shown on every menu (`byFingerprint` false) compares the stamps alone.
std::vector<std::string> changedActiveMods(const ModsFolderState &start, const std::filesystem::path &modsRoot,
    bool byFingerprint = true);
}
