#pragma once

#include "game/content/ContentModSelection.h"
#include "game/maps/ModSaveChange.h"

#include <functional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// The player's sentences about mods (bug B13): a refusal's code and values, and how a save's mods compare with the
// mods that are on, through Engine::tr with named placeholders. The English details stay in the log.

// Shows a mod by its name; given a mod's id, returns its name (or the id when it is not installed).
using ModNameLookup = std::function<std::string(const std::string &id)>;

// One sentence for a refused or waiting mod ("Its numbers clash with Bloodmoon Isle."); `full` adds the way out
// where there is one ("Turn one of them off, or ask the author for a fix.").
std::string contentModProblemText(
    const std::string &code,
    const ContentModProblemArgs &args,
    const ModNameLookup &nameOf,
    bool full = false);

// What a mod of the mods folder is now, as the Load screen tells it about a save's mod.
enum class InstalledModState
{
    NotInstalled,
    // Installed, not in the enabled list.
    Off,
    // On at this start.
    On,
    // In the enabled list since this start: on after a restart.
    OnNextStart,
    // In the enabled list, refused at this start.
    Refused,
};

// The short state of one of a save's mods on the Load screen ("not installed", "installed, off", "you have 0.9.2").
std::string savedContentModStatusText(const SavedContentModCheck &check, InstalledModState installed);

// Why a save cannot be loaded with the mods that are on, for the player: the first problem in a sentence, or empty
// when every check is Same.
std::string contentModLoadRefusalText(const std::vector<SavedContentModCheck> &checks, const ModNameLookup &nameOf);

// Why a save cannot go on after mods were added to or removed from the list, in a sentence or two with the way out.
std::string contentModChangeProblemText(const ContentModSetChange::Problem &problem, const ModNameLookup &nameOf);

// What becomes of a save that goes on with other mods, a line each: which mods and what happens. `mapName` names a
// map by its file.
std::string contentModChangeNotes(
    const ContentModSetChange &change,
    const ModSaveChangeReport &report,
    const ModNameLookup &nameOf,
    const std::function<std::string(const std::string &file)> &mapName);

struct ModsDialogText
{
    std::string title;
    std::string body;
};

// What the Mods page says after an install of the mod named `name`: installContentMod never changes enabled.yml, so a
// new mod is off unless the list names it already (`enabled`), and an update keeps the state the installed version
// had, on (`enabled`) or off.
ModsDialogText modInstalledText(const std::string &name, bool updated, bool enabled);

// What an install does to the installed mod of the same id.
enum class ModReplacementKind
{
    // None is installed.
    Fresh,
    // A newer version.
    Update,
    // The same version (other files or the same).
    SameVersion,
    // An older version.
    Downgrade,
};
// `installedVersion` empty: none is installed.
ModReplacementKind modReplacementKind(const std::string &installedVersion, const std::string &newVersion);

// The one question before every install of a ZIP or a download (the file picker, a ZIP in the mods folder, Update,
// the Browse tab; the console prints it): what the install replaces, the saves made with the installed version
// (`affectedSaves`, by name), what else it needs or turns off (`needs`, modInstallPreviewText lines), and the state
// the mod is in afterwards: on when enabled.yml lists it (`listedAsEnabled`), else off. `ask` is false when there is
// nothing to say: a fresh install that stays off and needs nothing, or an update no save was made with.
struct ModInstallQuestion
{
    bool ask = false;
    std::string title;
    std::string body;
    // The confirming choice ("Install", "Update", "Replace").
    std::string confirm;
};
ModInstallQuestion modInstallQuestion(const std::string &name, const std::string &installedVersion,
    const std::string &newVersion, bool listedAsEnabled, const std::vector<std::string> &affectedSaves,
    const std::vector<std::string> &needs);

// A Browse preview line for a required mod that is installed but off: "It needs Saltwatch, which is installed but
// off: turn it on as well."
std::string modRequiredOffText(const std::string &name);

// One line of Browse's preview before an install (previewModRegistryInstall), whole sentences with the range a
// `requires` entry takes ("1.2.0 or later", "from 1.2.0 and below 2.0.0"). A required mod that is missing or outside
// the range (`dependent` empty): "It needs Saltwatch 1.2.0 or later, which is not installed: install it as well." An
// installed mod, `dependent`, whose range the new version is outside: "Fishing needs Isle from 1.0.0 and below 1.1.0:
// with 1.1.0, Fishing stays off." Names come through `nameOf`.
std::string modInstallPreviewText(const ContentModRefusal &problem, const std::string &dependent,
    const ModNameLookup &nameOf);

// What the Mods page says of a publication an ended process left half done (recoverContentModPublications): the mod
// by its name, whether its folder is whole again and the version installed now (empty when none).
std::string contentModRecoveryText(const std::string &name, bool recovered, const std::string &version);

// Before an update or a removal (ContentModArchive.h): the saves made with the installed version `version` of the mod
// named `name`, by name (at most four, then how many more), and that the version is kept for them; or that no save
// was made with it.
std::string modAffectedSavesText(const std::string &name, const std::string &version,
    const std::vector<std::string> &saves);

// One line of the Load screen's restore dialog (ContentModRestorePlan): where the mod named `name` at `version`
// comes from.
enum class RestoreLineKind
{
    Installed,
    Previous,
    Archive,
    Registry,
    TurnedOff,
};
std::string modRestoreLineText(RestoreLineKind kind, const std::string &name, const std::string &version);
}
