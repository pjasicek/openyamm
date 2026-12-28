#include "game/maps/ModSaveChange.h"

#include "game/SpriteObjectDefs.h"
#include "game/rules/ItemRules.h"
#include "game/maps/SaveSections.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/tables/CharacterDollTable.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MapStats.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <iostream>
#include <map>
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
// Between a map's key and its instance (GameSession::mapStateKey).
constexpr char InstanceSeparator = '#';
// An identity no map has (computeOutdoorMapLayoutIdentity gives a hash): the state starts afresh when its map is next
// entered, which keeps the explored map and, where it can, the kills (judgeSavedMapStateOnEntry).
constexpr uint64_t ResetIdentity = 1;

using EquipmentPlace =
    std::pair<uint32_t CharacterEquipment::*, EquippedItemRuntimeState CharacterEquipmentRuntimeState::*>;
constexpr std::array<EquipmentPlace, 16> EquipmentPlaces = {{
    {&CharacterEquipment::offHand, &CharacterEquipmentRuntimeState::offHand},
    {&CharacterEquipment::mainHand, &CharacterEquipmentRuntimeState::mainHand},
    {&CharacterEquipment::bow, &CharacterEquipmentRuntimeState::bow},
    {&CharacterEquipment::armor, &CharacterEquipmentRuntimeState::armor},
    {&CharacterEquipment::helm, &CharacterEquipmentRuntimeState::helm},
    {&CharacterEquipment::belt, &CharacterEquipmentRuntimeState::belt},
    {&CharacterEquipment::cloak, &CharacterEquipmentRuntimeState::cloak},
    {&CharacterEquipment::gauntlets, &CharacterEquipmentRuntimeState::gauntlets},
    {&CharacterEquipment::boots, &CharacterEquipmentRuntimeState::boots},
    {&CharacterEquipment::amulet, &CharacterEquipmentRuntimeState::amulet},
    {&CharacterEquipment::ring1, &CharacterEquipmentRuntimeState::ring1},
    {&CharacterEquipment::ring2, &CharacterEquipmentRuntimeState::ring2},
    {&CharacterEquipment::ring3, &CharacterEquipmentRuntimeState::ring3},
    {&CharacterEquipment::ring4, &CharacterEquipmentRuntimeState::ring4},
    {&CharacterEquipment::ring5, &CharacterEquipmentRuntimeState::ring5},
    {&CharacterEquipment::ring6, &CharacterEquipmentRuntimeState::ring6},
}};

std::string lowerCopy(std::string text)
{
    std::ranges::transform(text, text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

std::string mapOfKey(const std::string &key)
{
    return key.substr(0, key.find(InstanceSeparator));
}

InventoryItem wornItem(uint32_t itemId, const EquippedItemRuntimeState &state)
{
    InventoryItem item;
    item.objectDescriptionId = itemId;
    item.identified = state.identified;
    item.broken = state.broken;
    item.stolen = state.stolen;
    item.hardened = state.hardened;
    item.standardEnchantId = state.standardEnchantId;
    item.standardEnchantPower = state.standardEnchantPower;
    item.specialEnchantId = state.specialEnchantId;
    item.artifactId = state.artifactId;
    item.rarity = state.rarity;
    item.currentCharges = state.currentCharges;
    item.maxCharges = state.maxCharges;
    item.temporaryBonusRemainingSeconds = state.temporaryBonusRemainingSeconds;
    item.rulesetFields = state.rulesetFields;
    item.workshopModId = state.workshopModId;
    return item;
}

// Every item the party has. `take(item, owner)` says whether the item leaves its place (owner: null for the party's
// own); a save read only is given a function that takes nothing.
template<typename Take>
void visitPartyItems(GameSaveData &save, Take take)
{
    const auto visitItems = [&take](std::vector<InventoryItem> &items, const Character *pOwner)
    {
        std::erase_if(items, [&take, pOwner](const InventoryItem &item)
            { return item.objectDescriptionId != 0 && take(item, pOwner); });
    };
    const auto visitCharacter = [&take, &visitItems](Character &member)
    {
        for (const auto &[pItem, pState] : EquipmentPlaces)
        {
            uint32_t &itemId = member.equipment.*pItem;
            EquippedItemRuntimeState &state = member.equipmentRuntime.*pState;

            if (itemId != 0 && take(wornItem(itemId, state), &member))
            {
                itemId = 0;
                state = {};
            }
        }

        visitItems(member.inventory, &member);

        for (auto &[bag, items] : member.rulesetState.storedBags)
        {
            visitItems(items, &member);
        }

        for (InventoryItem &implant : member.implants)
        {
            if (implant.objectDescriptionId != 0 && take(implant, &member))
            {
                implant = {};
                implant.objectDescriptionId = 0;
            }
        }
    };

    for (Character &member : save.party.members)
    {
        visitCharacter(member);
    }

    for (AdventurersInnMember &member : save.party.adventurersInnMembers)
    {
        visitCharacter(member.character);
    }

    for (std::vector<InventoryItem> &pouch : save.party.pouches)
    {
        visitItems(pouch, nullptr);
    }

    visitItems(save.party.campaign.questPouch, nullptr);
    visitItems(save.party.campaign.sharedPouch, nullptr);
    visitItems(save.party.waitingGivenItems, nullptr);

    if (save.heldInventoryItemActive && save.heldInventoryItem.objectDescriptionId != 0
        && take(save.heldInventoryItem, nullptr))
    {
        save.heldInventoryItemActive = false;
        save.heldInventoryItem = {};
    }
}

class SaveChanger
{
public:
    SaveChanger(GameSaveData &save, const ContentModSetChange &change, const ModSaveChangeContext &context)
        : m_save(save)
        , m_change(change)
        , m_context(context)
    {
    }

    ModSaveChangeReport run()
    {
        // The state the party left behind when it changed between indoors and outdoors: nothing reads it again.
        if (m_save.currentSceneKind == SceneKind::Outdoor)
        {
            m_save.hasIndoorSceneState = false;
            m_save.indoorScene = {};
        }
        else
        {
            m_save.hasOutdoorRuntimeState = false;
            m_save.outdoorWorld = {};
            m_save.outdoorParty = {};
        }

        // m_removed points to the entries: none may move while the change runs.
        m_save.dormantMods.reserve(m_save.dormantMods.size() + m_change.removed.size());

        for (const std::string &id : m_change.removed)
        {
            m_removed.push_back(&dormantRecord(id));
        }

        for (DormantContentMod &kept : m_save.dormantMods)
        {
            if (std::ranges::find(m_context.pCurrent->mods, kept.mod.id, &SavedContentMod::id)
                == m_context.pCurrent->mods.end())
            {
                m_absent.push_back(&kept);
            }
        }

        if (!m_removed.empty())
        {
            leaveRemovedMap();
            putMapStatesAway();
            putPartyItemsAway();
            replacePortraits();
            clearReferences();
        }

        // Before what returns does: its maps' states are whole, and its timers join states that are judged already.
        judgeMapStates();

        for (DormantContentMod &kept : m_save.dormantMods)
        {
            if (std::ranges::find(m_change.returning, kept.mod.id) != m_change.returning.end())
            {
                bringBack(kept);
            }
        }

        // Once every map is back: a mod's timers may run on another mod's map.
        for (DormantContentMod &kept : m_save.dormantMods)
        {
            if (std::ranges::find(m_absent, &kept) == m_absent.end())
            {
                bringTimersBack(kept);
            }
        }

        finishRecord();
        return std::move(m_report);
    }

private:
    // The entry of a removed mod: a new one, or the one that still held items that found no room.
    DormantContentMod &dormantRecord(const std::string &id)
    {
        auto kept = std::ranges::find_if(m_save.dormantMods,
            [&id](const DormantContentMod &entry) { return entry.mod.id == id; });

        if (kept == m_save.dormantMods.end())
        {
            kept = m_save.dormantMods.insert(m_save.dormantMods.end(), DormantContentMod{});
        }

        kept->mod = *std::ranges::find(m_save.contentMods.mods, id, &SavedContentMod::id);
        kept->facts = *m_save.contentMods.findFacts(id);
        return *kept;
    }

    // The mod that is off and has the number in this save.
    DormantContentMod *ownerOf(std::string_view domain, uint32_t id) const
    {
        for (DormantContentMod *pMod : m_absent)
        {
            if (pMod->facts.owns(domain, id))
            {
                return pMod;
            }
        }

        return nullptr;
    }

    // An item belongs to the mod that defines it, or whose book (MAW's sealed books) or map (its dimension maps) it
    // names.
    DormantContentMod *ownerOfItem(const InventoryItem &item) const
    {
        if (DormantContentMod *pMod = ownerOf("items", item.objectDescriptionId))
        {
            return pMod;
        }

        if (m_save.ruleset.isStandard())
        {
            return nullptr;
        }

        DormantContentMod *pMod = ownerOf("items", item.rulesetFields.craftState);
        return pMod != nullptr ? pMod : ownerOf("maps", item.rulesetFields.dimensionMapId);
    }

    DormantContentMod *ownerOfMap(const std::string &map) const
    {
        for (DormantContentMod *pMod : m_absent)
        {
            if (pMod->facts.findMap(map) != nullptr)
            {
                return pMod;
            }
        }

        return nullptr;
    }

    bool ownedMap(const std::string &map) const
    {
        return ownerOfMap(map) != nullptr;
    }

    static void count(std::vector<ModSaveChangeReport::Item> &items, const std::string &name, uint32_t quantity)
    {
        const auto listed = std::ranges::find(items, name, &ModSaveChangeReport::Item::name);

        if (listed != items.end())
        {
            listed->count += quantity;
        }
        else
        {
            items.push_back({name, quantity});
        }
    }

    void putAway(DormantContentMod &mod, const InventoryItem &item, const Character *pOwner)
    {
        const auto name = mod.facts.itemNames.find(item.objectDescriptionId);
        const ItemDefinition *pItem = m_context.pItems->get(item.objectDescriptionId);
        DormantContentMod::Item kept;
        kept.item = item;
        kept.ownerId = pOwner != nullptr ? pOwner->statsMemberId : 0;
        kept.ownerName = pOwner != nullptr ? pOwner->name : std::string();
        kept.itemName = name != mod.facts.itemNames.end() ? name->second
            : pItem != nullptr                            ? pItem->name
                                                          : "item " + std::to_string(item.objectDescriptionId);
        count(m_report.storedItems, kept.itemName, std::max(1u, item.quantity));
        mod.items.push_back(std::move(kept));
    }

    void leaveRemovedMap()
    {
        DormantContentMod *pMod = ownerOfMap(m_save.mapFileName);

        if (pMod == nullptr)
        {
            return;
        }

        const SavedContentModFacts::Map &map = *pMod->facts.findMap(m_save.mapFileName);
        const std::string key = (map.canonicalId.empty() ? m_save.mapFileName : map.canonicalId)
            + (m_save.mapInstanceId.empty() ? std::string() : InstanceSeparator + m_save.mapInstanceId);

        if (m_save.currentSceneKind == SceneKind::Outdoor && m_save.hasOutdoorRuntimeState)
        {
            m_save.outdoorWorldStates[key] = std::move(m_save.outdoorWorld);
        }
        else if (m_save.currentSceneKind == SceneKind::Indoor && m_save.hasIndoorSceneState)
        {
            m_save.indoorSceneStates[key] = std::move(m_save.indoorScene);
        }

        m_save.hasOutdoorRuntimeState = false;
        m_save.outdoorWorld = {};
        m_save.outdoorParty = {};
        m_save.hasIndoorSceneState = false;
        m_save.indoorScene = {};
        m_save.cameraAnglesValid = false;
        m_save.mapInstanceId.clear();
        const ModSaveReturnPlace place = m_context.returnPlace(map.worldId, m_save);
        m_save.mapFileName = place.mapFileName;
        m_save.currentSceneKind =
            lowerCopy(place.mapFileName).ends_with(".blv") ? SceneKind::Indoor : SceneKind::Outdoor;
        m_report.leftMod = pMod->mod.id;
        m_report.movedTo = place;
    }

    // An item in a chest of a map that goes away, unless it is a removed mod's own.
    bool comesAlong(const InventoryItem &item) const
    {
        return item.objectDescriptionId != 0 && ownerOfItem(item) == nullptr
            && m_context.pItems->get(item.objectDescriptionId) != nullptr;
    }

    // What the party dropped on a map that goes away: to the party, or put away with its own mod. Whether it leaves
    // the map.
    bool takeDrop(const InventoryItem &item)
    {
        if (item.objectDescriptionId == 0)
        {
            return false;
        }

        if (DormantContentMod *pMod = ownerOfItem(item))
        {
            putAway(*pMod, item, nullptr);
            return true;
        }

        if (m_context.pItems->get(item.objectDescriptionId) == nullptr)
        {
            return false;
        }

        m_save.party.waitingGivenItems.push_back(item);
        return true;
    }

    template<typename View>
    void takeQuestItems(std::optional<View> &view)
    {
        if (!view)
        {
            return;
        }

        const auto take = [this](std::vector<GameplayChestItemState> &items)
        {
            std::erase_if(items, [this](const GameplayChestItemState &entry)
                {
                    if (entry.isGold || !comesAlong(entry.item)
                        || !ItemRules::questItem(*m_context.pItems->get(entry.item.objectDescriptionId)))
                    {
                        return false;
                    }

                    m_save.party.waitingGivenItems.push_back(entry.item);
                    return true;
                });
        };
        take(view->items);

        if constexpr (requires { view->hiddenItems; })
        {
            take(view->hiddenItems);
        }
    }

    // The party's own things on a map that is put away: what it dropped there, and the game's quest items still in
    // chests and on the dead.
    void takeBelongings(OutdoorWorldRuntime::Snapshot &state)
    {
        std::erase_if(state.worldItems, [this](const OutdoorWorldRuntime::WorldItemState &item)
            {
                return (item.attributes & SpriteAttrDroppedByPlayer) != 0 && !item.isGold && !item.isExpired
                    && takeDrop(item.item);
            });
        takeQuestItems(state);
    }

    void takeBelongings(IndoorSceneRuntime::Snapshot &state)
    {
        if (state.mapDeltaData)
        {
            for (MapDeltaSpriteObject &object : state.mapDeltaData->spriteObjects)
            {
                if ((object.attributes & SpriteAttrDroppedByPlayer) != 0 && takeDrop(groundItem(object)))
                {
                    object.attributes |= SpriteAttrRemoved;
                }
            }
        }

        takeQuestItems(state.worldRuntime);
    }

    template<typename World>
    void takeQuestItems(World &world)
    {
        for (auto *pViews : {&world.materializedChestViews})
        {
            std::ranges::for_each(*pViews, [this](auto &view) { takeQuestItems(view); });
        }

        for (auto *pViews : {&world.mapActorCorpseViews, &world.mapActorRevealedLoot})
        {
            std::ranges::for_each(*pViews, [this](auto &view) { takeQuestItems(view); });
        }
    }

    // The item a floor object holds; none for a taken one, a missile or a loot bag.
    static InventoryItem groundItem(const MapDeltaSpriteObject &object)
    {
        InventoryItem item;

        if (object.semanticLootContainer || (object.attributes & (SpriteAttrRemoved | SpriteAttrMissile)) != 0)
        {
            return item;
        }

        if (object.heldItem)
        {
            return *object.heldItem;
        }

        item.objectDescriptionId = spriteObjectContainedItemId(object.rawContainingItem);
        return item;
    }

    void putMapStatesAway()
    {
        for (DormantContentMod *pMod : m_removed)
        {
            GameSaveData states;
            const auto move = [this, pMod](auto &from, auto &to)
            {
                for (auto state = from.begin(); state != from.end();)
                {
                    if (pMod->facts.findMap(mapOfKey(state->first)) == nullptr)
                    {
                        ++state;
                        continue;
                    }

                    takeBelongings(state->second);
                    putTimersAway(state->first, state->second.timers, true, pMod);

                    // Its rebuild was still to come (judge).
                    if (state->second.modRevision != savedRevision(pMod->facts.findMap(mapOfKey(state->first))->file))
                    {
                        state->second.mapLayoutIdentity = ResetIdentity;
                    }

                    to.insert(from.extract(state++));
                }
            };
            move(m_save.outdoorWorldStates, states.outdoorWorldStates);
            move(m_save.indoorSceneStates, states.indoorSceneStates);
            pMod->mapStates.clear();
            pMod->mapStatesVersion = 0;
            pMod->mapRevisions.clear();

            for (const SavedContentModFacts &facts : m_save.contentMods.facts)
            {
                for (const auto &[file, revision] : facts.mapStateRevisions)
                {
                    if (revision > 1 && pMod->facts.findMap(file) != nullptr)
                    {
                        pMod->mapRevisions.push_back({file, facts.mod, revision});
                    }
                }
            }

            if (!states.outdoorWorldStates.empty() || !states.indoorSceneStates.empty())
            {
                pMod->mapStates = SaveSections::encodeMapStates(states);
                pMod->mapStatesVersion = SaveSections::saveVersion();
            }
        }
    }

    void putPartyItemsAway()
    {
        visitPartyItems(m_save, [this](const InventoryItem &item, const Character *pOwner)
            {
                DormantContentMod *pMod = ownerOfItem(item);

                if (pMod != nullptr)
                {
                    putAway(*pMod, item, pOwner);
                }

                return pMod != nullptr;
            });
    }

    // A shipped portrait of the same race and sex, one a new character may have first; else of the same race, else any
    // a new character may have.
    const CharacterDollEntry *substituteFor(const Character &member) const
    {
        const CharacterDollEntry *pBest = nullptr;
        int bestScore = 0;

        for (const auto &[id, entry] : m_context.pPortraits->characters())
        {
            const bool modded = ownerOf("characters", id) != nullptr
                || std::ranges::any_of(*m_context.pMounted, [id](const ContentModManifest &mod)
                    {
                        const ContentModIdRange *pRange = mod.findIdRange("characters");
                        return pRange != nullptr && pRange->begin <= id && id <= pRange->end;
                    });
            const bool sameRace = entry.raceId >= 0 && uint32_t(entry.raceId) == member.raceId;
            const int score = (sameRace ? 4 : 0) + (entry.defaultSex == member.sexId ? 2 : 0)
                + (entry.availableAtStart ? 1 : 0);

            // The lowest number of the best kind, so the same member gets the same face each time.
            if (!modded && (sameRace || entry.availableAtStart)
                && (pBest == nullptr || score > bestScore || (score == bestScore && id < pBest->id)))
            {
                pBest = &entry;
                bestScore = score;
            }
        }

        return pBest;
    }

    static DormantContentMod::Look lookOf(const Character &member, const uint32_t *pInnPicture)
    {
        DormantContentMod::Look look;
        look.memberId = member.statsMemberId;
        look.memberName = member.name;
        look.characterDataId = member.characterDataId;
        look.portraitPictureId = member.portraitPictureId;
        look.portraitTextureName = member.portraitTextureName;
        look.innPictureId = pInnPicture != nullptr ? *pInnPicture : 0;
        look.voiceId = member.voiceId;
        return look;
    }

    void replacePortrait(Character &member, uint32_t *pInnPicture)
    {
        const uint32_t dollId = member.characterDataId != 0 ? member.characterDataId : member.portraitPictureId + 1;
        DormantContentMod *pFace = ownerOf("characters", dollId);
        DormantContentMod *pVoice = member.voiceId > 0 ? ownerOf("voices", uint32_t(member.voiceId)) : nullptr;
        DormantContentMod::Look face = lookOf(member, pInnPicture);
        DormantContentMod::Look voice = face;
        const CharacterDollEntry *pEntry =
            pFace != nullptr ? substituteFor(member) : m_context.pPortraits->getCharacter(dollId);

        if (pFace != nullptr && pEntry != nullptr)
        {
            member.characterDataId = pEntry->id;
            member.portraitPictureId = pEntry->id - 1;
            member.portraitTextureName = characterPortraitTextureName(*pEntry);

            if (pInnPicture != nullptr)
            {
                *pInnPicture = pEntry->npcPictureId != 0 ? pEntry->npcPictureId : member.portraitPictureId;
            }

            face.substituteCharacterDataId = member.characterDataId;
            pFace->looks.push_back(std::move(face));
        }

        if (pVoice != nullptr)
        {
            member.voiceId = pEntry != nullptr ? int32_t(pEntry->defaultVoiceId) : -1;
            voice.voice = true;
            voice.substituteVoiceId = member.voiceId;
            pVoice->looks.push_back(std::move(voice));
        }

        if (pFace != nullptr || pVoice != nullptr)
        {
            m_report.changedPortraits.push_back(member.name);
        }
    }

    void replacePortraits()
    {
        for (Character &member : m_save.party.members)
        {
            replacePortrait(member, nullptr);
        }

        for (AdventurersInnMember &member : m_save.party.adventurersInnMembers)
        {
            replacePortrait(member.character, &member.portraitPictureId);
        }
    }

    void clearMemberReferences(Character &member)
    {
        for (std::optional<LloydBeacon> &beacon : member.lloydsBeacons)
        {
            if (beacon && ownedMap(beacon->mapName))
            {
                beacon.reset();
                m_report.beaconsCleared = true;
            }
        }

        for (QuickItemSlot &slot : member.quickItemSlots)
        {
            if (ownerOf("items", slot.itemId) != nullptr)
            {
                slot = {};
            }
        }

        for (ActionBarSlot &slot : member.actionBar)
        {
            if (slot.kind == ActionBarSlotKind::Item && ownerOf("items", slot.item.itemId) != nullptr)
            {
                slot = {};
            }
        }
    }

    // Moves an NPC's changes that are a removed mod's, or name a removed mod's record, out of `overrides`.
    template<typename Overrides>
    void takeOverrides(
        Overrides &overrides,
        DormantContentMod::NpcOverrideKind kind,
        const char *pKeyDomain,
        const char *pValueDomain,
        bool keep)
    {
        std::erase_if(overrides, [&](const auto &entry)
            {
                DormantContentMod *pMod = pKeyDomain != nullptr ? ownerOf(pKeyDomain, entry.first) : nullptr;
                pMod = pMod != nullptr ? pMod : ownerOf(pValueDomain, entry.second);

                if (pMod != nullptr && keep)
                {
                    pMod->npcOverrides.push_back({kind, entry.first, 0, entry.second});
                }

                return pMod != nullptr;
            });
    }

    template<typename State>
    void takeNpcOverrides(State &state, bool keep)
    {
        using Kind = DormantContentMod::NpcOverrideKind;

        for (auto &[npcId, topics] : state.npcTopicOverrides)
        {
            std::erase_if(topics, [&](const auto &entry)
                {
                    DormantContentMod *pMod = ownerOf("npcs", npcId);
                    pMod = pMod != nullptr ? pMod : ownerOf("npc_topics", entry.second);

                    if (pMod != nullptr && keep)
                    {
                        pMod->npcOverrides.push_back({Kind::Topic, npcId, entry.first, entry.second});
                    }

                    return pMod != nullptr;
                });
        }

        std::erase_if(state.npcTopicOverrides, [](const auto &entry) { return entry.second.empty(); });
        takeOverrides(state.npcHouseOverrides, Kind::House, "npcs", "houses", keep);
        takeOverrides(state.npcGreetingOverrides, Kind::Greeting, "npcs", "npc_greetings", keep);
        takeOverrides(state.npcItemOverrides, Kind::Item, "npcs", "items", keep);
        takeOverrides(state.npcGroupNews, Kind::News, nullptr, "npc_texts", keep);
    }

    void clearReferences()
    {
        Party::Snapshot &party = m_save.party;

        for (Character &member : party.members)
        {
            clearMemberReferences(member);
        }

        for (AdventurersInnMember &member : party.adventurersInnMembers)
        {
            clearMemberReferences(member.character);
        }

        std::erase_if(party.hiredNpcFollowers, [this](const HiredNpcFollower &follower)
            {
                if (ownerOf("npcs", follower.npcId) == nullptr)
                {
                    return false;
                }

                m_report.dismissedFollowers.push_back(follower.name);
                m_save.party.campaign.unavailableNpcIds.erase(follower.npcId);
                return true;
            });

        if (ownedMap(party.lastOutdoorMapFileName))
        {
            party.lastOutdoorMapFileName.clear();
        }

        if (party.campaign.lastTemple && ownedMap(party.campaign.lastTemple->mapFileName))
        {
            party.campaign.lastTemple.reset();
        }

        takeNpcOverrides(party.campaign, true);

        // A mod's own shops are stocked again when it is back; the others lose its goods.
        std::erase_if(party.campaign.houseStockStates, [this](const CampaignState::HouseStockState &state)
            { return ownerOf("houses", state.houseId) != nullptr; });

        for (CampaignState::HouseStockState &state : party.campaign.houseStockStates)
        {
            // A place in the stock keeps its number: a sold one is an empty item.
            for (std::vector<InventoryItem> *pStock :
                {&state.standardStock, &state.specialStock, &state.spellbookStock})
            {
                for (InventoryItem &item : *pStock)
                {
                    if (item.objectDescriptionId != 0 && ownerOfItem(item) != nullptr)
                    {
                        item = {};
                    }
                }
            }
        }

        m_report.questsPutAway = std::ranges::any_of(party.campaign.questBits, [this](uint32_t bit)
            {
                return std::ranges::any_of(m_removed,
                    [bit](const DormantContentMod *pMod) { return pMod->facts.owns("qbits", bit); });
            });

        if (m_save.mawState)
        {
            std::erase_if(m_save.mawState->dimensionRuns,
                [this](const auto &run) { return ownedMap(run.first); });

            for (auto &[map, run] : m_save.mawState->dimensionRuns)
            {
                const DormantContentMod *pMod = ownerOfMap(run.originMapFileName);

                if (pMod != nullptr)
                {
                    // The way out of a rift needs a place.
                    const ModSaveReturnPlace place =
                        m_context.returnPlace(pMod->facts.findMap(run.originMapFileName)->worldId, m_save);
                    const std::array<int32_t, 3> position = place.position.value_or(std::array<int32_t, 3>{});
                    run.originMapFileName = place.position ? place.mapFileName : std::string();
                    run.originX = position[0];
                    run.originY = position[1];
                    run.originZ = position[2];
                }
            }

            std::erase_if(m_save.mawState->pendingRefills, [this](const std::string &map) { return ownedMap(map); });
        }

        for (const DormantContentMod *pMod : m_removed)
        {
            m_save.requiredContentPackages.erase(pMod->mod.id);
        }
    }

    void clearChest(std::optional<GameplayChestViewState> &view)
    {
        if (view)
        {
            for (std::vector<GameplayChestItemState> *pItems : {&view->items, &view->hiddenItems})
            {
                std::erase_if(*pItems, [this](const GameplayChestItemState &entry)
                    { return !entry.isGold && ownerOfItem(entry.item) != nullptr; });
            }
        }
    }

    void clearCorpse(std::optional<GameplayCorpseViewState> &view)
    {
        if (view)
        {
            std::erase_if(view->items, [this](const GameplayChestItemState &entry)
                { return !entry.isGold && ownerOfItem(entry.item) != nullptr; });
        }
    }

    template<typename World>
    void clearLoot(World &world, std::optional<EventRuntimeState> &events)
    {
        std::ranges::for_each(world.materializedChestViews, [this](auto &view) { clearChest(view); });
        clearChest(world.activeChestView);
        std::ranges::for_each(world.mapActorCorpseViews, [this](auto &view) { clearCorpse(view); });
        std::ranges::for_each(world.mapActorRevealedLoot, [this](auto &view) { clearCorpse(view); });
        clearCorpse(world.activeCorpseView);

        if (!events)
        {
            return;
        }

        std::erase_if(events->actorItemOverrides,
            [this](const auto &entry) { return ownerOf("items", entry.second) != nullptr; });

        for (auto &[actor, items] : events->actorExtraItemOverrides)
        {
            std::erase_if(items, [this](uint32_t itemId) { return ownerOf("items", itemId) != nullptr; });
        }

        takeNpcOverrides(*events, false);
        std::erase_if(events->hiredNpcFollowers,
            [this](const HiredNpcFollower &follower) { return ownerOf("npcs", follower.npcId) != nullptr; });
        std::erase_if(events->savedLocations,
            [this](const auto &entry) { return ownedMap(entry.second.mapName); });
        std::erase_if(events->transportRouteOverrides,
            [this](const auto &entry) { return ownedMap(entry.second.mapFileName); });
        events->pendingMapMove.reset();
    }

    // Takes the removed mods' things out of a map's state that stays; false when monsters of theirs stand there, which
    // the state cannot lose without renumbering the others. `park`: the state is the one the map goes on with, not
    // the older copy the save holds of the current map.
    bool clearState(OutdoorWorldRuntime::Snapshot &state, bool park)
    {
        clearLoot(state, state.eventRuntimeState);
        std::erase_if(state.worldItems, [this, park](const OutdoorWorldRuntime::WorldItemState &item)
            {
                DormantContentMod *pMod = item.isGold ? nullptr : ownerOfItem(item.item);

                if (pMod != nullptr && park && !item.isExpired && (item.attributes & SpriteAttrDroppedByPlayer) != 0)
                {
                    putAway(*pMod, item.item, nullptr);
                }

                return pMod != nullptr;
            });
        bool fits = true;

        for (OutdoorWorldRuntime::MapActorState &actor : state.mapActors)
        {
            fits = fits && ownerOf("monsters", uint32_t(std::max<int>(0, actor.monsterId))) == nullptr;

            if (ownerOf("items", actor.specialItemId) != nullptr)
            {
                actor.specialItemId = 0;
            }
        }

        return fits;
    }

    bool clearState(IndoorSceneRuntime::Snapshot &state, bool park)
    {
        clearLoot(state.worldRuntime, state.eventRuntimeState);
        bool fits = true;

        if (state.mapDeltaData)
        {
            for (MapDeltaSpriteObject &object : state.mapDeltaData->spriteObjects)
            {
                const InventoryItem item = groundItem(object);
                DormantContentMod *pMod = item.objectDescriptionId != 0 ? ownerOfItem(item) : nullptr;

                if (pMod != nullptr)
                {
                    if (park && (object.attributes & SpriteAttrDroppedByPlayer) != 0)
                    {
                        putAway(*pMod, item, nullptr);
                    }

                    object.attributes |= SpriteAttrRemoved;
                }
            }

            for (MapDeltaActor &actor : state.mapDeltaData->actors)
            {
                fits = fits && ownerOf("monsters", uint32_t(std::max<int>(0, actor.monsterId))) == nullptr
                    && ownerOf("monsters", uint32_t(std::max<int>(0, actor.monsterInfoId))) == nullptr;

                if (ownerOf("items", actor.carriedItemId) != nullptr)
                {
                    actor.carriedItemId = 0;
                }
            }
        }

        return fits;
    }

    // The timers of mod.on observers are found by their place among their owner's from now on: their event numbers
    // follow the mods that are on.
    void numberObserverTimers(std::vector<ScriptedEventTimerState> &timers) const
    {
        std::map<std::pair<ScriptedEventScope, std::string>, std::vector<ScriptedEventTimerState *>> byOwner;

        for (ScriptedEventTimerState &timer : timers)
        {
            // From a save that did not name owners yet, on a map not entered since.
            if (timer.definition.owner.empty() && isModObserverTimer(timer.definition)
                && m_save.contentMods.mods.size() == 1)
            {
                timer.definition.owner = m_save.contentMods.mods.front().id;
            }

            if (!timer.definition.owner.empty() && isModObserverTimer(timer.definition) && timer.ownerOrdinal == 0)
            {
                byOwner[{timer.definition.scope, timer.definition.owner}].push_back(&timer);
            }
        }

        for (auto &[owner, owned] : byOwner)
        {
            std::ranges::stable_sort(owned, {}, [](const ScriptedEventTimerState *pTimer)
                { return std::pair(pTimer->definition.sourceEventId, pTimer->definition.registrationIndex); });

            for (size_t index = 0; index < owned.size(); ++index)
            {
                owned[index]->ownerOrdinal = uint32_t(index + 1);
            }
        }
    }

    // `pExcept`: the mod whose map this is, whose timers stay with it.
    void putTimersAway(
        const std::string &key,
        std::vector<ScriptedEventTimerState> &timers,
        bool park,
        const DormantContentMod *pExcept = nullptr)
    {
        numberObserverTimers(timers);

        for (DormantContentMod *pMod : m_absent)
        {
            if (pMod == pExcept)
            {
                continue;
            }

            DormantContentMod::MapTimers kept;
            kept.mapKey = key;
            std::erase_if(timers, [pMod, &kept](const ScriptedEventTimerState &timer)
                {
                    if (timer.definition.owner != pMod->mod.id)
                    {
                        return false;
                    }

                    kept.timers.push_back(timer);
                    return true;
                });

            if (park && !kept.timers.empty())
            {
                std::erase_if(pMod->timers, [&key](const DormantContentMod::MapTimers &entry)
                    { return lowerCopy(entry.mapKey) == lowerCopy(key); });
                pMod->timers.push_back(std::move(kept));
            }
        }
    }

    static uint32_t revisionOf(const std::map<std::string, uint32_t> &revisions, const std::string &file)
    {
        const auto entry = revisions.find(file);
        return entry != revisions.end() ? entry->second : 1u;
    }

    // contentMapRevision of the map with the mods the save was made with, by its facts.
    uint64_t savedRevision(const std::string &file) const
    {
        std::vector<ContentModManifest> mods;

        for (const SavedContentModFacts &facts : m_save.contentMods.facts)
        {
            ContentModManifest &mod = mods.emplace_back();
            mod.id = facts.mod;
            mod.mapStateRevisions = facts.mapStateRevisions;
        }

        return contentMapRevision(mods, file);
    }

    // Whether the state is of the map as the save's mods had it (else its rebuild is still to come), and those of them
    // that stay say the same of it now (map_state_revisions).
    bool sameRevisions(const std::string &file, uint64_t stateRevision) const
    {
        const bool hasFacts = m_save.contentMods.mods.empty() || !m_save.contentMods.facts.empty();
        std::vector<ContentModManifest> kept;

        for (const ContentModManifest &mod : *m_context.pMounted)
        {
            if (std::ranges::find(m_change.added, mod.id) != m_change.added.end())
            {
                continue;
            }

            kept.push_back({});
            kept.back().id = mod.id;
            kept.back().mapStateRevisions = mod.mapStateRevisions;
            const SavedContentModFacts *pFacts = m_save.contentMods.findFacts(mod.id);

            if (pFacts != nullptr
                && revisionOf(pFacts->mapStateRevisions, file) != revisionOf(mod.mapStateRevisions, file))
            {
                return false;
            }
        }

        // A save without the facts removes no mod: the hash itself tells.
        return stateRevision == (hasFacts ? savedRevision(file) : contentMapRevision(kept, file));
    }

    // The same for a map that was put away with its mod.
    bool sameKeptRevisions(const DormantContentMod &kept, const std::string &file) const
    {
        return std::ranges::all_of(*m_context.pMounted, [&kept, &file](const ContentModManifest &mod)
            {
                const auto then = std::ranges::find_if(kept.mapRevisions,
                    [&](const DormantContentMod::MapRevision &entry)
                    { return entry.file == file && entry.mod == mod.id; });
                const uint32_t before = then != kept.mapRevisions.end() ? then->revision : 1u;
                return revisionOf(mod.mapStateRevisions, file) == before;
            });
    }

    template<typename State>
    void judge(State &state, const std::string &file, bool fits)
    {
        // With mods on, every state is stamped with what they added, if only the value for nothing.
        static const uint64_t NoPlacements = contentMapPlacements({}, 0);
        const bool none = state.modPlacements == 0 || state.modPlacements == NoPlacements;
        const bool known = state.modSetChanged || state.modBaseIdentity != 0 || state.modBindings != 0 || none;
        const uint64_t base =
            state.modBaseIdentity != 0 && !state.modSetChanged ? state.modBaseIdentity : state.mapLayoutIdentity;
        fits = fits && known && state.mapLayoutIdentity != ResetIdentity
            && state.modBindings == m_context.bindings(file);

        // A flag for each decoration; those of the entrances and decorations mods added came last.
        std::vector<uint16_t> *pFlags = decorationFlags(state);

        if (pFlags != nullptr && state.modBaseEntities != 0 && state.modBindings == 0
            && pFlags->size() > state.modBaseEntities)
        {
            pFlags->resize(state.modBaseEntities);
        }

        // A state from before the identities (0) has nothing to compare: it stays as unknown as it is.
        if (fits && state.mapLayoutIdentity != 0)
        {
            state.mapLayoutIdentity = base;
            state.modSetChanged = true;
        }
        else if (!fits)
        {
            state.mapLayoutIdentity = ResetIdentity;
            state.modBindings = 0;
            state.modSetChanged = false;

            if (std::ranges::find(m_report.resetMaps, file) == m_report.resetMaps.end())
            {
                m_report.resetMaps.push_back(file);
            }
        }

        state.modBaseIdentity = 0;
        state.modBaseEntities = 0;
        state.modPlacements = 0;
        state.modRevision = contentMapRevision(*m_context.pMounted, file);

        // A game without mods saves none of the above but the identity, which then is the map's own.
        if (m_context.pMounted->empty())
        {
            state.modSetChanged = false;
        }
    }

    static std::vector<uint16_t> *decorationFlags(IndoorSceneRuntime::Snapshot &state)
    {
        return state.mapDeltaData ? &state.mapDeltaData->decorationFlags : nullptr;
    }

    // An outdoor map's flags are the map's own, never saved.
    static std::vector<uint16_t> *decorationFlags(OutdoorWorldRuntime::Snapshot &)
    {
        return nullptr;
    }

    std::string currentStateKey() const
    {
        const MapStatsEntry *pCurrent = m_context.pMaps->findByFileName(m_save.mapFileName);
        return lowerCopy((pCurrent != nullptr && !pCurrent->canonicalId.empty() ? pCurrent->canonicalId
                                                                               : m_save.mapFileName)
            + (m_save.mapInstanceId.empty() ? std::string() : InstanceSeparator + m_save.mapInstanceId));
    }

    void judgeMapStates()
    {
        const std::string currentKey = currentStateKey();
        const auto judgeOne = [this](const std::string &key, auto &state, const std::string &file, bool park)
        {
            const bool clear = m_removed.empty() || clearState(state, park);
            putTimersAway(key, state.timers, park);
            judge(state, file, clear && sameRevisions(file, state.modRevision));
        };
        const auto judgeAll = [&](auto &states, bool hasCurrent)
        {
            for (auto &[key, state] : states)
            {
                const std::string map = lowerCopy(mapOfKey(key));
                std::string file;

                for (const MapStatsEntry &entry : m_context.pMaps->getEntries())
                {
                    if (map == lowerCopy(entry.fileName) || map == lowerCopy(entry.canonicalId))
                    {
                        file = lowerCopy(entry.fileName);
                        break;
                    }
                }

                judgeOne(key, state, file.empty() ? map : file, !hasCurrent || lowerCopy(key) != currentKey);
            }
        };
        const std::string currentFile = lowerCopy(m_save.mapFileName);
        judgeAll(m_save.outdoorWorldStates, m_save.hasOutdoorRuntimeState);
        judgeAll(m_save.indoorSceneStates, m_save.hasIndoorSceneState);

        if (m_save.hasOutdoorRuntimeState)
        {
            judgeOne(currentKey, m_save.outdoorWorld, currentFile, true);
        }

        if (m_save.hasIndoorSceneState)
        {
            judgeOne(currentKey, m_save.indoorScene, currentFile, true);
        }
    }

    void bringBackPortrait(const DormantContentMod::Look &look, Character &member, uint32_t *pInnPicture)
    {
        const bool same = look.memberId != 0 ? member.statsMemberId == look.memberId : member.name == look.memberName;

        // Another one was chosen since.
        if (!same || (look.voice ? member.voiceId != look.substituteVoiceId
                                 : member.characterDataId != look.substituteCharacterDataId))
        {
            return;
        }

        if (look.voice)
        {
            member.voiceId = look.voiceId;
        }
        else
        {
            member.characterDataId = look.characterDataId;
            member.portraitPictureId = look.portraitPictureId;
            member.portraitTextureName = look.portraitTextureName;

            if (pInnPicture != nullptr)
            {
                *pInnPicture = look.innPictureId;
            }
        }

        if (std::ranges::find(m_report.returnedPortraits, member.name) == m_report.returnedPortraits.end())
        {
            m_report.returnedPortraits.push_back(member.name);
        }
    }

    // Adds the timers to the map's state. One that has timers of the mod already goes on with those.
    template<typename State>
    static void returnTimers(State &state, const DormantContentMod &kept, const DormantContentMod::MapTimers &entry)
    {
        const bool running = std::ranges::any_of(state.timers, [&kept](const ScriptedEventTimerState &timer)
            { return timer.definition.owner == kept.mod.id; });

        if (!running)
        {
            state.timers.insert(state.timers.end(), entry.timers.begin(), entry.timers.end());
        }
    }

    void bringTimersBack(DormantContentMod &kept)
    {
        for (const DormantContentMod::MapTimers &entry : kept.timers)
        {
            const std::string key = lowerCopy(entry.mapKey);

            for (auto &[mapKey, state] : m_save.outdoorWorldStates)
            {
                if (lowerCopy(mapKey) == key)
                {
                    returnTimers(state, kept, entry);
                }
            }

            for (auto &[mapKey, state] : m_save.indoorSceneStates)
            {
                if (lowerCopy(mapKey) == key)
                {
                    returnTimers(state, kept, entry);
                }
            }

            if (key == currentStateKey() && m_save.hasOutdoorRuntimeState)
            {
                returnTimers(m_save.outdoorWorld, kept, entry);
            }
            else if (key == currentStateKey() && m_save.hasIndoorSceneState)
            {
                returnTimers(m_save.indoorScene, kept, entry);
            }
        }

        // Those on a map of a mod that is still off wait for it.
        std::erase_if(kept.timers, [this](const DormantContentMod::MapTimers &entry)
            { return !ownedMap(mapOfKey(entry.mapKey)); });
    }

    // All but the items, which the game hands out once the party is there (GameSession::returnDormantItems).
    void bringBack(DormantContentMod &kept)
    {
        for (const DormantContentMod::Item &item : kept.items)
        {
            count(m_report.returningItems, item.itemName, std::max(1u, item.item.quantity));
        }

        for (const DormantContentMod::Look &look : kept.looks)
        {
            for (Character &member : m_save.party.members)
            {
                bringBackPortrait(look, member, nullptr);
            }

            for (AdventurersInnMember &member : m_save.party.adventurersInnMembers)
            {
                bringBackPortrait(look, member.character, &member.portraitPictureId);
            }
        }

        // What the game set meanwhile stays.
        CampaignState::Snapshot &campaign = m_save.party.campaign;

        for (const DormantContentMod::NpcOverride &change : kept.npcOverrides)
        {
            switch (change.kind)
            {
            case DormantContentMod::NpcOverrideKind::Topic:
                campaign.npcTopicOverrides[change.npcId].try_emplace(change.slot, change.value);
                break;
            case DormantContentMod::NpcOverrideKind::House:
                campaign.npcHouseOverrides.try_emplace(change.npcId, change.value);
                break;
            case DormantContentMod::NpcOverrideKind::Greeting:
                campaign.npcGreetingOverrides.try_emplace(change.npcId, change.value);
                break;
            case DormantContentMod::NpcOverrideKind::Item:
                campaign.npcItemOverrides.try_emplace(change.npcId, change.value);
                break;
            case DormantContentMod::NpcOverrideKind::News:
                campaign.npcGroupNews.try_emplace(change.npcId, change.value);
                break;
            }
        }

        GameSaveData states;

        if (!kept.mapStates.empty())
        {
            if (SaveSections::decodeMapStates(kept.mapStates, kept.mapStatesVersion, states))
            {
                // Its maps are as the mod left them; what other mods add to them may differ now.
                const auto returnStates = [this, &kept](auto &from, auto &to)
                {
                    for (auto &[key, state] : from)
                    {
                        const SavedContentModFacts::Map *pMap = kept.facts.findMap(mapOfKey(key));
                        const std::string file = lowerCopy(pMap != nullptr ? pMap->file : mapOfKey(key));
                        const bool clear = clearState(state, true);
                        putTimersAway(key, state.timers, true);
                        judge(state, file, clear && sameKeptRevisions(kept, file));
                        to.insert_or_assign(key, std::move(state));
                    }
                };
                returnStates(states.outdoorWorldStates, m_save.outdoorWorldStates);
                returnStates(states.indoorSceneStates, m_save.indoorSceneStates);
            }
            else
            {
                std::cerr << "Load: the kept maps of the mod " << kept.mod.id << " cannot be read; they start afresh\n";
            }
        }

        // Its maps may name its items again (validateRequiredContentPackages).
        if (m_context.pPackageSchemas != nullptr)
        {
            const auto schema = m_context.pPackageSchemas->find(kept.mod.id);

            if (schema != m_context.pPackageSchemas->end())
            {
                m_save.requiredContentPackages.insert_or_assign(schema->first, schema->second);
            }
        }

        kept.looks.clear();
        kept.npcOverrides.clear();
        kept.mapStates.clear();
        kept.mapStatesVersion = 0;
        kept.mapRevisions.clear();
    }

    // The save's mods are those that are on from here; one at an older release keeps that until the update's own checks
    // took it over (contentModSaveMismatch).
    void finishRecord()
    {
        ContentModSaveRecord record;
        record.assignments = m_save.contentMods.assignments;

        for (const SavedContentMod &mod : m_context.pCurrent->mods)
        {
            const auto saved = std::ranges::find(m_save.contentMods.mods, mod.id, &SavedContentMod::id);
            record.mods.push_back(saved != m_save.contentMods.mods.end() ? *saved : mod);
        }

        for (const ContentIdAssignment &owner : m_save.contentMods.owners)
        {
            if (std::ranges::find(record.mods, owner.key, &SavedContentMod::id) != record.mods.end())
            {
                record.owners.push_back(owner);
            }
        }

        record.facts = m_context.pCurrent->facts;
        m_save.contentMods = std::move(record);
    }

    GameSaveData &m_save;
    const ContentModSetChange &m_change;
    const ModSaveChangeContext &m_context;
    std::vector<DormantContentMod *> m_removed;
    // Every mod the save keeps something of that is off: the removed ones, and those gone before.
    std::vector<DormantContentMod *> m_absent;
    ModSaveChangeReport m_report;
};

using RenumberedIds = std::unordered_map<uint32_t, uint32_t>;

void renumber(uint32_t &id, const RenumberedIds &topics)
{
    if (const auto now = topics.find(id); now != topics.end())
    {
        id = now->second;
    }
}

void renumberOverrides(
    std::unordered_map<uint32_t, std::unordered_map<uint32_t, uint32_t>> &overrides,
    const RenumberedIds &topics)
{
    for (auto &[npcId, slots] : overrides)
    {
        for (auto &[slot, topic] : slots)
        {
            renumber(topic, topics);
        }
    }
}

void renumberMapStates(GameSaveData &save, const RenumberedIds &topics)
{
    const auto change = [&topics](auto &state)
    {
        if (state.eventRuntimeState)
        {
            renumberOverrides(state.eventRuntimeState->npcTopicOverrides, topics);

            if (state.eventRuntimeState->dialogueState.currentOffer)
            {
                renumber(state.eventRuntimeState->dialogueState.currentOffer->topicId, topics);
            }
        }
    };
    change(save.outdoorWorld);
    change(save.indoorScene);

    for (auto &[key, state] : save.outdoorWorldStates)
    {
        change(state);
    }

    for (auto &[key, state] : save.indoorSceneStates)
    {
        change(state);
    }
}

// The mod's block is the one it has now, not the one the save remembers.
void renumberFacts(SavedContentModFacts &facts, const ContentModManifest &mod)
{
    std::erase_if(facts.ranges,
        [](const ContentModIdRange &range) { return range.domain == ContentModRenumberedDomain; });
    facts.ranges.push_back(*mod.findIdRange(ContentModRenumberedDomain));
}
}

size_t renumberSavedMods(
    GameSaveData &save,
    const std::vector<SavedContentMod> &current,
    const std::vector<ContentModManifest> &mounted)
{
    ContentModSaveRecord &record = save.contentMods;
    RenumberedIds topics;

    for (const ContentModManifest &mod : mounted)
    {
        const auto now = std::ranges::find(current, mod.id, &SavedContentMod::id);

        if (mod.renumbered.empty() || now == current.end())
        {
            continue;
        }

        const auto collect = [&mod, &topics](const auto &owned)
        {
            for (const ContentModRenumbering &block : mod.renumbered)
            {
                for (uint32_t id = block.begin; id <= block.end; ++id)
                {
                    // Another mod may have the number by now: only what the save says was this one's.
                    if (owned(id))
                    {
                        topics.emplace(id, *mod.renumberedId(ContentModRenumberedDomain, id));
                    }
                }
            }
        };

        if (const auto saved = std::ranges::find(record.mods, mod.id, &SavedContentMod::id);
            saved != record.mods.end())
        {
            if (*saved == *now || !contentModReleaseTakesOver(*saved, *now, mounted))
            {
                continue;
            }

            std::unordered_set<uint32_t> owned;

            for (const ContentIdAssignment &owner : record.owners)
            {
                if (owner.domain == ContentModRenumberedDomain && owner.key == mod.id)
                {
                    owned.insert(owner.id);
                }
            }

            // A save from before version 238 names no owners, and then the numbers are the old ones.
            collect([&](uint32_t id) { return record.owners.empty() || owned.contains(id); });

            if (const auto facts = std::ranges::find(record.facts, mod.id, &SavedContentModFacts::mod);
                facts != record.facts.end())
            {
                renumberFacts(*facts, mod);
            }

            continue;
        }

        // One that was taken out of the save and is back.
        const auto kept = std::ranges::find_if(save.dormantMods,
            [&mod](const DormantContentMod &entry) { return entry.mod.id == mod.id; });

        if (kept != save.dormantMods.end() && kept->mod != *now
            && contentModReleaseTakesOver(kept->mod, *now, mounted))
        {
            collect([&kept](uint32_t id) { return kept->facts.owns(ContentModRenumberedDomain, id); });
            renumberFacts(kept->facts, mod);
        }
    }

    if (topics.empty())
    {
        return 0;
    }

    for (ContentIdAssignment &owner : record.owners)
    {
        if (owner.domain == ContentModRenumberedDomain)
        {
            renumber(owner.id, topics);
        }
    }

    renumberOverrides(save.party.campaign.npcTopicOverrides, topics);

    for (auto &[bit, topic] : save.party.campaign.clearedQuestBits)
    {
        renumber(topic, topics);
    }

    renumberMapStates(save, topics);

    // What is put away may name them too: the mod's own, or another's that built on it.
    for (DormantContentMod &kept : save.dormantMods)
    {
        for (DormantContentMod::NpcOverride &change : kept.npcOverrides)
        {
            if (change.kind == DormantContentMod::NpcOverrideKind::Topic)
            {
                renumber(change.value, topics);
            }
        }

        GameSaveData states;

        if (!kept.mapStates.empty() && SaveSections::decodeMapStates(kept.mapStates, kept.mapStatesVersion, states))
        {
            renumberMapStates(states, topics);
            kept.mapStates = SaveSections::encodeMapStates(states);
            kept.mapStatesVersion = SaveSections::saveVersion();
        }
    }

    return topics.size();
}

ModSaveChangeReport applyModSaveChange(
    GameSaveData &save,
    const ContentModSetChange &change,
    const ModSaveChangeContext &context)
{
    return SaveChanger(save, change, context).run();
}

std::vector<uint32_t> partyItemIds(const GameSaveData &save)
{
    std::set<uint32_t> ids;
    // Nothing is taken, so the save stays as it is.
    visitPartyItems(const_cast<GameSaveData &>(save), [&ids](const InventoryItem &item, const Character *)
        {
            ids.insert(item.objectDescriptionId);
            return false;
        });
    return {ids.begin(), ids.end()};
}
}
