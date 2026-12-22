#include "game/content/ContentModArchive.h"

#include "engine/ModFileRules.h"
#include "game/content/NamedMods.h"
#include "game/maps/SaveGame.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <chrono>
#include <fstream>
#include <iostream>
#include <iterator>
#include <set>
#include <sstream>
#include <system_error>

namespace OpenYAMM::Game
{
namespace
{
std::string pathText(const std::filesystem::path &path)
{
    const std::u8string text = path.generic_u8string();
    return std::string(text.begin(), text.end());
}

std::optional<std::vector<uint8_t>> readFileBytes(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);

    if (!file)
    {
        return std::nullopt;
    }

    std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());

    if (file.bad())
    {
        return std::nullopt;
    }

    return bytes;
}

std::optional<std::string> readFileText(const std::filesystem::path &path)
{
    const std::optional<std::vector<uint8_t>> bytes = readFileBytes(path);
    return bytes ? std::optional<std::string>(std::string(bytes->begin(), bytes->end())) : std::nullopt;
}

bool writeTextAtomically(const std::filesystem::path &path, const std::string &text, std::string &errorMessage)
{
    std::filesystem::path temporary = path;
    temporary += ".tmp";
    std::error_code error;
    std::filesystem::create_directories(path.parent_path(), error);

    {
        std::ofstream file(temporary, std::ios::binary | std::ios::trunc);

        if (!file || !(file << text) || !file.flush())
        {
            errorMessage = "could not write " + pathText(temporary);
            return false;
        }
    }

    std::filesystem::rename(temporary, path, error);

    if (error)
    {
        errorMessage = "could not replace " + pathText(path) + ": " + error.message();
        std::filesystem::remove(temporary, error);
        return false;
    }

    return true;
}

// mod.yml's id and version, or empty.
void readIdentity(const std::filesystem::path &folder, std::string &id, std::string &version)
{
    id.clear();
    version.clear();
    const std::optional<std::vector<uint8_t>> bytes = readFileBytes(folder / NamedModManifestFileName);

    if (!bytes)
    {
        return;
    }

    try
    {
        const YAML::Node root = YAML::Load(std::string(bytes->begin(), bytes->end()));

        if (root.IsMap())
        {
            id = root["id"] && root["id"].IsScalar() ? root["id"].Scalar() : std::string();
            version = root["version"] && root["version"].IsScalar() ? root["version"].Scalar() : std::string();
        }
    }
    catch (const std::exception &)
    {
    }
}

// Whether a folder's mod.yml makes it a mod no save names: format 1, or a translation add-on.
bool namedByNoSave(const std::filesystem::path &folder)
{
    const std::optional<std::string> text = readFileText(folder / NamedModManifestFileName);
    std::string error;
    const std::optional<uint32_t> format = text ? readModManifestFormat(*text, error) : std::nullopt;

    if (!format)
    {
        return false;
    }

    if (*format != ContentModManifestFormat)
    {
        return true;
    }

    try
    {
        const YAML::Node root = YAML::Load(*text);
        return root.IsMap() && root["translation_for"] && root["translation_for"].IsScalar()
            && !root["translation_for"].Scalar().empty();
    }
    catch (const std::exception &)
    {
        return false;
    }
}

bool isGameplayContentMod(const NamedModEntry &entry)
{
    return entry.format == ContentModManifestFormat
        && !(entry.contentManifest && entry.contentManifest->isTranslationAddOn());
}

std::optional<std::vector<std::string>> readEnabledList(const std::filesystem::path &modsRoot, std::string &error)
{
    const std::filesystem::path path = modsRoot / EnabledModListFileName;
    std::error_code statusError;

    if (!std::filesystem::exists(path, statusError))
    {
        return std::vector<std::string>();
    }

    const std::optional<std::string> text = readFileText(path);

    if (!text)
    {
        error = pathText(path) + " cannot be read";
        return std::nullopt;
    }

    return parseEnabledModList(*text, error);
}

const char *restoreSourceName(ContentModRestoreSource source)
{
    switch (source)
    {
    case ContentModRestoreSource::Installed:
        return "installed";
    case ContentModRestoreSource::Previous:
        return "previous";
    case ContentModRestoreSource::Archive:
        return "archive";
    case ContentModRestoreSource::Registry:
        return "registry";
    }

    return "installed";
}

// A restore's set journal (ContentModRestoreJournalName): the enabled list before and after, and each step with the
// staged folder of a download.
struct RestoreJournal
{
    std::vector<std::string> before;
    std::vector<std::string> after;

    struct Step
    {
        SavedContentMod mod;
        ContentModRestoreSource source = ContentModRestoreSource::Installed;
        // A download's staged folder, by its name in the staging folder; empty when none.
        std::string staged;
    };

    std::vector<Step> steps;
};

std::filesystem::path restoreJournalPath(const std::filesystem::path &modsRoot)
{
    return modsRoot / ContentModStagingFolder / ContentModRestoreJournalName;
}

bool writeRestoreJournal(const std::filesystem::path &modsRoot, const RestoreJournal &journal,
    std::string &errorMessage)
{
    YAML::Emitter out;
    out << YAML::BeginMap << YAML::Key << "format" << YAML::Value << 1;
    out << YAML::Key << "before" << YAML::Value << YAML::Flow << journal.before;
    out << YAML::Key << "after" << YAML::Value << YAML::Flow << journal.after;
    out << YAML::Key << "steps" << YAML::Value << YAML::BeginSeq;

    for (const RestoreJournal::Step &step : journal.steps)
    {
        out << YAML::Flow << YAML::BeginMap << YAML::Key << "id" << YAML::Value << step.mod.id << YAML::Key
            << "version" << YAML::Value << YAML::DoubleQuoted << step.mod.version << YAML::Key << "fingerprint"
            << YAML::Value << step.mod.fingerprint << YAML::Key << "source" << YAML::Value
            << restoreSourceName(step.source) << YAML::Key << "staged" << YAML::Value << YAML::DoubleQuoted
            << step.staged << YAML::EndMap;
    }

    out << YAML::EndSeq << YAML::EndMap;
    return writeTextAtomically(restoreJournalPath(modsRoot),
        "# A restore of the mods a save needs that has not finished; the game finishes or undoes it at its next "
        "start.\n" + std::string(out.c_str()) + "\n",
        errorMessage);
}

std::optional<RestoreJournal> readRestoreJournal(const std::filesystem::path &modsRoot)
{
    const std::optional<std::string> text = readFileText(restoreJournalPath(modsRoot));

    if (!text)
    {
        return std::nullopt;
    }

    try
    {
        const YAML::Node root = YAML::Load(*text);

        if (!root.IsMap() || root["format"].as<int>(0) != 1)
        {
            return std::nullopt;
        }

        RestoreJournal journal;
        const auto ids = [](const YAML::Node &list, std::vector<std::string> &out)
        {
            for (const YAML::Node &id : list)
            {
                if (!id.IsScalar() || !isValidNamedModId(id.Scalar()))
                {
                    return false;
                }

                out.push_back(id.Scalar());
            }

            return true;
        };

        if (!ids(root["before"], journal.before) || !ids(root["after"], journal.after))
        {
            return std::nullopt;
        }

        for (const YAML::Node &node : root["steps"])
        {
            RestoreJournal::Step step;
            step.mod.id = node["id"].as<std::string>("");
            step.mod.version = node["version"].as<std::string>("");
            step.mod.fingerprint = node["fingerprint"].as<std::string>("");
            step.staged = node["staged"].as<std::string>("");
            const std::string source = node["source"].as<std::string>("");
            bool known = false;

            for (const ContentModRestoreSource candidate : {ContentModRestoreSource::Installed,
                     ContentModRestoreSource::Previous, ContentModRestoreSource::Archive,
                     ContentModRestoreSource::Registry})
            {
                if (source == restoreSourceName(candidate))
                {
                    step.source = candidate;
                    known = true;
                }
            }

            if (!known || !isValidNamedModId(step.mod.id)
                || (!step.staged.empty()
                    && (!isContainedModPath(step.staged) || step.staged.find('/') != std::string::npos)))
            {
                return std::nullopt;
            }

            journal.steps.push_back(std::move(step));
        }

        return journal;
    }
    catch (const std::exception &)
    {
        return std::nullopt;
    }
}

void removeRestoreJournal(const std::filesystem::path &modsRoot)
{
    std::error_code error;
    std::filesystem::remove(restoreJournalPath(modsRoot), error);
    const std::filesystem::path staging = modsRoot / ContentModStagingFolder;

    if (std::filesystem::is_directory(staging, error) && std::filesystem::is_empty(staging, error))
    {
        std::filesystem::remove(staging, error);
    }
}

// Finishes a restore whose releases are all in place (enabled.yml written as the save's), or undoes the publications
// it made (`undo`: always undone), so the selection is whole. The staged downloads that did not go in are deleted. The
// journal goes once the folder is whole.
ContentModRestoreRecovery settleRestore(const std::filesystem::path &modsRoot, const RestoreJournal &journal, bool undo)
{
    ContentModRestoreRecovery recovery;
    recovery.found = true;
    recovery.recovered = true;
    std::string problem;
    const bool allInPlace = !undo
        && std::all_of(journal.steps.begin(), journal.steps.end(), [&modsRoot](const RestoreJournal::Step &step)
            { return contentModFolderIsRelease(modsRoot / step.mod.id, step.mod); });

    if (allInPlace)
    {
        if (setEnabledModList(modsRoot, journal.after, problem))
        {
            recovery.finished = true;
            recovery.message = "every release the save needs was in place; its mods are on in its order";
        }
        else
        {
            recovery.recovered = false;
            recovery.message = "every release the save needs is in place, but enabled.yml could not be written: "
                + problem;
        }
    }
    else
    {
        // Each release this restore put in place of one that was on goes back; the release that was on waits in
        // .previous, where the publication put it. enabled.yml was not written, so it lists the mods that were on.
        recovery.message = "the restore did not finish; the mods that were on are as they were";

        for (auto step = journal.steps.rbegin(); step != journal.steps.rend(); ++step)
        {
            const std::string &id = step->mod.id;
            const bool wasOn = std::find(journal.before.begin(), journal.before.end(), id) != journal.before.end();
            std::error_code error;

            if (step->source == ContentModRestoreSource::Installed || !wasOn
                || !std::filesystem::is_directory(modsRoot / ContentModPreviousFolder / id, error)
                || !contentModFolderIsRelease(modsRoot / id, step->mod))
            {
                continue;
            }

            if (!rollbackContentMod(modsRoot, id, problem))
            {
                recovery.recovered = false;
                recovery.message = "the restore did not finish, and " + id + " could not be put back as it was ("
                    + problem + ")";
            }
        }
    }

    for (const RestoreJournal::Step &step : journal.steps)
    {
        if (!step.staged.empty())
        {
            std::error_code error;
            std::filesystem::remove_all(modsRoot / ContentModStagingFolder / step.staged, error);
        }
    }

    if (recovery.recovered)
    {
        removeRestoreJournal(modsRoot);
    }

    return recovery;
}

// The hooks of a restore's publication of `mod`: the archive's, and the folder checked for the save's release.
ContentModPublishHooks restoreHooks(const std::filesystem::path &savesFolder, const SavedContentMod &mod)
{
    ContentModPublishHooks hooks = contentModArchiveHooks(savesFolder);
    hooks.checkStaged = [mod](const std::filesystem::path &folder, std::string &error)
    {
        const std::optional<std::string> fingerprint = contentModFolderFingerprint(folder, error);

        if (fingerprint && *fingerprint == mod.fingerprint)
        {
            return true;
        }

        error = fingerprint ? mod.id + " " + mod.version + " there is not the release the save was made with (its "
                              "files differ)"
                            : mod.id + " " + mod.version + " has no fingerprint: " + error;
        return false;
    };
    return hooks;
}
}

bool SaveContentModsScan::complete() const
{
    return listingProblem.empty() && unreadable.empty();
}

std::string SaveContentModsScan::incompleteReason() const
{
    if (!listingProblem.empty())
    {
        return listingProblem;
    }

    return unreadable.empty() ? std::string() : pathText(unreadable.front()) + " does not read";
}

bool SaveContentModsScan::names(const std::string &id, const std::string &version,
    const std::string &fingerprint) const
{
    return std::any_of(saves.begin(), saves.end(), [&](const SaveContentModsEntry &save)
    {
        return std::any_of(save.mods.begin(), save.mods.end(), [&](const SavedContentMod &mod)
        { return mod.id == id && mod.version == version && mod.fingerprint == fingerprint; });
    });
}

std::vector<std::string> SaveContentModsScan::savesNaming(const std::string &id, const std::string &version) const
{
    std::vector<std::string> names;

    for (const SaveContentModsEntry &save : saves)
    {
        if (std::any_of(save.mods.begin(), save.mods.end(),
                [&](const SavedContentMod &mod) { return mod.id == id && mod.version == version; }))
        {
            names.push_back(save.name);
        }
    }

    std::sort(names.begin(), names.end(),
        [](const std::string &left, const std::string &right) { return compareSaveNamesNaturally(left, right) < 0; });
    return names;
}

SaveContentModsScan scanSaveContentMods(const std::filesystem::path &savesFolder)
{
    SaveContentModsScan scan;
    std::error_code error;

    if (!std::filesystem::is_directory(savesFolder, error))
    {
        scan.listingProblem = pathText(savesFolder) + (error ? " cannot be read: " + error.message()
                                                             : std::string(" is no folder of saves"));
        return scan;
    }

    for (std::filesystem::directory_iterator entry(savesFolder, error), end; !error && entry != end;
         entry.increment(error))
    {
        std::string extension = pathText(entry->path().extension());
        std::transform(extension.begin(), extension.end(), extension.begin(),
            [](unsigned char character) { return char(std::tolower(character)); });

        if (extension != ".oysav")
        {
            continue;
        }

        std::error_code typeError;
        const bool regular = entry->is_regular_file(typeError);

        if (typeError)
        {
            scan.listingProblem = scan.listingProblem.empty()
                ? "the type of " + pathText(entry->path()) + " cannot be told: " + typeError.message()
                : scan.listingProblem;
            continue;
        }

        if (!regular)
        {
            continue;
        }

        ++scan.fileCount;
        std::string loadError;
        std::optional<SaveContentModsSummary> summary = loadSaveContentModsFromPath(entry->path(), loadError);

        if (!summary)
        {
            scan.unreadable.push_back(entry->path());
            continue;
        }

        if (!summary->contentMods.empty())
        {
            SaveContentModsEntry save;
            save.path = entry->path();
            save.name = !summary->saveName.empty() ? summary->saveName : pathText(entry->path().stem());
            save.mods = std::move(summary->contentMods);
            scan.saves.push_back(std::move(save));
        }
    }

    if (error)
    {
        scan.listingProblem = "the saves folder " + pathText(savesFolder) + " was not listed whole: "
            + error.message();
    }

    return scan;
}

std::optional<std::string> contentModFolderFingerprint(const std::filesystem::path &folder, std::string &errorMessage)
{
    const std::optional<std::vector<uint8_t>> manifestBytes = readFileBytes(folder / NamedModManifestFileName);

    if (!manifestBytes)
    {
        errorMessage = "it has no mod.yml";
        return std::nullopt;
    }

    const std::string manifestText(manifestBytes->begin(), manifestBytes->end());
    std::string id;
    std::string version;
    readIdentity(folder, id, version);
    const std::optional<ContentModManifest> manifest = readContentModFolder(folder, manifestText, id, errorMessage);

    if (!manifest)
    {
        return std::nullopt;
    }

    if (manifest->isTranslationAddOn())
    {
        errorMessage = "a translation add-on is no part of a save";
        return std::nullopt;
    }

    // The files the game serves for it (contentModServedFiles, the inventory NamedModCatalog::privateRoots mounts): its
    // named files, then every file of the folders served whole (its assets and its Android overlay).
    const ContentModServedFiles inventory = contentModServedFiles(*manifest);
    std::vector<std::string> served = inventory.files;
    std::set<std::string> keys;

    for (const std::string &file : served)
    {
        keys.insert(contentModPathKey(file));
    }

    for (const std::string &directory : inventory.directories)
    {
        std::error_code error;
        std::vector<std::string> found;

        for (std::filesystem::recursive_directory_iterator entry(folder / directory, error), end;
             !error && entry != end; entry.increment(error))
        {
            std::error_code typeError;

            if (entry->is_regular_file(typeError))
            {
                found.push_back(pathText(entry->path().lexically_relative(folder)));
            }
        }

        std::sort(found.begin(), found.end());

        for (const std::string &file : found)
        {
            if (keys.insert(contentModPathKey(file)).second)
            {
                served.push_back(file);
            }
        }
    }

    const std::optional<std::string> fingerprint = contentModGameplayFingerprint(manifestText, served,
        [&folder](const std::string &file) { return readFileBytes(folder / std::filesystem::u8path(file)); });

    if (!fingerprint)
    {
        errorMessage = "a file of it cannot be read";
    }

    return fingerprint;
}

ContentModReplacement contentModReplacement(const std::filesystem::path &modsRoot,
    const std::filesystem::path &savesFolder, const std::string &id)
{
    ContentModReplacement replacement;

    if (!isValidNamedModId(id))
    {
        return replacement;
    }

    std::string folderId;
    readIdentity(modsRoot / id, folderId, replacement.installedVersion);
    replacement.installedVersion = folderId == id ? replacement.installedVersion : std::string();
    std::string error;
    const std::optional<std::vector<std::string>> enabled = readEnabledList(modsRoot, error);
    replacement.listed = enabled && std::find(enabled->begin(), enabled->end(), id) != enabled->end();

    if (!replacement.installedVersion.empty())
    {
        replacement.affectedSaves = scanSaveContentMods(savesFolder).savesNaming(id, replacement.installedVersion);
    }

    return replacement;
}

bool contentModFolderIsRelease(const std::filesystem::path &folder, const SavedContentMod &mod)
{
    std::string id;
    std::string version;
    readIdentity(folder, id, version);

    if (id != mod.id || version != mod.version)
    {
        return false;
    }

    std::string error;
    const std::optional<std::string> fingerprint = contentModFolderFingerprint(folder, error);

    if (!fingerprint)
    {
        std::cerr << "Mods: " << pathText(folder) << " has no fingerprint: " << error << '\n';
    }

    return fingerprint && *fingerprint == mod.fingerprint;
}

ContentModPublishHooks contentModArchiveHooks(const std::filesystem::path &savesFolder)
{
    ContentModPublishHooks hooks;
    hooks.archiveName = [savesFolder](const std::string &id, const std::filesystem::path &folder, std::string &name,
                            std::string &errorMessage)
    {
        name.clear();
        std::string folderId;
        std::string version;
        readIdentity(folder, folderId, version);

        // No release a save can name: another mod's folder, no version, format 1, a translation add-on.
        if (folderId != id || version.empty() || namedByNoSave(folder))
        {
            return true;
        }

        const SaveContentModsScan saves = scanSaveContentMods(savesFolder);
        const bool complete = saves.complete();

        if (complete && saves.savesNaming(id, version).empty())
        {
            return true;
        }

        std::string error;
        const std::optional<std::string> fingerprint = contentModFolderFingerprint(folder, error);

        if (!fingerprint)
        {
            // A save may need it and it cannot be told which release it is: nothing is published.
            errorMessage = "the earlier " + id + " " + version + ", kept for a rollback, cannot be read (" + error
                + "), and " + (complete ? "a save names that version" : "the saves cannot all be read ("
                + saves.incompleteReason() + ")") + "; nothing was changed";
            return false;
        }

        if (complete && !saves.names(id, version, *fingerprint))
        {
            return true;
        }

        name = contentModArchiveName(version, *fingerprint);

        if (name.empty())
        {
            errorMessage = "the earlier " + id + " " + version + " has no archive name; nothing was changed";
            return false;
        }

        std::cout << "Mods: " << id << " " << version << " is kept in " << ContentModArchiveFolder
                  << (complete ? " for the saves made with it\n"
                               : " while the saves cannot all be read (" + saves.incompleteReason() + ")\n");
        return true;
    };
    return hooks;
}

size_t pruneContentModArchiveForSaves(const std::filesystem::path &modsRoot, const SaveContentModsScan &saves)
{
    if (!saves.complete())
    {
        std::cerr << "Mods: the archive of releases for older saves is not pruned: " << saves.incompleteReason()
                  << '\n';
        return 0;
    }

    return pruneContentModArchive(modsRoot, [&saves](const ContentModArchivedRelease &release)
    {
        return std::any_of(saves.saves.begin(), saves.saves.end(), [&release](const SaveContentModsEntry &save)
        {
            return std::any_of(save.mods.begin(), save.mods.end(), [&release](const SavedContentMod &mod)
            { return mod.id == release.id && release.is(mod.version, mod.fingerprint); });
        });
    });
}

bool ContentModRestorePlan::needsRegistry() const
{
    return std::any_of(steps.begin(), steps.end(),
        [](const ContentModRestoreStep &step) { return step.source == ContentModRestoreSource::Registry; });
}

bool ContentModRestorePlan::nothingToDo() const
{
    return !enabledChanges && std::all_of(steps.begin(), steps.end(),
        [](const ContentModRestoreStep &step) { return step.source == ContentModRestoreSource::Installed; });
}

bool planContentModRestore(const std::filesystem::path &modsRoot, const std::vector<SavedContentMod> &saved,
    ContentModRestorePlan &plan, std::string &errorMessage)
{
    plan = ContentModRestorePlan();
    const NamedModCatalog catalog = readNamedModCatalog(modsRoot);

    if (!catalog.enabledListError.empty())
    {
        errorMessage = catalog.enabledListError;
        return false;
    }

    const std::vector<ContentModArchivedRelease> archived = listContentModArchive(modsRoot);
    std::set<std::string> savedIds;

    for (const SavedContentMod &mod : saved)
    {
        savedIds.insert(mod.id);
        ContentModRestoreStep step;
        step.mod = mod;
        const std::filesystem::path installed = modsRoot / mod.id;
        std::string id;
        readIdentity(installed, id, step.installedVersion);
        step.installedVersion = id == mod.id ? step.installedVersion : std::string();

        if (contentModFolderIsRelease(installed, mod))
        {
            step.source = ContentModRestoreSource::Installed;
        }
        else if (contentModFolderIsRelease(modsRoot / ContentModPreviousFolder / mod.id, mod))
        {
            step.source = ContentModRestoreSource::Previous;
        }
        else
        {
            // The archive's name keeps a prefix of the fingerprint: the folder's own files decide.
            for (const ContentModArchivedRelease &release : archived)
            {
                if (release.id == mod.id && release.is(mod.version, mod.fingerprint)
                    && contentModFolderIsRelease(release.folder, mod))
                {
                    step.source = ContentModRestoreSource::Archive;
                    step.archiveName = release.name;
                    break;
                }

                if (release.id == mod.id && release.is(mod.version, mod.fingerprint))
                {
                    std::cerr << "Mods: the archived " << mod.id << " " << release.name << " is not the release "
                              << "its name stands for (its files differ); it is not restored\n";
                }
            }
        }

        plan.steps.push_back(std::move(step));
    }

    // The enabled list: what is no gameplay content mod stays where it is, the save's mods follow in its order.
    for (const std::string &id : catalog.enabledIds)
    {
        const auto entry = std::find_if(catalog.mods.begin(), catalog.mods.end(),
            [&id](const NamedModEntry &mod) { return mod.id == id; });
        const bool gameplay = savedIds.contains(id) || (entry != catalog.mods.end() && isGameplayContentMod(*entry));

        // An entry whose mod is not installed is left out: it was named missing at every start.
        if (!gameplay && entry != catalog.mods.end())
        {
            plan.enabled.push_back(id);
        }
        else if (gameplay && !savedIds.contains(id))
        {
            plan.turnedOff.push_back(id);
        }
    }

    for (const SavedContentMod &mod : saved)
    {
        plan.enabled.push_back(mod.id);
    }

    plan.enabledChanges = plan.enabled != catalog.enabledIds;
    return true;
}

bool restoreContentMods(const std::filesystem::path &modsRoot, const std::filesystem::path &savesFolder,
    const ContentModRestorePlan &plan, ModRegistryClient *pRegistry, std::string &errorMessage,
    const std::atomic<bool> *pCancel, size_t stopAfterPublications)
{
    const std::atomic<bool> notCancelled = false;
    const std::atomic<bool> &cancel = pCancel != nullptr ? *pCancel : notCancelled;

    // A restore an ended process left is put right first.
    if (const ContentModRestoreRecovery earlier = recoverContentModRestore(modsRoot); earlier.found
        && !earlier.recovered)
    {
        errorMessage = "an earlier restore did not finish: " + earlier.message;
        return false;
    }

    if (cancel)
    {
        errorMessage = "cancelled";
        return false;
    }

    if (plan.needsRegistry())
    {
        if (pRegistry == nullptr || !pRegistry->hasNetwork())
        {
            errorMessage = "a release is kept nowhere here and this game cannot download it";
            return false;
        }

        if (pRegistry->list().pIndex == nullptr && !pRegistry->refreshNow(errorMessage))
        {
            errorMessage = cancel ? std::string("cancelled")
                                  : "the mod registry's list could not be fetched: " + errorMessage;
            return false;
        }
    }

    RestoreJournal journal;
    const std::optional<std::vector<std::string>> before = readEnabledList(modsRoot, errorMessage);

    if (!before)
    {
        return false;
    }

    journal.before = *before;
    journal.after = plan.enabled;

    for (const ContentModRestoreStep &step : plan.steps)
    {
        journal.steps.push_back({step.mod, step.source, {}});
    }

    if (!writeRestoreJournal(modsRoot, journal, errorMessage))
    {
        return false;
    }

    // 1. Every release made ready, nothing published: the kept folders checked again, the downloads staged.
    std::vector<ContentModStaged> staged(plan.steps.size());
    const auto abandon = [&](const std::string &reason)
    {
        errorMessage = reason;

        for (const ContentModStaged &one : staged)
        {
            discardStagedContentMod(modsRoot, one);
        }

        removeRestoreJournal(modsRoot);
        return false;
    };

    for (size_t index = 0; index < plan.steps.size(); ++index)
    {
        const ContentModRestoreStep &step = plan.steps[index];
        const SavedContentMod &mod = step.mod;
        const std::string release = mod.id + " " + mod.version;

        if (cancel)
        {
            return abandon("cancelled");
        }

        if (step.source == ContentModRestoreSource::Previous
            && !contentModFolderIsRelease(modsRoot / ContentModPreviousFolder / mod.id, mod))
        {
            return abandon("the " + release + " kept for a rollback is not the release the save was made with");
        }

        if (step.source == ContentModRestoreSource::Archive
            && !contentModFolderIsRelease(modsRoot / ContentModArchiveFolder / mod.id / step.archiveName, mod))
        {
            return abandon("the archived " + release + " is not the release the save was made with (its files "
                           "differ)");
        }

        if (step.source != ContentModRestoreSource::Registry)
        {
            continue;
        }

        const std::filesystem::path zip = modsRoot / ContentModStagingFolder / ("restore-" + mod.id + ".zip");
        ModRegistryClient::InstallStatus status;

        if (!pRegistry->downloadNow(mod.id, mod.version, zip, status, cancel))
        {
            std::error_code error;
            std::filesystem::remove(zip, error);
            return abandon(cancel ? std::string("cancelled")
                                  : release + " was not downloaded from the mod registry: " + status.error);
        }

        std::string error;
        const bool ready = stageContentMod(zip, modsRoot, staged[index], error, restoreHooks(savesFolder, mod));
        std::error_code removeError;
        std::filesystem::remove(zip, removeError);

        if (!ready)
        {
            return abandon(release + " from the mod registry was not installed: " + error);
        }

        journal.steps[index].staged = pathText(staged[index].folder.filename());

        if (!writeRestoreJournal(modsRoot, journal, errorMessage))
        {
            return abandon(errorMessage);
        }
    }

    // Only the selected playthrough can rotate these slots when it resumes after the switch.
    std::vector<SavedContentMod> target;
    for (const ContentModRestoreStep &step : plan.steps)
    {
        target.push_back(step.mod);
    }
    for (int index = 0; index <= MaxQuickSaveSlotCount; ++index)
    {
        const auto slot = index == 0 ? autosavePath(plan.playthroughId) : quickSavePath(plan.playthroughId, index);
        if (cancel)
        {
            return abandon("cancelled");
        }
        if (slot.parent_path() != "saves")
        {
            return abandon("invalid playthrough id");
        }
        const auto path = savesFolder / slot.filename();
        std::error_code ec;
        if (!std::filesystem::exists(path, ec) && !ec)
        {
            continue;
        }
        std::string problem;
        if (!protectRotatingSave(path, target, problem))
        {
            return abandon(problem);
        }
        if (index > 0)
        {
            break; // The newest surviving quicksave, even if the player deleted slot one.
        }
    }

    // 2. Published one by one, each under the installer's journal; a failure or a cancel undoes the ones done.
    const auto undo = [&](const std::string &reason)
    {
        errorMessage = reason;
        const ContentModRestoreRecovery undone = settleRestore(modsRoot, journal, true);

        for (const ContentModStaged &one : staged)
        {
            discardStagedContentMod(modsRoot, one);
        }

        errorMessage += undone.recovered ? "; the mods that were on are as they were"
                                         : "; " + undone.message + ": the game's next start tries again";
        return false;
    };
    size_t published = 0;

    for (size_t index = 0; index < plan.steps.size(); ++index)
    {
        const ContentModRestoreStep &step = plan.steps[index];
        const std::string release = step.mod.id + " " + step.mod.version;

        if (step.source == ContentModRestoreSource::Installed)
        {
            continue;
        }

        if (published == stopAfterPublications)
        {
            errorMessage = "stopped as if the process had ended";
            return false;
        }

        if (cancel)
        {
            return undo("cancelled");
        }

        std::string error;
        bool done = false;

        switch (step.source)
        {
        case ContentModRestoreSource::Previous:
            done = rollbackContentMod(modsRoot, step.mod.id, error);
            break;
        case ContentModRestoreSource::Archive:
            done = restoreArchivedContentMod(modsRoot, step.mod.id, step.archiveName, error,
                ContentModPublishStop::None, restoreHooks(savesFolder, step.mod));
            break;
        case ContentModRestoreSource::Registry:
        {
            ContentModInstallResult result;
            done = publishStagedContentMod(modsRoot, staged[index], result, error, ContentModPublishStop::None,
                contentModArchiveHooks(savesFolder));
            staged[index] = ContentModStaged();
            break;
        }
        case ContentModRestoreSource::Installed:
            break;
        }

        if (!done)
        {
            return undo(release + " was not put back: " + error);
        }

        ++published;
    }

    if (published == stopAfterPublications && published > 0)
    {
        errorMessage = "stopped as if the process had ended";
        return false;
    }

    if (cancel)
    {
        return undo("cancelled");
    }

    std::string error;

    if (!setEnabledModList(modsRoot, plan.enabled, error))
    {
        return undo("enabled.yml was not written: " + error);
    }

    removeRestoreJournal(modsRoot);
    std::cout << "Mods: restored the mods a save needs:";

    for (const ContentModRestoreStep &step : plan.steps)
    {
        std::cout << ' ' << step.mod.id << ' ' << step.mod.version;
    }

    std::cout << '\n';
    return true;
}

ContentModRestoreRecovery recoverContentModRestore(const std::filesystem::path &modsRoot)
{
    std::error_code error;

    if (!std::filesystem::exists(restoreJournalPath(modsRoot), error))
    {
        return {};
    }

    const std::optional<RestoreJournal> journal = readRestoreJournal(modsRoot);

    if (!journal)
    {
        ContentModRestoreRecovery recovery;
        recovery.found = true;
        recovery.message = pathText(restoreJournalPath(modsRoot)) + " does not read: the mods folder needs a look by "
            "hand";
        return recovery;
    }

    return settleRestore(modsRoot, *journal, false);
}

ContentModRestoreTask::ContentModRestoreTask(std::filesystem::path modsRoot, std::filesystem::path savesFolder,
    ContentModRestorePlan plan, std::unique_ptr<ModRegistryClient> pRegistry)
    : m_modsRoot(std::move(modsRoot))
    , m_savesFolder(std::move(savesFolder))
    , m_plan(std::move(plan))
    , m_pRegistry(std::move(pRegistry))
{
    m_running = std::async(std::launch::async, [this]()
        { return restoreContentMods(m_modsRoot, m_savesFolder, m_plan, m_pRegistry.get(), m_error, &m_cancel); });
}

ContentModRestoreTask::~ContentModRestoreTask()
{
    cancel();

    if (m_running.valid())
    {
        m_running.wait();
    }
}

void ContentModRestoreTask::cancel()
{
    m_cancel = true;

    if (m_pRegistry != nullptr)
    {
        m_pRegistry->stop();
    }
}

bool ContentModRestoreTask::cancelRequested() const
{
    return m_cancel;
}

bool ContentModRestoreTask::downloads() const
{
    return m_pRegistry != nullptr;
}

ModRegistryClient::InstallStatus ContentModRestoreTask::downloadStatus() const
{
    return m_pRegistry != nullptr ? m_pRegistry->installStatus() : ModRegistryClient::InstallStatus{};
}

bool ContentModRestoreTask::finished() const
{
    return m_succeeded.has_value()
        || (m_running.valid() && m_running.wait_for(std::chrono::seconds(0)) == std::future_status::ready);
}

bool ContentModRestoreTask::succeeded()
{
    if (!m_succeeded && finished())
    {
        m_succeeded = m_running.get();
    }

    return m_succeeded.value_or(false);
}

const std::string &ContentModRestoreTask::error() const
{
    return m_error;
}
}
