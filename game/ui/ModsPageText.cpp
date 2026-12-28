#include "game/ui/ModsPageText.h"

#include "engine/Localization.h"

#include <algorithm>
#include <cstring>
#include <iterator>
#include <optional>

namespace OpenYAMM::Game
{
namespace
{
std::string argument(const ContentModProblemArgs &args, const char *pName)
{
    for (const auto &[name, value] : args)
    {
        if (name == pName)
        {
            return value;
        }
    }

    return {};
}

bool is(const std::string &code, const char *pCode)
{
    return code == pCode;
}
}

std::string contentModProblemText(
    const std::string &code,
    const ContentModProblemArgs &args,
    const ModNameLookup &nameOf,
    bool full)
{
    namespace Code = ContentModProblemCode;
    const std::string mod = nameOf(argument(args, "mod"));
    const std::string version = argument(args, "version");
    std::string text;
    std::string way;

    if (is(code, Code::PackageId))
    {
        text = Engine::tr("Its id is taken by the game itself.");
        way = Engine::tr("The author must give it another id.");
    }
    else if (is(code, Code::Api))
    {
        text = Engine::tr("It needs mod support {api}; this game has {game}.",
            {{"api", argument(args, "api")}, {"game", argument(args, "game")}});
        way = Engine::tr("Update the game, or ask the author for a release for this one.");
    }
    else if (is(code, Code::Tables))
    {
        text = Engine::tr("It changes game data this game does not take.");
        way = Engine::tr("Ask the author for a fix. The game's log file, openyamm.log, says what.");
    }
    else if (is(code, Code::Scripts))
    {
        text = Engine::tr("It needs mod scripts, which this game does not run yet.");
        way = Engine::tr("A later version of the game will play it.");
    }
    else if (is(code, Code::World))
    {
        text = Engine::tr("It needs the world {world}, which this game does not have.",
            {{"world", argument(args, "world")}});
    }
    else if (is(code, Code::RequiresMissing))
    {
        text = Engine::tr("It needs {mod} {version}, which is not installed.", {{"mod", mod}, {"version", version}});
        way = Engine::tr("Install it, turn it on and restart.");
    }
    else if (is(code, Code::RequiresOff))
    {
        text = Engine::tr("It needs {mod}, which is off.", {{"mod", mod}});
        way = Engine::tr("Turn {mod} on above it and restart.", {{"mod", mod}});
    }
    else if (is(code, Code::RequiresKind))
    {
        text = Engine::tr("It needs {mod}, which no mod can need.", {{"mod", mod}});
        way = Engine::tr("Ask the author for a fix.");
    }
    else if (is(code, Code::RequiresOrder))
    {
        text = Engine::tr("It needs {mod} above it in the list.", {{"mod", mod}});
        way = Engine::tr("Move {mod} up, or this mod down, and restart.", {{"mod", mod}});
    }
    else if (is(code, Code::RequiresCycle))
    {
        text = Engine::tr("It and {mod} need each other.", {{"mod", mod}});
        way = Engine::tr("Ask the authors for a fix.");
    }
    else if (is(code, Code::RequiresRefused))
    {
        text = Engine::tr("It needs {mod}, which is refused.", {{"mod", mod}});
        way = Engine::tr("Fix {mod} first.", {{"mod", mod}});
    }
    else if (is(code, Code::RequiresVersion))
    {
        const std::string installed = argument(args, "installed");
        text = installed.empty()
            ? Engine::tr("It needs {mod} {version} or later.", {{"mod", mod}, {"version", version}})
            : Engine::tr("It needs {mod} {version} or later; {installed} is installed.",
                  {{"mod", mod}, {"version", version}, {"installed", installed}});
        way = Engine::tr("Update {mod}.", {{"mod", mod}});
    }
    else if (is(code, Code::RequiresVersionBelow))
    {
        text = Engine::tr("It needs {mod} from {version} and below {below}; {installed} is installed.",
            {{"mod", mod}, {"version", version}, {"below", argument(args, "below")},
                {"installed", argument(args, "installed")}});
        way = Engine::tr("Install a release of {mod} below {below}, or ask the author for a release made for "
                         "{installed}.",
            {{"mod", mod}, {"below", argument(args, "below")}, {"installed", argument(args, "installed")}});
    }
    else if (is(code, Code::TooMany))
    {
        text = Engine::tr("{limit} gameplay mods are on already; a save records no more.",
            {{"limit", argument(args, "limit")}});
        way = Engine::tr("Turn another mod off and restart.");
    }
    else if (is(code, Code::LuaApi))
    {
        text = Engine::tr("Its scripts need mod Lua API {api}; this game has {game}.",
            {{"api", argument(args, "api")}, {"game", argument(args, "game")}});
        way = Engine::tr("Update the game, or ask the author for a release for this one.");
    }
    else if (is(code, Code::LuaFeature))
    {
        text = Engine::tr("Its scripts need the Lua feature {feature} at revision {revision}; this game has {game}.",
            {{"feature", argument(args, "feature")}, {"revision", argument(args, "revision")},
                {"game", argument(args, "game")}});
        way = Engine::tr("Update the game, or ask the author for a release for this one.");
    }
    else if (is(code, Code::IdClash))
    {
        text = Engine::tr("Its numbers clash with {mod}.", {{"mod", mod}});
        way = Engine::tr("Turn one of them off, or ask the author for a fix.");
    }
    else if (is(code, Code::EventClash))
    {
        text = Engine::tr("It changes the same place as {mod}.", {{"mod", mod}});
        way = Engine::tr("Turn one of them off, or ask the author for a fix.");
    }
    else if (is(code, Code::IdReserved))
    {
        text = Engine::tr("Its numbers clash with the game's own ({owner}).", {{"owner", argument(args, "owner")}});
        way = Engine::tr("Ask the author for a fix.");
    }
    else if (is(code, Code::Ids))
    {
        text = Engine::tr("Its numbers do not fit this game.");
        way = Engine::tr("Ask the author for a fix. The game's log file, openyamm.log, says what.");
    }
    else if (is(code, Code::Records))
    {
        text = Engine::tr("It changes things that belong to the game or another mod.");
        way = Engine::tr("Ask the author for a fix. The game's log file, openyamm.log, says what.");
    }
    else if (is(code, Code::TranslatesAddOn))
    {
        text = Engine::tr("It translates {mod}, which is a translation itself.", {{"mod", mod}});
    }
    else if (is(code, Code::WaitsRefused))
    {
        text = Engine::tr("It waits: {mod}, which it translates, is refused.", {{"mod", mod}});
    }
    else if (is(code, Code::WaitsOff))
    {
        text = Engine::tr("It waits: {mod}, which it translates, is off.", {{"mod", mod}});
    }
    else if (is(code, Code::WaitsMissing))
    {
        text = Engine::tr("It waits: {mod}, which it translates, is not installed.", {{"mod", mod}});
    }
    else if (is(code, Code::Manifest))
    {
        text = Engine::tr("Its files cannot be read as a mod.");
        way = Engine::tr("Install it again, or ask the author for a fix.");
    }
    else if (is(code, Code::Selection))
    {
        text = Engine::tr("The mods that are on do not play together with this game's rules.");
        way = Engine::tr("Turn mods off until they do. The game's log file, openyamm.log, says why.");
    }
    else
    {
        text = Engine::tr("It cannot be played. The game's log file, openyamm.log, says why.");
    }

    return full && !way.empty() ? text + " " + way : text;
}

std::string savedContentModStatusText(const SavedContentModCheck &check, InstalledModState installed)
{
    switch (check.status)
    {
    case SavedContentModStatus::Same:
        return Engine::trc("mod status", "on");
    case SavedContentModStatus::NotOn:
        switch (installed)
        {
        case InstalledModState::NotInstalled:
            return Engine::tr("not installed");
        case InstalledModState::Off:
            return Engine::tr("installed, off");
        case InstalledModState::OnNextStart:
            return Engine::tr("on after a restart");
        case InstalledModState::On:
        case InstalledModState::Refused:
            return Engine::tr("refused");
        }

        return {};
    case SavedContentModStatus::OtherVersion:
        return Engine::tr("you have {version}", {{"version", check.currentVersion}});
    case SavedContentModStatus::OtherFiles:
        return Engine::tr("other files under this version");
    case SavedContentModStatus::NotInSave:
        return Engine::tr("on, not in this save");
    case SavedContentModStatus::Order:
        return Engine::tr("in another order");
    }

    return {};
}

std::string contentModLoadRefusalText(const std::vector<SavedContentModCheck> &checks, const ModNameLookup &nameOf)
{
    for (const SavedContentModCheck &check : checks)
    {
        const std::string mod = nameOf(check.id);

        switch (check.status)
        {
        case SavedContentModStatus::Same:
            continue;
        case SavedContentModStatus::NotOn:
            return Engine::tr("This save needs the mod {mod} {version}, which is not on.",
                {{"mod", mod}, {"version", check.version}});
        case SavedContentModStatus::OtherVersion:
            return Engine::tr("This save needs the mod {mod} {version}; {current} is on.",
                {{"mod", mod}, {"version", check.version}, {"current", check.currentVersion}});
        case SavedContentModStatus::OtherFiles:
            return Engine::tr("This save was made with other files of the mod {mod} {version}.",
                {{"mod", mod}, {"version", check.version}});
        case SavedContentModStatus::NotInSave:
            return Engine::tr("This save was made without the mod {mod}; turn it off to load the save.",
                {{"mod", mod}});
        case SavedContentModStatus::Order:
            return Engine::tr("This save's mods were on in another order.");
        }
    }

    return {};
}

std::string contentModChangeProblemText(const ContentModSetChange::Problem &problem, const ModNameLookup &nameOf)
{
    const std::string mod = nameOf(problem.mod);

    switch (problem.kind)
    {
    case ContentModChangeProblem::OtherRelease:
        return problem.savedVersion == problem.currentVersion
            ? Engine::tr("This save was made with other files of the mod {mod} {version}.",
                {{"mod", mod}, {"version", problem.savedVersion}})
            : Engine::tr("This save needs the mod {mod} {version}; {current} is on.",
                {{"mod", mod}, {"version", problem.savedVersion}, {"current", problem.currentVersion}});
    case ContentModChangeProblem::Order:
        return Engine::tr("This save's mods were on in another order.");
    case ContentModChangeProblem::Refused:
        return Engine::tr("The game could not start {mod}. See Mods for the reason; turn it off there to go on "
            "without it.", {{"mod", mod}});
    case ContentModChangeProblem::AddForbidden:
        return Engine::tr("{mod} needs a new game: its author does not allow adding it to a save.", {{"mod", mod}});
    case ContentModChangeProblem::RemoveForbidden:
        return Engine::tr("{mod} must stay on: its author does not allow removing it from a save.", {{"mod", mod}});
    case ContentModChangeProblem::OldSave:
        return Engine::tr("This save is from an older version of the game. Turn {mod} on, load it and save once; "
            "after that it can go on without the mod.", {{"mod", mod}});
    case ContentModChangeProblem::Reserved:
        return Engine::tr("{mod} uses numbers this save keeps for {other}, which was removed from it. Turn one of "
            "the two off.", {{"mod", mod}, {"other", nameOf(problem.other)}});
    case ContentModChangeProblem::OtherReturn:
        return Engine::tr("This save keeps things of {mod} {version}, and {current} cannot take them over. Install "
            "{version}, or turn the mod off.",
            {{"mod", mod}, {"version", problem.savedVersion}, {"current", problem.currentVersion}});
    case ContentModChangeProblem::NumberUsed:
        return Engine::tr("{mod} uses quest numbers this save uses already. Turn it off.", {{"mod", mod}});
    }

    return {};
}

std::string contentModChangeNotes(
    const ContentModSetChange &change,
    const ModSaveChangeReport &report,
    const ModNameLookup &nameOf,
    const std::function<std::string(const std::string &file)> &mapName)
{
    static constexpr size_t Shown = 6;
    std::string notes;
    const auto line = [&notes](const std::string &text) { notes += text + "\n"; };
    // "Ring of the Moon, Silver Key x2 and 3 more".
    const auto list = [](const std::vector<std::string> &names)
    {
        std::string text;

        for (size_t index = 0; index < std::min(names.size(), Shown); ++index)
        {
            text += (text.empty() ? "" : ", ") + names[index];
        }

        const uint64_t more = names.size() - std::min(names.size(), Shown);
        return more == 0 ? text
                         : Engine::trn("{list} and {count} more", "{list} and {count} more", more,
                               {{"list", text}, {"count", int64_t(more)}});
    };
    const auto items = [&list](const std::vector<ModSaveChangeReport::Item> &entries)
    {
        std::vector<std::string> names;

        for (const ModSaveChangeReport::Item &item : entries)
        {
            names.push_back(Engine::localizeKnown(item.name)
                + (item.count > 1 ? " x" + std::to_string(item.count) : std::string()));
        }

        return list(names);
    };

    const auto mods = [&list, &nameOf](const std::vector<std::string> &ids)
    {
        std::vector<std::string> names;
        std::ranges::transform(ids, std::back_inserter(names), nameOf);
        return list(names);
    };

    if (!change.removed.empty())
    {
        line(Engine::tr("No longer on: {mods}.", {{"mods", mods(change.removed)}}));
    }

    if (report.movedTo)
    {
        line(Engine::tr("You are on a map of {mod}, so you continue in {map}.",
            {{"mod", nameOf(report.leftMod)}, {"map", mapName(report.movedTo->mapFileName)}}));
    }

    if (!report.storedItems.empty())
    {
        line(Engine::tr("Put away until the mod is back: {items}.", {{"items", items(report.storedItems)}}));
    }

    if (!report.changedPortraits.empty())
    {
        line(Engine::tr("New portrait or voice: {names}.", {{"names", list(report.changedPortraits)}}));
    }

    if (!report.dismissedFollowers.empty())
    {
        line(Engine::tr("These followers leave: {names}.", {{"names", list(report.dismissedFollowers)}}));
    }

    if (report.questsPutAway)
    {
        line(Engine::tr("Quests of a removed mod pause until it is back."));
    }

    if (report.beaconsCleared)
    {
        line(Engine::tr("Beacons on a removed mod's maps are lost."));
    }

    std::vector<std::string> added;
    std::ranges::copy_if(change.added, std::back_inserter(added), [&change](const std::string &id)
        { return std::ranges::find(change.returning, id) == change.returning.end(); });

    if (!added.empty())
    {
        line(Engine::tr("New to this save: {mods}.", {{"mods", mods(added)}}));
    }

    if (!change.returning.empty())
    {
        line(Engine::tr("Back, with what this save kept of them: {mods}.", {{"mods", mods(change.returning)}}));
    }

    if (!report.returningItems.empty())
    {
        line(Engine::tr("You get back: {items}.", {{"items", items(report.returningItems)}}));
    }

    if (!change.updated.empty())
    {
        line(Engine::tr("Newer versions: {mods}.", {{"mods", mods(change.updated)}}));
    }

    if (!report.resetMaps.empty())
    {
        std::vector<std::string> maps;
        std::ranges::transform(report.resetMaps, std::back_inserter(maps), mapName);
        // Every one: what the player loses is never "and 3 more".
        std::string all;

        for (const std::string &map : maps)
        {
            all += (all.empty() ? "" : ", ") + map;
        }

        line(Engine::tr("These maps start afresh, and what you left there is lost: {maps}.",
            {{"maps", all}}));
    }

    return notes;
}

ModsDialogText modInstalledText(const std::string &name, bool updated, bool enabled)
{
    if (!updated)
    {
        return {Engine::tr("{mod} is installed", {{"mod", name}}),
            enabled ? Engine::tr("It is on: the list of mods that are on names it already. It loads when the game "
                                 "starts again.")
                    : Engine::tr("It stays off until you turn it on under Installed. Turning it on needs a restart.")};
    }

    return {Engine::tr("{mod} is updated", {{"mod", name}}),
        enabled ? Engine::tr("It stays on, and the new version loads when the game starts again. Roll back on the "
                             "Installed tab brings the old one back.")
                : Engine::tr("It stays off, as it was. Turning it on needs a restart. Roll back on the Installed tab "
                             "brings the old version back.")};
}

ModReplacementKind modReplacementKind(const std::string &installedVersion, const std::string &newVersion)
{
    if (installedVersion.empty())
    {
        return ModReplacementKind::Fresh;
    }

    const std::optional<ContentModVersion> installed = parseContentModVersion(installedVersion);
    const std::optional<ContentModVersion> offered = parseContentModVersion(newVersion);

    // Versions that do not read compare as text (a format 1 mod's own scheme).
    if (installed && offered)
    {
        return *offered > *installed ? ModReplacementKind::Update
            : *offered == *installed ? ModReplacementKind::SameVersion
                                     : ModReplacementKind::Downgrade;
    }

    return newVersion == installedVersion ? ModReplacementKind::SameVersion : ModReplacementKind::Update;
}

ModInstallQuestion modInstallQuestion(const std::string &name, const std::string &installedVersion,
    const std::string &newVersion, bool listedAsEnabled, const std::vector<std::string> &affectedSaves,
    const std::vector<std::string> &needs)
{
    const ModReplacementKind kind = modReplacementKind(installedVersion, newVersion);
    ModInstallQuestion question;
    std::vector<std::string> paragraphs;

    switch (kind)
    {
    case ModReplacementKind::Fresh:
        question.ask = listedAsEnabled || !needs.empty();
        question.title = Engine::tr("Install {mod}?", {{"mod", name}});
        question.confirm = Engine::tr("Install");
        break;
    case ModReplacementKind::Update:
        question.ask = !affectedSaves.empty() || !needs.empty();
        question.title = Engine::tr("Update {mod} to {version}?", {{"mod", name}, {"version", newVersion}});
        question.confirm = Engine::tr("Update");
        break;
    case ModReplacementKind::SameVersion:
        question.ask = true;
        question.title = Engine::tr("Replace {mod} {version}?", {{"mod", name}, {"version", newVersion}});
        question.confirm = Engine::tr("Replace");
        paragraphs.push_back(Engine::tr("The installed files of {mod} {version} are replaced with these, of the same "
                                        "version.",
            {{"mod", name}, {"version", newVersion}}));
        break;
    case ModReplacementKind::Downgrade:
        question.ask = true;
        question.title = Engine::tr("Go back to {mod} {version}?", {{"mod", name}, {"version", newVersion}});
        question.confirm = Engine::tr("Install");
        paragraphs.push_back(Engine::tr("{mod} {installed} is replaced with the older {version}.",
            {{"mod", name}, {"installed", installedVersion}, {"version", newVersion}}));
        break;
    }

    if (kind != ModReplacementKind::Fresh)
    {
        paragraphs.push_back(modAffectedSavesText(name, installedVersion, affectedSaves));
    }

    if (!needs.empty())
    {
        std::string lines = Engine::tr("Some mods are missing or will not work with it:");

        for (const std::string &line : needs)
        {
            lines += "\n" + line;
        }

        paragraphs.push_back(lines);
    }

    // The state it is in afterwards, as the next start reads enabled.yml.
    if (kind == ModReplacementKind::Fresh)
    {
        paragraphs.push_back(listedAsEnabled
                ? Engine::tr("The list of mods that are on names {mod} already: it is on from the next start.",
                      {{"mod", name}})
                : Engine::tr("It stays off until you turn it on."));
    }
    else
    {
        paragraphs.push_back(listedAsEnabled
                ? Engine::tr("It stays on, and these files load when the game starts again.")
                : Engine::tr("It stays off, as it was."));
    }

    for (const std::string &paragraph : paragraphs)
    {
        question.body += (question.body.empty() ? "" : "\n") + paragraph;
    }

    return question;
}

std::string modRequiredOffText(const std::string &name)
{
    return Engine::tr("It needs {mod}, which is installed but off: turn it on as well.", {{"mod", name}});
}

std::string modInstallPreviewText(const ContentModRefusal &problem, const std::string &dependent,
    const ModNameLookup &nameOf)
{
    std::string mod;
    std::string least;
    std::string below;
    std::string installed;

    for (const auto &[key, value] : problem.args)
    {
        if (key == "mod")
        {
            mod = nameOf(value);
        }
        else if (key == "version")
        {
            least = value;
        }
        else if (key == "below")
        {
            below = value;
        }
        else if (key == "installed")
        {
            installed = value;
        }
    }

    if (!dependent.empty())
    {
        const std::string other = nameOf(dependent);
        return below.empty()
            ? Engine::tr("{other} needs {mod} {least} or later: with {version}, {other} stays off.",
                  {{"other", other}, {"mod", mod}, {"least", least}, {"version", installed}})
            : Engine::tr("{other} needs {mod} from {least} and below {below}: with {version}, {other} stays off.",
                  {{"other", other}, {"mod", mod}, {"least", least}, {"below", below}, {"version", installed}});
    }

    if (problem.code == ContentModProblemCode::RequiresMissing)
    {
        return below.empty()
            ? Engine::tr("It needs {mod} {version} or later, which is not installed: install it as well.",
                  {{"mod", mod}, {"version", least}})
            : Engine::tr("It needs {mod} from {version} and below {below}, which is not installed: install it as "
                         "well.",
                  {{"mod", mod}, {"version", least}, {"below", below}});
    }

    return below.empty()
        ? Engine::tr("It needs {mod} {version} or later; you have {installed}: install a newer one as well.",
              {{"mod", mod}, {"version", least}, {"installed", installed}})
        : Engine::tr("It needs {mod} from {version} and below {below}; you have {installed}: install a release in "
                     "that range as well.",
              {{"mod", mod}, {"version", least}, {"below", below}, {"installed", installed}});
}

std::string contentModRecoveryText(const std::string &name, bool recovered, const std::string &version)
{
    if (!recovered)
    {
        return Engine::tr("The game was closed while {mod} was being changed, and its folder could not be put right. "
                          "The game's log file, openyamm.log, says where its files wait.",
            {{"mod", name}});
    }

    return version.empty()
        ? Engine::tr("The game was closed while {mod} was being changed. It is not installed now.", {{"mod", name}})
        : Engine::tr("The game was closed while {mod} was being changed. Its folder is whole again, with version "
                     "{version}.",
              {{"mod", name}, {"version", version}});
}

std::string modAffectedSavesText(const std::string &name, const std::string &version,
    const std::vector<std::string> &saves)
{
    constexpr size_t ShownSaves = 4;

    if (saves.empty())
    {
        return Engine::tr("No save was made with {mod} {version}.", {{"mod", name}, {"version", version}});
    }

    std::string shown;

    for (size_t index = 0; index < std::min(saves.size(), ShownSaves); ++index)
    {
        shown += (index == 0 ? "" : ", ") + saves[index];
    }

    const uint64_t more = saves.size() > ShownSaves ? saves.size() - ShownSaves : 0;
    const std::string list = more == 0 ? shown
        : Engine::trn("{saves} and {count} more", "{saves} and {count} more", more,
              {{"saves", shown}, {"count", int64_t(more)}});
    return Engine::trn("{count} save was made with {mod} {version}: {saves}.",
               "{count} saves were made with {mod} {version}: {saves}.", saves.size(),
               {{"count", int64_t(saves.size())}, {"mod", name}, {"version", version}, {"saves", list}})
        + "\n"
        + Engine::tr("This version is kept for them: Restore mods on the Load screen puts it back.");
}

std::string modRestoreLineText(RestoreLineKind kind, const std::string &name, const std::string &version)
{
    switch (kind)
    {
    case RestoreLineKind::Installed:
        return Engine::tr("{mod} {version}: installed", {{"mod", name}, {"version", version}});
    case RestoreLineKind::Previous:
    case RestoreLineKind::Archive:
        return Engine::tr("{mod} {version}: kept in the mods folder", {{"mod", name}, {"version", version}});
    case RestoreLineKind::Registry:
        return Engine::tr("{mod} {version}: not kept here, downloaded from the mod registry",
            {{"mod", name}, {"version", version}});
    case RestoreLineKind::TurnedOff:
        return Engine::tr("{mod}: turned off, as the save was made without it", {{"mod", name}});
    }

    return {};
}
}
