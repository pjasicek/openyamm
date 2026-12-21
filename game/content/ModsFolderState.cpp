#include "game/content/ModsFolderState.h"

#include "engine/update/Sha256.h"
#include "game/content/ContentModArchive.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/NamedMods.h"

#include <algorithm>
#include <cstdint>
#include <fstream>
#include <sstream>
#include <system_error>

namespace OpenYAMM::Game
{
ModsFolderState modsFolderState(const NamedModCatalog &catalog)
{
    ModsFolderState state;
    state.enabledIds = catalog.enabledIds;

    for (const NamedModEntry &entry : catalog.mods)
    {
        state.versions[entry.id] = entry.contentManifest ? entry.contentManifest->versionText
            : entry.manifest                             ? entry.manifest->version
                                                         : std::string();
    }

    // Only the mods that are on: a change to one that is off waits for no restart, and reading nothing costs
    // nothing when no mod is on.
    for (const std::string &id : catalog.enabledIds)
    {
        if (state.versions.contains(id))
        {
            state.fileStamps[id] = modFilesStamp(catalog.modsRoot / id);
        }

        // Taken when the catalogue mounted it: free here.
        const NamedModEntry *pEntry = catalog.find(id);

        if (pEntry != nullptr && pEntry->state == NamedModState::On && pEntry->contentManifest
            && !pEntry->contentManifest->gameplayFingerprint.empty())
        {
            state.fingerprints[id] = pEntry->contentManifest->gameplayFingerprint;
        }
    }

    return state;
}

std::string modFilesStamp(const std::filesystem::path &modFolder)
{
    std::vector<std::string> lines;
    std::error_code error;

    for (std::filesystem::recursive_directory_iterator entry(modFolder, error), end; !error && entry != end;
         entry.increment(error))
    {
        std::error_code fileError;

        if (!entry->is_regular_file(fileError))
        {
            continue;
        }

        const std::u8string relative = entry->path().lexically_relative(modFolder).generic_u8string();
        const std::string path(relative.begin(), relative.end());

        if (path == "listing.yml" || path.starts_with("listing/"))
        {
            continue;
        }

        const uintmax_t size = entry->file_size(fileError);
        // The clock's count is 128-bit on libc++ (Android), which std::to_string has no overload for.
        const int64_t time = static_cast<int64_t>(entry->last_write_time(fileError).time_since_epoch().count());
        lines.push_back(path + '\n' + std::to_string(size) + '\n' + std::to_string(time) + '\n');
    }

    if (error)
    {
        return {};
    }

    std::sort(lines.begin(), lines.end());
    Engine::Sha256 digest;

    for (const std::string &line : lines)
    {
        digest.update(line.data(), line.size());
    }

    std::ifstream manifest(modFolder / NamedModManifestFileName, std::ios::binary);
    std::ostringstream text;
    text << manifest.rdbuf();
    const std::string bytes = text.str();
    digest.update(bytes.data(), bytes.size());
    return digest.finishHex();
}

std::vector<std::string> changedActiveMods(const ModsFolderState &start, const std::filesystem::path &modsRoot,
    bool byFingerprint)
{
    std::vector<std::string> changed;

    for (const auto &[id, stamp] : start.fileStamps)
    {
        const auto mounted = start.fingerprints.find(id);

        if (byFingerprint && mounted != start.fingerprints.end())
        {
            // A folder that is gone or does not read has no fingerprint.
            std::string error;
            const std::optional<std::string> fingerprint = contentModFolderFingerprint(modsRoot / id, error);

            if (!fingerprint || *fingerprint != mounted->second)
            {
                changed.push_back(id);
            }
        }
        else if (modFilesStamp(modsRoot / id) != stamp)
        {
            // A folder that is gone reads as an empty stamp.
            changed.push_back(id);
        }
    }

    return changed;
}

std::vector<ModsFolderChange> modsFolderChanges(const ModsFolderState &start, const ModsFolderState &now)
{
    const auto listed = [](const std::vector<std::string> &ids, const std::string &id)
    { return std::find(ids.begin(), ids.end(), id) != ids.end(); };
    // The mods on in both states, installed in both, each in its state's order: a move is a change of place among
    // them, so turning a mod off or on does not move the others.
    const auto common = [&](const std::vector<std::string> &ids, const std::vector<std::string> &other)
    {
        std::vector<std::string> result;

        for (const std::string &id : ids)
        {
            if (listed(other, id) && start.versions.contains(id) && now.versions.contains(id))
            {
                result.push_back(id);
            }
        }

        return result;
    };
    const std::vector<std::string> startOrder = common(start.enabledIds, now.enabledIds);
    const std::vector<std::string> nowOrder = common(now.enabledIds, start.enabledIds);
    std::vector<ModsFolderChange> changes;

    for (const auto &[id, version] : now.versions)
    {
        const auto before = start.versions.find(id);
        const bool onBefore = listed(start.enabledIds, id);
        const bool onNow = listed(now.enabledIds, id);

        if (before == start.versions.end())
        {
            changes.push_back({id, ModChangeKind::Installed});
        }
        else if (before->second != version)
        {
            changes.push_back({id, ModChangeKind::Updated});
        }
        else if (start.fileStamps.contains(id) && now.fileStamps.contains(id)
                 && start.fileStamps.at(id) != now.fileStamps.at(id))
        {
            // The same version with other files: replaced by an install or a rollback, or changed by hand.
            changes.push_back({id, ModChangeKind::Updated});
        }
        else if (onBefore != onNow)
        {
            changes.push_back({id, onNow ? ModChangeKind::TurnedOn : ModChangeKind::TurnedOff});
        }
        else if (onNow)
        {
            const auto placeBefore = std::find(startOrder.begin(), startOrder.end(), id) - startOrder.begin();
            const auto placeNow = std::find(nowOrder.begin(), nowOrder.end(), id) - nowOrder.begin();

            if (placeNow != placeBefore)
            {
                changes.push_back({id, placeNow < placeBefore ? ModChangeKind::MovedUp : ModChangeKind::MovedDown});
            }
        }
    }

    for (const auto &[id, version] : start.versions)
    {
        if (!now.versions.contains(id))
        {
            changes.push_back({id, ModChangeKind::Removed});
        }
    }

    return changes;
}
}
