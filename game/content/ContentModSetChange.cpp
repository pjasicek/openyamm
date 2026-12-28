#include "game/content/ContentModSetChange.h"

#include <algorithm>

namespace OpenYAMM::Game
{
namespace
{
using Problem = ContentModSetChange::Problem;

const SavedContentMod *findMod(const std::vector<SavedContentMod> &mods, const std::string &id)
{
    const auto found = std::ranges::find(mods, id, &SavedContentMod::id);
    return found != mods.end() ? &*found : nullptr;
}

// The ids of `mods` that `others` has too, in the order of `mods`.
std::vector<std::string> sharedIds(
    const std::vector<SavedContentMod> &mods,
    const std::vector<SavedContentMod> &others)
{
    std::vector<std::string> ids;

    for (const SavedContentMod &mod : mods)
    {
        if (findMod(others, mod.id) != nullptr)
        {
            ids.push_back(mod.id);
        }
    }

    return ids;
}

// Whether the mod that is on takes a number or a map of a removed one.
bool takesReserved(const ContentModManifest &mod, const SavedContentModFacts &reserved)
{
    const bool number = std::ranges::any_of(mod.idRanges, [&reserved](const ContentModIdRange &range)
        {
            return std::ranges::any_of(reserved.ranges, [&range](const ContentModIdRange &kept)
                { return kept.domain == range.domain && kept.begin <= range.end && range.begin <= kept.end; });
        });
    return number || std::ranges::any_of(mod.maps, [&reserved](const ContentModMapEntry &map)
        { return map.kind == ContentModMapKindNew && reserved.findMap(map.file) != nullptr; });
}

std::optional<Problem> listProblem(
    const std::vector<SavedContentMod> &saved,
    const std::vector<SavedContentMod> &current,
    const ContentModSetFacts &facts,
    const ContentModSetChange &change)
{
    static const std::vector<ContentModManifest> None;
    const std::vector<ContentModManifest> &mounted = facts.pMounted != nullptr ? *facts.pMounted : None;

    for (const SavedContentMod &mod : saved)
    {
        const SavedContentMod *pNow = findMod(current, mod.id);

        if (pNow != nullptr && *pNow != mod && !contentModReleaseTakesOver(mod, *pNow, mounted))
        {
            return Problem{ContentModChangeProblem::OtherRelease, mod.id, {}, mod.version, pNow->version};
        }
    }

    for (const std::string &id : change.removed)
    {
        if (std::ranges::find(facts.refused, id) != facts.refused.end())
        {
            return Problem{ContentModChangeProblem::Refused, id, {}, findMod(saved, id)->version, {}};
        }
    }

    if (const std::vector<std::string> kept = sharedIds(saved, current); kept != sharedIds(current, saved))
    {
        return Problem{ContentModChangeProblem::Order, kept.front(), {}, {}, {}};
    }

    for (const std::string &id : change.added)
    {
        const auto mod = std::ranges::find(mounted, id, &ContentModManifest::id);
        const bool returns = std::ranges::find(change.returning, id) != change.returning.end();

        // One that was in the save before may come back.
        if (mod != mounted.end() && !mod->allowAddToSave.value_or(true) && !returns)
        {
            return Problem{ContentModChangeProblem::AddForbidden, id, {}, {}, mod->versionText};
        }
    }

    return std::nullopt;
}

std::optional<Problem> recordProblem(
    const std::vector<SavedContentMod> &saved,
    const std::vector<SavedContentMod> &current,
    const ContentModSetFacts &facts,
    const ContentModSetChange &change)
{
    static const std::vector<DormantContentMod> NoDormant;
    static const std::vector<ContentModManifest> None;
    const std::vector<DormantContentMod> &dormant = facts.pDormant != nullptr ? *facts.pDormant : NoDormant;
    const std::vector<ContentModManifest> &mounted = facts.pMounted != nullptr ? *facts.pMounted : None;

    // The numbers and maps of the mods that will be out of the save, and so stay taken in it.
    std::vector<const SavedContentModFacts *> reserved;

    for (const std::string &id : change.removed)
    {
        const std::string &version = findMod(saved, id)->version;
        const SavedContentModFacts *pFacts = facts.pRecord->findFacts(id);

        if (pFacts == nullptr)
        {
            return Problem{ContentModChangeProblem::OldSave, id, {}, version, {}};
        }

        if (!pFacts->allowRemove)
        {
            return Problem{ContentModChangeProblem::RemoveForbidden, id, {}, version, {}};
        }

        reserved.push_back(pFacts);
    }

    for (const DormantContentMod &kept : dormant)
    {
        const SavedContentMod *pNow = findMod(current, kept.mod.id);

        if (pNow == nullptr)
        {
            if (std::ranges::find(change.removed, kept.mod.id) == change.removed.end())
            {
                reserved.push_back(&kept.facts);
            }

            continue;
        }

        if (std::ranges::find(change.returning, kept.mod.id) != change.returning.end() && *pNow != kept.mod
            && !contentModReleaseTakesOver(kept.mod, *pNow, mounted))
        {
            return Problem{ContentModChangeProblem::OtherReturn, kept.mod.id, {}, kept.mod.version, pNow->version};
        }
    }

    for (const ContentModManifest &mod : mounted)
    {
        for (const SavedContentModFacts *pReserved : reserved)
        {
            if (mod.id != pReserved->mod && takesReserved(mod, *pReserved))
            {
                return Problem{ContentModChangeProblem::Reserved, mod.id,
                    pReserved->name.empty() ? pReserved->mod : pReserved->name, {}, mod.versionText};
            }
        }

        const ContentModIdRange *pBits = mod.findIdRange("qbits");
        const bool isNew = std::ranges::find(change.added, mod.id) != change.added.end()
            && std::ranges::find(change.returning, mod.id) == change.returning.end();

        if (isNew && pBits != nullptr && facts.pQuestBits != nullptr
            && std::ranges::any_of(*facts.pQuestBits,
                [pBits](uint32_t bit) { return pBits->begin <= bit && bit <= pBits->end; }))
        {
            return Problem{ContentModChangeProblem::NumberUsed, mod.id, {}, {}, mod.versionText};
        }
    }

    return std::nullopt;
}
}

bool DormantContentMod::empty() const
{
    return items.empty() && looks.empty() && npcOverrides.empty() && timers.empty() && mapStates.empty();
}

bool ContentModSetChange::changesSet() const
{
    return !added.empty() || !removed.empty();
}

std::string ContentModSetChange::problemText() const
{
    if (!problem)
    {
        return {};
    }

    const std::string start = "this save cannot go on with the mods that are on: " + problem->mod;

    switch (problem->kind)
    {
    case ContentModChangeProblem::OtherRelease:
        return start + " " + problem->savedVersion + " is in the save and " + problem->currentVersion + " is on"
            + (problem->savedVersion == problem->currentVersion ? " with other files" : "");
    case ContentModChangeProblem::Order:
        return "this save cannot go on with the mods that are on: those it has are on in another order";
    case ContentModChangeProblem::Refused:
        return start + " is on, but the game refused it at this start";
    case ContentModChangeProblem::AddForbidden:
        return start + " cannot be added to a save (allow_add_to_save: false)";
    case ContentModChangeProblem::RemoveForbidden:
        return start + " cannot be removed from a save (allow_remove_from_save: false)";
    case ContentModChangeProblem::OldSave:
        return start + " is off, and this older save does not say what is the mod's: load it once with the mod on "
            "and save";
    case ContentModChangeProblem::Reserved:
        return start + " takes numbers or a map that " + problem->other + ", which was removed from it, keeps";
    case ContentModChangeProblem::OtherReturn:
        return start + " was taken out of it at " + problem->savedVersion + " and " + problem->currentVersion
            + " cannot take over what is kept of it";
    case ContentModChangeProblem::NumberUsed:
        return start + " takes quest bits the save already uses";
    }

    return start;
}

ContentModSetChange judgeContentModSetChange(
    const std::vector<SavedContentMod> &saved,
    const std::vector<SavedContentMod> &current,
    const ContentModSetFacts &facts)
{
    ContentModSetChange change;

    for (const SavedContentMod &mod : saved)
    {
        const SavedContentMod *pNow = findMod(current, mod.id);

        if (pNow == nullptr)
        {
            change.removed.push_back(mod.id);
        }
        else if (*pNow != mod)
        {
            change.updated.push_back(mod.id);
        }
    }

    for (const SavedContentMod &mod : current)
    {
        if (findMod(saved, mod.id) != nullptr)
        {
            continue;
        }

        change.added.push_back(mod.id);

        if (facts.pDormant != nullptr && std::ranges::any_of(*facts.pDormant,
                [&mod](const DormantContentMod &kept) { return kept.mod.id == mod.id; }))
        {
            change.returning.push_back(mod.id);
        }
    }

    change.problem = listProblem(saved, current, facts, change);

    if (!change.problem && facts.pRecord != nullptr)
    {
        change.problem = recordProblem(saved, current, facts, change);
    }

    return change;
}
}
