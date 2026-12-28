#pragma once

#include "game/content/ContentModSelection.h"
#include "game/events/ScriptedEventTimer.h"
#include "game/party/InventoryItem.h"

#include <cstdint>
#include <optional>
#include <string>
#include <unordered_set>
#include <vector>

namespace OpenYAMM::Game
{
// A save that goes on with other content mods than it was made with (docs/plans/MOD_ADD_REMOVE_SAVES.md): some were
// added, some are gone. This file judges the difference; game/maps/ModSaveChange.h changes the save. Neither is
// reached by a save whose mods are the ones that are on.

// What a save keeps of a mod that was removed from it, until the mod is on again.
struct DormantContentMod
{
    struct Item
    {
        InventoryItem item;
        // Character::statsMemberId of who had it (0: nobody's own) and their name.
        uint64_t ownerId = 0;
        std::string ownerName;
        std::string itemName;
    };

    // A member whose face (portrait and doll) or voice was the mod's, and the shipped one they got instead: an entry
    // for each, as another mod may own the other.
    struct Look
    {
        bool voice = false;
        uint64_t memberId = 0;
        std::string memberName;
        uint32_t characterDataId = 0;
        uint32_t portraitPictureId = 0;
        std::string portraitTextureName;
        // AdventurersInnMember::portraitPictureId, for a member at the inn.
        uint32_t innPictureId = 0;
        int32_t voiceId = -1;
        uint32_t substituteCharacterDataId = 0;
        int32_t substituteVoiceId = -1;
    };

    enum class NpcOverrideKind : uint8_t
    {
        Topic,
        House,
        Greeting,
        Item,
        News,
    };

    // What the mod's scripts changed about an NPC, or about an NPC of the mod.
    struct NpcOverride
    {
        NpcOverrideKind kind = NpcOverrideKind::Topic;
        uint32_t npcId = 0;
        // Topic: its place in the NPC's list.
        uint32_t slot = 0;
        uint32_t value = 0;
    };

    // The mod's timers on a map that is not its own, by the key of the map's state.
    struct MapTimers
    {
        std::string mapKey;
        std::vector<ScriptedEventTimerState> timers;
    };

    // A mod's map_state_revisions entry above 1 for one of the kept maps, when they were put away.
    struct MapRevision
    {
        std::string file;
        std::string mod;
        uint32_t revision = 1;
    };

    // The release that was taken out.
    SavedContentMod mod;
    SavedContentModFacts facts;
    std::vector<Item> items;
    std::vector<Look> looks;
    std::vector<NpcOverride> npcOverrides;
    std::vector<MapTimers> timers;
    // The saved states of its own maps, as SaveSections::encodeMapStates wrote them, and the save version that did.
    uint32_t mapStatesVersion = 0;
    std::vector<uint8_t> mapStates;
    std::vector<MapRevision> mapRevisions;

    // Whether nothing but the reservation of its numbers is left.
    bool empty() const;
};

enum class ContentModChangeProblem
{
    // A mod both sides have is at a release that does not take the save over, or its files changed.
    OtherRelease,
    // The mods both sides have are on in another order.
    Order,
    // On in the list, but this start could not play it.
    Refused,
    // Its author does not let it be added to, or removed from, a save.
    AddForbidden,
    RemoveForbidden,
    // The save is from before the records a removal needs.
    OldSave,
    // It takes a number or a map name that a removed mod keeps (`other`).
    Reserved,
    // It comes back as a release that cannot take over what the save kept of it.
    OtherReturn,
    // The save already uses one of its numbers.
    NumberUsed,
};

struct ContentModSetChange
{
    struct Problem
    {
        ContentModChangeProblem kind = ContentModChangeProblem::OtherRelease;
        std::string mod;
        std::string other;
        std::string savedVersion;
        std::string currentVersion;
    };

    // On now and not in the save; `returning` are those of them the save remembers.
    std::vector<std::string> added;
    std::vector<std::string> returning;
    // In the save and not on.
    std::vector<std::string> removed;
    // On at a newer release that takes the save over.
    std::vector<std::string> updated;
    std::optional<Problem> problem;

    // Whether the mods differ by more than their releases.
    bool changesSet() const;
    // The problem for the log, in English; empty without one.
    std::string problemText() const;
};

// What the difference needs to know besides the two lists.
struct ContentModSetFacts
{
    // The manifests of the mods that are on.
    const std::vector<ContentModManifest> *pMounted = nullptr;
    // The ids of mods the enabled list names and this start refused.
    std::vector<std::string> refused;
    // What the save remembers, when the whole save was read; without it only what the lists say is judged (the Load
    // screen's rows).
    const ContentModSaveRecord *pRecord = nullptr;
    const std::vector<DormantContentMod> *pDormant = nullptr;
    // The quest bits the save has set.
    const std::unordered_set<uint32_t> *pQuestBits = nullptr;
};

ContentModSetChange judgeContentModSetChange(
    const std::vector<SavedContentMod> &saved,
    const std::vector<SavedContentMod> &current,
    const ContentModSetFacts &facts);
}
