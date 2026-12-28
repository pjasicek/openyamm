#include "game/events/ISceneEventContext.h"
#include "game/gameplay/GameplayActorService.h"
#include "game/events/EventRuntime.h"
#include "engine/Localization.h"
#include "engine/scripting/LuaStateOwner.h"
#include "game/audio/SoundIds.h"
#include "game/debug/GameplayDebugTrace.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayMonsterSpawn.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/HiveMindServices.h"
#include "game/gameplay/HouseInteraction.h"
#include "game/gameplay/ReputationRuntime.h"
#include "game/items/ItemGenerator.h"
#include "game/items/ItemRuntime.h"
#include "game/party/PlaythroughStatistics.h"
#include "game/StringUtils.h"
#include "game/party/Party.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SkillData.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/events/MechanismAudio.h"
#include "game/events/MechanismDistance.h"
#include "game/events/ModLuaSandbox.h"
#include "game/outdoor/OutdoorMechanismRuntime.h"
#include "game/items/InventoryBags.h"
#include "game/rules/GameRules.h"
#include "game/rules/ExperienceRules.h"
#include "game/rules/MonsterRules.h"
#include "game/tables/ClassSkillTable.h"
#include "game/tables/HouseTable.h"
#include "game/tables/JournalQuestTable.h"
#include "game/tables/NpcDialogTable.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <limits>
#include <random>
#include <string_view>
#include <unordered_map>
#include <utility>

#include <yaml-cpp/yaml.h>

extern "C"
{
#include <lauxlib.h>
}

namespace OpenYAMM::Game
{
namespace
{
// An event takes an item from a pack first, else the one on the cursor (the originals' Subtract of an item): true
// when it is the cursor's (no pack holds one beyond those already being taken).
bool takeHeldItemInstead(EventRuntimeState &runtimeState, Party *pParty, uint32_t itemId)
{
    if (pParty == nullptr || itemId == 0 || pParty->heldItemIdForQueries() != itemId
        || runtimeState.takenHeldItemId == itemId)
    {
        return false;
    }

    const int queued = int(std::count(runtimeState.removedItemIds.begin(), runtimeState.removedItemIds.end(), itemId));

    if (pParty->inventoryItemCount(itemId) - queued > 0)
    {
        return false;
    }

    // Kept across the events that run before the next frame takes it off the cursor (not reset when one begins).
    runtimeState.takenHeldItemId = itemId;
    pParty->clearHeldItemForQueries();
    return true;
}

constexpr int OeDaysPerWeek = 7;
constexpr int OeDaysPerMonth = 28;
constexpr int OeDaysPerYear = 12 * OeDaysPerMonth;
constexpr uint32_t DefaultEventPortraitDurationTicks = 96;
constexpr uint32_t MaxBitfieldFlagIndex = 31;
constexpr uint32_t DefaultHistoryContinentId = 1;
constexpr uint32_t Mm7HistoryContinentId = 2;
constexpr uint32_t Mm6CircusLodestoneItemId = 2090;
constexpr uint32_t Mm6CircusHarpyFeatherItemId = 2091;
constexpr uint32_t Mm6CircusFourLeafCloverItemId = 2097;
constexpr int32_t Mm6CircusLodestonePoints = 1;
constexpr int32_t Mm6CircusHarpyFeatherPoints = 3;
constexpr int32_t Mm6CircusFourLeafCloverPoints = 5;

int resolveMonthFromDayOfYear(int dayOfYear);
int currentGameMinutesFromRuntimeState(const EventRuntimeState &runtimeState);
uint32_t nextEventRandom(EventRuntimeState &runtimeState);
std::optional<std::string> skillNameForEvtVariable(EvtVariable variableId);
SkillMastery normalizeCheckSkillMastery(uint32_t rawMastery);
bool evaluateCompareValue(
    const EventRuntimeState &runtimeState,
    uint64_t rawVariableId,
    int32_t compareValue,
    const Party *pParty,
    const std::vector<size_t> &targetMemberIndices,
    bool usePartyWideInventory,
    const ISceneEventContext *pSceneEventContext = nullptr);
const Party *readableParty(lua_State *pLuaState);
const MapDeltaDoor *findMechanismDoorById(const MapDeltaData *pMapDeltaData, uint32_t mechanismId);
void initializeRuntimeMechanismStateFromDoor(
    const MapDeltaDoor &door,
    RuntimeMechanismState &runtimeMechanism);

uint32_t normalizedHistoryContinent(uint32_t continentId)
{
    return continentId != 0 ? continentId : DefaultHistoryContinentId;
}

std::unordered_map<uint32_t, int32_t> &mutableHistoryEventTimesForActiveContinent(EventRuntimeState &runtimeState)
{
    const uint32_t continentId = normalizedHistoryContinent(runtimeState.activeHistoryContinentId);
    runtimeState.activeHistoryContinentId = continentId;

    if (continentId == DefaultHistoryContinentId
        && runtimeState.historyEventTimesByContinent.find(continentId)
            == runtimeState.historyEventTimesByContinent.end()
        && !runtimeState.historyEventTimes.empty())
    {
        runtimeState.historyEventTimesByContinent[continentId] = runtimeState.historyEventTimes;
    }

    return runtimeState.historyEventTimesByContinent[continentId];
}

const std::unordered_map<uint32_t, int32_t> &historyEventTimesForContinent(
    const EventRuntimeState &runtimeState,
    uint32_t continentId)
{
    const uint32_t normalizedContinentId = normalizedHistoryContinent(continentId);
    const std::unordered_map<uint32_t, std::unordered_map<uint32_t, int32_t>>::const_iterator found =
        runtimeState.historyEventTimesByContinent.find(normalizedContinentId);

    if (found != runtimeState.historyEventTimesByContinent.end())
    {
        return found->second;
    }

    if (normalizedContinentId == DefaultHistoryContinentId)
    {
        return runtimeState.historyEventTimes;
    }

    static const std::unordered_map<uint32_t, int32_t> emptyTimes;
    return emptyTimes;
}

void synchronizeLegacyHistoryMirror(EventRuntimeState &runtimeState)
{
    const std::unordered_map<uint32_t, std::unordered_map<uint32_t, int32_t>>::const_iterator found =
        runtimeState.historyEventTimesByContinent.find(DefaultHistoryContinentId);

    runtimeState.historyEventTimes = found != runtimeState.historyEventTimesByContinent.end()
        ? found->second
        : std::unordered_map<uint32_t, int32_t>{};
}

bool partyHasHistoryEntry(const Party &party, const EventRuntimeState &runtimeState, uint32_t historyId)
{
    const uint32_t continentId = normalizedHistoryContinent(runtimeState.activeHistoryContinentId);
    return party.campaign().historyEventTimes(continentId).contains(historyId)
        || forwardHistoryEntryTime(continentId, historyId).has_value();
}

void recordPartyHistoryEntry(Party &party, const EventRuntimeState &runtimeState, uint32_t historyId)
{
    party.campaign().recordHistoryEvent(
        normalizedHistoryContinent(runtimeState.activeHistoryContinentId),
        historyId,
        std::max(1, currentGameMinutesFromRuntimeState(runtimeState)));
}

std::string traceQuoted(const std::string &value)
{
    std::string quoted = "\"";

    for (char character : value)
    {
        if (character == '\\' || character == '"')
        {
            quoted.push_back('\\');
        }

        quoted.push_back(character);
    }

    quoted.push_back('"');
    return quoted;
}

void traceRuntimeValueChange(
    const EventRuntimeState &runtimeState,
    const std::string &eventName,
    const std::string &identity,
    int32_t previousValue,
    int32_t currentValue,
    const char *pOperation)
{
    if (!gameplayDebugTraceEnabled() || gameplayDebugTraceSuppressed())
    {
        return;
    }

    if (previousValue == currentValue)
    {
        return;
    }

    GAMEPLAY_DEBUG_TRACE(
        eventName
        + " map=\"" + runtimeState.mapFileName + "\""
        + " operation=" + pOperation
        + " " + identity
        + " previous=" + std::to_string(previousValue)
        + " current=" + std::to_string(currentValue));
}

void traceIndexedRuntimeValueChange(
    const EventRuntimeState &runtimeState,
    const std::string &eventName,
    size_t index,
    int32_t previousValue,
    int32_t currentValue,
    const char *pOperation)
{
    if (!gameplayDebugTraceEnabled() || gameplayDebugTraceSuppressed())
    {
        return;
    }

    traceRuntimeValueChange(
        runtimeState,
        eventName,
        "index=" + std::to_string(index),
        previousValue,
        currentValue,
        pOperation);
}

void traceNamedRuntimeValueChange(
    const EventRuntimeState &runtimeState,
    const std::string &eventName,
    const std::string &name,
    int32_t previousValue,
    int32_t currentValue,
    const char *pOperation)
{
    if (!gameplayDebugTraceEnabled() || gameplayDebugTraceSuppressed())
    {
        return;
    }

    traceRuntimeValueChange(
        runtimeState,
        eventName,
        "name=\"" + name + "\"",
        previousValue,
        currentValue,
        pOperation);
}

void seedForwardHistoryEntries(EventRuntimeState &runtimeState)
{
    std::unordered_map<uint32_t, int32_t> &historyTimes = mutableHistoryEventTimesForActiveContinent(runtimeState);
    const uint32_t continentId = normalizedHistoryContinent(runtimeState.activeHistoryContinentId);

    for (uint32_t historyId : {1u, 2u})
    {
        if (const std::optional<int32_t> gameMinutes = forwardHistoryEntryTime(continentId, historyId))
        {
            historyTimes[historyId] = *gameMinutes;
        }
    }

    synchronizeLegacyHistoryMirror(runtimeState);
}

int32_t moveToMapYawUnitsToDegrees(int32_t yawUnits)
{
    const int32_t normalizedYawUnits = ((yawUnits % 2048) + 2048) % 2048;
    return normalizedYawUnits * 360 / 2048;
}

std::string sanitizeEventString(const std::string &value)
{
    std::string sanitized;
    sanitized.reserve(value.size());

    for (char character : value)
    {
        if (std::isprint(static_cast<unsigned char>(character)) != 0)
        {
            sanitized.push_back(character);
        }
    }

    return sanitized;
}

bool isCurrentMapMoveSentinel(const std::string &mapName)
{
    size_t begin = 0;
    while (begin < mapName.size() && std::isspace(static_cast<unsigned char>(mapName[begin])) != 0)
    {
        ++begin;
    }

    size_t end = mapName.size();
    while (end > begin && std::isspace(static_cast<unsigned char>(mapName[end - 1])) != 0)
    {
        --end;
    }

    std::string normalizedMapName;
    normalizedMapName.reserve(end - begin);
    for (size_t index = begin; index < end; ++index)
    {
        normalizedMapName.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(mapName[index]))));
    }

    return normalizedMapName == "0" || normalizedMapName == "0.";
}

bool matchesRandomGiveItemType(const ItemDefinition &itemDefinition, uint32_t treasureType)
{
    const std::string &equipStat = itemDefinition.equipStat;

    switch (treasureType)
    {
        case 0:
            return true;

        case 20: // const.ItemType.Weapon_
            return equipStat == "Weapon"
                || equipStat == "Weapon1or2"
                || equipStat == "Weapon2"
                || equipStat == "Missile";

        case 21: // const.ItemType.Armor_
            return equipStat == "Armor"
                || equipStat == "Shield"
                || equipStat == "Helm"
                || equipStat == "Belt"
                || equipStat == "Cloak"
                || equipStat == "Gauntlets"
                || equipStat == "Boots"
                || equipStat == "Amulet";

        case 22: // const.ItemType.Misc: vanilla's skill-Misc pool (MM8 GenerateItem 0x4552ca) less the armour pieces
                 // Armor_ already gives: rings, wands, scrolls, recipes and books too (an ore smith's "Make Item").
            return equipStat == "Misc"
                || equipStat == "Ring"
                || equipStat == "WeaponW"
                || equipStat == "Sscroll"
                || equipStat == "Mscroll"
                || equipStat == "Book"
                || equipStat == "Bottle"
                || equipStat == "Reagent"
                || equipStat == "Gold"
                || equipStat == "Gem"
                || equipStat == "Message"
                || equipStat == "0"
                || equipStat == "N / A"
                || equipStat.empty();

        case 12: // const.ItemType.Amulet
            return equipStat == "Amulet";

        case 40: // const.ItemType.Ring_
            return equipStat == "Ring";

        case 43: // const.ItemType.Scroll_
            return equipStat == "Sscroll"
                || equipStat == "Mscroll"
                || equipStat == "Book";

        default:
            return true;
    }
}

std::optional<InventoryItem> generateRandomEventItem(
    EventRuntimeState &runtimeState,
    Party *pParty,
    uint32_t treasureLevel,
    const std::function<bool(const ItemDefinition &)> &filter)
{
    const ItemTable *pItemTable = pParty != nullptr ? pParty->itemTable() : nullptr;

    if (pItemTable == nullptr
        || pParty->standardItemEnchantTable() == nullptr
        || pParty->specialItemEnchantTable() == nullptr)
    {
        return std::nullopt;
    }

    ItemGenerationRequest request = {};
    request.treasureLevel = std::clamp(static_cast<int>(treasureLevel), 1, 6);
    request.mode = ItemGenerationMode::Generic;
    request.allowRareItems = true;
    request.worldId = runtimeState.mapWorldId;
    std::mt19937 rng(nextEventRandom(runtimeState));
    return ItemGenerator::generateRandomInventoryItem(
        *pItemTable,
        *pParty->standardItemEnchantTable(),
        *pParty->specialItemEnchantTable(),
        request,
        pParty,
        rng,
        filter);
}

// A fixed id ignores the treasure level unless `enchant` asks for the loot enchantment of that level
// (evt.GiveItem's {enchant = true}): the ruleset's roll a random item of the level takes.
std::optional<InventoryItem> createGrantedEventItem(
    EventRuntimeState &runtimeState,
    Party *pParty,
    uint32_t treasureLevel,
    uint32_t treasureType,
    uint32_t itemId,
    bool enchant = false)
{
    const ItemTable *pItemTable = pParty != nullptr ? pParty->itemTable() : nullptr;

    if (itemId != 0)
    {
        if (pItemTable != nullptr)
        {
            InventoryItem item = ItemGenerator::makeInventoryItem(itemId, *pItemTable, ItemGenerationMode::Generic);

            if (enchant && pParty->standardItemEnchantTable() != nullptr
                && pParty->specialItemEnchantTable() != nullptr)
            {
                // The given item stays itself: no ruleset turns it into an artifact (MAW's 0.5 %).
                ItemGenerationRequest request = {};
                request.treasureLevel = std::clamp(static_cast<int>(treasureLevel), 1, 6);
                request.mode = ItemGenerationMode::Generic;
                request.allowRareItems = false;
                request.worldId = runtimeState.mapWorldId;
                std::mt19937 rng(nextEventRandom(runtimeState));
                ItemGenerator::rollLootEnchantments(item, *pItemTable, *pParty->standardItemEnchantTable(),
                    *pParty->specialItemEnchantTable(), request, pParty, rng);
            }

            return item;
        }

        InventoryItem item = {};
        item.objectDescriptionId = itemId;
        item.quantity = 1;
        return item;
    }

    return generateRandomEventItem(
        runtimeState,
        pParty,
        treasureLevel,
        [treasureType](const ItemDefinition &itemDefinition)
        {
            return matchesRandomGiveItemType(itemDefinition, treasureType);
        });
}

const MapDeltaDoor *findMechanismDoorById(const MapDeltaData *pMapDeltaData, uint32_t mechanismId)
{
    if (pMapDeltaData == nullptr)
    {
        return nullptr;
    }

    for (const MapDeltaDoor &door : pMapDeltaData->doors)
    {
        if (door.doorId == mechanismId)
        {
            return &door;
        }
    }

    return nullptr;
}

void initializeRuntimeMechanismStateFromDoor(
    const MapDeltaDoor &door,
    RuntimeMechanismState &runtimeMechanism)
{
    runtimeMechanism = {};
    runtimeMechanism.state = door.state;
    runtimeMechanism.timeSinceTriggeredMs = float(door.timeSinceTriggered);
    runtimeMechanism.currentDistance =
        mechanismDistanceForState(door, runtimeMechanism.state, runtimeMechanism.timeSinceTriggeredMs);
    runtimeMechanism.isMoving =
        door.state == static_cast<uint16_t>(EvtMechanismState::Opening)
        || door.state == static_cast<uint16_t>(EvtMechanismState::Closing);
}

enum class PartySelectorKind
{
    None,
    Member,
    All,
    Current,
};

struct PartySelector
{
    PartySelectorKind kind = PartySelectorKind::None;
    size_t memberIndex = 0;
};

PartySelector decodePartySelector(uint32_t selectorValue)
{
    if (selectorValue < Party::MaxMembers)
    {
        PartySelector selector = {};
        selector.kind = PartySelectorKind::Member;
        selector.memberIndex = selectorValue;
        return selector;
    }

    if (selectorValue == static_cast<uint32_t>(EvtPartySelector::All))
    {
        PartySelector selector = {};
        selector.kind = PartySelectorKind::All;
        return selector;
    }

    if (selectorValue == static_cast<uint32_t>(EvtPartySelector::Current))
    {
        PartySelector selector = {};
        selector.kind = PartySelectorKind::Current;
        return selector;
    }

    return {};
}

void markOutdoorSurfaceStateChanged(EventRuntimeState &runtimeState)
{
    ++runtimeState.outdoorSurfaceRevision;
}

uint32_t maxFacetOverrideId(const std::unordered_map<uint32_t, uint32_t> &masks)
{
    uint32_t maxId = 0;

    for (const std::pair<const uint32_t, uint32_t> &entry : masks)
    {
        if ((entry.second & faceAttributeBit(FaceAttribute::Invisible)) == 0)
        {
            continue;
        }

        maxId = std::max(maxId, entry.first);
    }

    return maxId;
}

std::vector<size_t> resolveTargetMemberIndices(const PartySelector &selector, const Party *pParty)
{
    std::vector<size_t> result;

    if (pParty == nullptr)
    {
        return result;
    }

    if (selector.kind == PartySelectorKind::Member)
    {
        if (selector.memberIndex < pParty->members().size())
        {
            result.push_back(selector.memberIndex);
        }

        return result;
    }

    if (selector.kind == PartySelectorKind::Current)
    {
        if (!pParty->members().empty())
        {
            result.push_back(pParty->activeMemberIndex());
        }

        return result;
    }

    if (selector.kind == PartySelectorKind::All)
    {
        for (size_t memberIndex = 0; memberIndex < pParty->members().size(); ++memberIndex)
        {
            result.push_back(memberIndex);
        }

        return result;
    }

    if (!pParty->members().empty())
    {
        result.push_back(pParty->activeMemberIndex());
    }

    return result;
}

std::optional<size_t> singleTargetMemberIndex(const std::vector<size_t> &targetMemberIndices)
{
    if (targetMemberIndices.size() == 1)
    {
        return targetMemberIndices.front();
    }

    return std::nullopt;
}

bool classIdMatchesPromotionFamily(const Party *pParty, int32_t currentClassId, int32_t compareClassId)
{
    if (currentClassId == compareClassId)
    {
        return true;
    }

    const ClassSkillTable *pClassSkillTable = pParty != nullptr ? pParty->classSkillTable() : nullptr;
    if (pClassSkillTable != nullptr && currentClassId >= 0 && compareClassId >= 0)
    {
        return pClassSkillTable->classIdIsAtLeast(
            static_cast<uint32_t>(currentClassId),
            static_cast<uint32_t>(compareClassId));
    }

    return compareClassId >= 0
        && compareClassId <= 14
        && (compareClassId % 2) == 0
        && currentClassId == compareClassId + 1;
}

std::optional<size_t> luaMemberIndexArgument(lua_State *pLuaState, int argumentIndex)
{
    const Party *pParty = readableParty(pLuaState);

    if (pParty == nullptr || lua_gettop(pLuaState) < argumentIndex || lua_isnil(pLuaState, argumentIndex))
    {
        return pParty != nullptr ? std::optional<size_t>(pParty->activeMemberIndex()) : std::nullopt;
    }

    const lua_Integer rawIndex = luaL_checkinteger(pLuaState, argumentIndex);

    if (rawIndex < 0)
    {
        return std::nullopt;
    }

    return static_cast<size_t>(rawIndex);
}

std::optional<uint32_t> tableBackedClassIdForName(const Party *pParty, const std::string &className)
{
    const ClassSkillTable *pClassSkillTable = pParty != nullptr ? pParty->classSkillTable() : nullptr;

    if (pClassSkillTable != nullptr)
    {
        const std::optional<uint32_t> classId = pClassSkillTable->classIdForName(className);

        if (classId)
        {
            return classId;
        }
    }

    return mm8ClassIdForClassName(className);
}

// The class the scripts see for a member: a layer class as the class of the line it follows (a Conjurer reads as a
// Wizard), so every world's Sorcerer promotion quests take a Summoner (docs/plans/SUMMONER_IMPLEMENTATION.md).
std::string scriptClassName(const Party *pParty, const Character &member)
{
    const ClassSkillTable *pClassSkillTable = pParty != nullptr ? pParty->classSkillTable() : nullptr;
    return pClassSkillTable != nullptr ? pClassSkillTable->promotionLineClassName(member.className) : member.className;
}

// The class a script's class change gives a member (ClassSkillTable::promotionTargetClassName); nullopt refuses it.
std::optional<std::string> scriptClassChange(const Party *pParty, const Character &member, const std::string &className)
{
    const ClassSkillTable *pClassSkillTable = pParty != nullptr ? pParty->classSkillTable() : nullptr;
    return pClassSkillTable != nullptr ? pClassSkillTable->promotionTargetClassName(member.className, className)
                                       : std::optional<std::string>(className);
}

std::optional<std::string> tableBackedClassNameForId(const Party *pParty, uint32_t classId)
{
    const ClassSkillTable *pClassSkillTable = pParty != nullptr ? pParty->classSkillTable() : nullptr;

    if (pClassSkillTable != nullptr)
    {
        const std::optional<std::string> className = pClassSkillTable->classNameForId(classId);

        if (className)
        {
            return className;
        }
    }

    return classNameForMm8ClassId(classId);
}

std::optional<std::string> luaClassNameArgument(lua_State *pLuaState, int argumentIndex)
{
    const Party *pParty = readableParty(pLuaState);

    if (lua_isinteger(pLuaState, argumentIndex))
    {
        return tableBackedClassNameForId(pParty, static_cast<uint32_t>(lua_tointeger(pLuaState, argumentIndex)));
    }

    if (lua_type(pLuaState, argumentIndex) == LUA_TSTRING)
    {
        const char *pClassName = lua_tostring(pLuaState, argumentIndex);
        const std::string className = canonicalClassName(pClassName != nullptr ? pClassName : "");
        return !className.empty() ? std::optional<std::string>(className) : std::nullopt;
    }

    return std::nullopt;
}

std::vector<size_t> resolvePortraitFxTargetMemberIndices(const Party *pParty, const std::vector<size_t> &targetMemberIndices)
{
    if (pParty == nullptr || pParty->members().empty())
    {
        return {};
    }

    if (!targetMemberIndices.empty())
    {
        return targetMemberIndices;
    }

    return {pParty->activeMemberIndex()};
}

std::optional<SoundId> soundIdForPortraitFxEvent(PortraitFxEventKind kind)
{
    switch (kind)
    {
        case PortraitFxEventKind::AutoNote:
        case PortraitFxEventKind::QuestComplete:
        case PortraitFxEventKind::StatIncrease:
        case PortraitFxEventKind::StatBaseIncrease:
            return SoundId::Quest;

        case PortraitFxEventKind::AwardGain:
            return SoundId::Chimes;

        case PortraitFxEventKind::StatDecrease:
        case PortraitFxEventKind::Disease:
        case PortraitFxEventKind::None:
            return std::nullopt;
    }

    return std::nullopt;
}

bool shouldQueueQuestBitFx(const Party *pParty, uint32_t qbitId, int32_t previousValue, int32_t newValue)
{
    if (pParty == nullptr || (previousValue != 0) == (newValue != 0))
    {
        return false;
    }

    const JournalQuestTable *pQuestTable = pParty->journalQuestTable();
    return pQuestTable != nullptr
        && pQuestTable->qbitChangeRevealsQuest(qbitId, previousValue != 0, newValue != 0, *pParty);
}

std::optional<SpeechId> speechIdForLegacyFaceAnimationId(uint32_t faceAnimationId)
{
    switch (faceAnimationId)
    {
        case 1:
            return SpeechId::KillWeakEnemy;
        case 2:
            return SpeechId::KillStrongEnemy;
        case 3:
            return SpeechId::StoreClosed;
        case 4:
            return SpeechId::DisarmTrap;
        case 5:
            return SpeechId::TrapExploded;
        case 7:
            return SpeechId::IdentifyWeakItem;
        case 8:
            return SpeechId::IdentifyGreatItem;
        case 9:
            return SpeechId::IdentifyFailItem;
        case 10:
            return SpeechId::RepairSuccess;
        case 11:
            return SpeechId::RepairFail;
        case 12:
            return SpeechId::SetQuickSpell;
        case 13:
            return SpeechId::CantRestHere;
        case 14:
            return SpeechId::SkillIncreased;
        case 15:
            return SpeechId::InventoryRoom;
        case 16:
            return SpeechId::PotionSuccess;
        case 17:
            return SpeechId::PotionFail;
        case 18:
            return SpeechId::DoorLocked;
        case 20:
            return SpeechId::CantLearnSpell;
        case 21:
            return SpeechId::LearnSpell;
        case 22:
            return SpeechId::HelloDay;
        case 23:
            return SpeechId::HelloEvening;
        case 24:
            return SpeechId::DamageMinor;
        case 27:
            return SpeechId::Poisoned;
        case 29:
            return SpeechId::Insane;
        case 30:
            return SpeechId::Cursed;
        case 31:
            return SpeechId::Drunk;
        case 33:
            return SpeechId::Dying;
        case 36:
            return SpeechId::DrinkPotion;
        case 38:
            return SpeechId::NotEnoughGold;
        case 39:
            return SpeechId::CantEquip;
        case 44:
            return SpeechId::DamagedParty;
        case 45:
            return SpeechId::Tired;
        case 46:
            return SpeechId::EnterDungeon;
        case 47:
            return SpeechId::LeaveDungeon;
        case 48:
            return SpeechId::DamageMajor;
        case 49:
            return SpeechId::CastSpell;
        case 50:
            return SpeechId::Shoot;
        case 51:
            return SpeechId::AttackHit;
        case 52:
            return SpeechId::AttackMiss;
        case 53:
            return SpeechId::Beg;
        case 54:
            return SpeechId::BegFail;
        case 55:
            return SpeechId::Threat;
        case 56:
            return SpeechId::ThreatFail;
        case 57:
            return SpeechId::Bribe;
        case 58:
            return SpeechId::BribeFail;
        case 59:
            return SpeechId::NpcDontTalk;
        case 60:
            return SpeechId::FoundItem;
        case 61:
            return SpeechId::HireNpc;
        case 65:
            return SpeechId::Yell;
        case 66:
            return SpeechId::Falling;
        case 67:
            return SpeechId::TavernPacksFull;
        case 68:
            return SpeechId::TavernDrink;
        case 69:
            return SpeechId::TavernGotDrunk;
        case 70:
            return SpeechId::TavernTip;
        case 71:
            return SpeechId::TravelHorse;
        case 72:
            return SpeechId::TravelBoat;
        case 73:
            return SpeechId::ShopIdentify;
        case 74:
            return SpeechId::ShopRepair;
        case 75:
            return SpeechId::ShopItemBought;
        case 76:
            return SpeechId::AlreadyIdentified;
        case 77:
            return SpeechId::ItemSold;
        case 78:
            return SpeechId::SkillLearned;
        case 79:
            return SpeechId::WrongShop;
        case 80:
            return SpeechId::ShopRude;
        case 81:
            return SpeechId::BankDeposit;
        case 82:
            return SpeechId::TempleHeal;
        case 83:
            return SpeechId::TempleDonate;
        case 84:
            return SpeechId::HelloHouse;
        case 85:
            return SpeechId::SkillMasteryIncreased;
        case 86:
            return SpeechId::JoinedGuild;
        case 87:
            return SpeechId::LevelUp;
        case 91:
            return SpeechId::StatBonusIncreased;
        case 92:
            return SpeechId::StatBaseIncreased;
        case 93:
            return SpeechId::QuestGot;
        case 96:
            return SpeechId::AwardGot;
        case 98:
            return SpeechId::AfraidSilent;
        case 99:
            return SpeechId::CheatedDeath;
        case 100:
            return SpeechId::InPrison;
        case 102:
            return SpeechId::SelectCharacter;
        case 103:
            return SpeechId::Awaken;
        case 104:
            return SpeechId::IdentifyMonsterWeak;
        case 105:
            return SpeechId::IdentifyMonsterBig;
        case 106:
            return SpeechId::IdentifyMonsterFail;
        case 107:
            return SpeechId::LastPersonStanding;
        case 108:
            return SpeechId::Hungry;
        case 109:
            return SpeechId::DeathBlow;

        default:
            return std::nullopt;
    }
}

void queuePortraitFxRequest(
    EventRuntimeState &runtimeState,
    PortraitFxEventKind kind,
    const Party *pParty,
    const std::vector<size_t> &targetMemberIndices)
{
    if (kind == PortraitFxEventKind::None)
    {
        return;
    }

    const std::vector<size_t> memberIndices = resolvePortraitFxTargetMemberIndices(pParty, targetMemberIndices);

    if (memberIndices.empty())
    {
        return;
    }

    for (EventRuntimeState::PortraitFxRequest &request : runtimeState.portraitFxRequests)
    {
        if (request.kind != kind)
        {
            continue;
        }

        for (size_t memberIndex : memberIndices)
        {
            if (std::find(request.memberIndices.begin(), request.memberIndices.end(), memberIndex)
                == request.memberIndices.end())
            {
                request.memberIndices.push_back(memberIndex);
            }
        }

        return;
    }

    EventRuntimeState::PortraitFxRequest request = {};
    request.kind = kind;
    request.memberIndices = memberIndices;
    runtimeState.portraitFxRequests.push_back(std::move(request));

    if (const std::optional<SoundId> soundId = soundIdForPortraitFxEvent(kind))
    {
        const uint32_t rawSoundId = static_cast<uint32_t>(*soundId);
        const bool alreadyQueued = std::any_of(
            runtimeState.pendingSounds.begin(),
            runtimeState.pendingSounds.end(),
            [rawSoundId](const EventRuntimeState::PendingSound &sound)
            {
                return sound.kind == EventRuntimeState::PendingSound::Kind::PlayOneShot
                    && !sound.positional
                    && sound.soundScope == SoundScope::Engine
                    && sound.soundId == rawSoundId;
            });

        if (alreadyQueued)
        {
            return;
        }

        EventRuntimeState::PendingSound sound = {};
        sound.soundId = rawSoundId;
        sound.positional = false;
        runtimeState.pendingSounds.push_back(sound);
    }
}

std::optional<std::string> permanentVariableDisplayName(uint32_t rawId)
{
    switch (static_cast<EvtVariable>(rawId))
    {
        case EvtVariable::BaseMight: return std::string(Engine::trNoop("Might"));
        case EvtVariable::BaseIntellect: return std::string(Engine::trNoop("Intellect"));
        case EvtVariable::BasePersonality: return std::string(Engine::trNoop("Personality"));
        case EvtVariable::BaseEndurance: return std::string(Engine::trNoop("Endurance"));
        case EvtVariable::BaseSpeed: return std::string(Engine::trNoop("Speed"));
        case EvtVariable::BaseAccuracy: return std::string(Engine::trNoop("Accuracy"));
        case EvtVariable::BaseLuck: return std::string(Engine::trNoop("Luck"));
        case EvtVariable::FireResistance: return std::string(Engine::trNoop("Fire Resistance"));
        case EvtVariable::AirResistance: return std::string(Engine::trNoop("Air Resistance"));
        case EvtVariable::WaterResistance: return std::string(Engine::trNoop("Water Resistance"));
        case EvtVariable::EarthResistance: return std::string(Engine::trNoop("Earth Resistance"));
        case EvtVariable::SpiritResistance: return std::string(Engine::trNoop("Spirit Resistance"));
        case EvtVariable::MindResistance: return std::string(Engine::trNoop("Mind Resistance"));
        case EvtVariable::BodyResistance: return std::string(Engine::trNoop("Body Resistance"));
        case EvtVariable::LightResistance: return std::string(Engine::trNoop("Light Resistance"));
        case EvtVariable::DarkResistance: return std::string(Engine::trNoop("Dark Resistance"));
        case EvtVariable::MagicResistance: return std::string(Engine::trNoop("Magic Resistance"));
        case EvtVariable::PhysicalResistance: return std::string(Engine::trNoop("Physical Resistance"));
        default: return std::nullopt;
    }
}

std::optional<std::string> formatPermanentVariableStatusText(uint32_t rawId, int32_t delta)
{
    if (delta <= 0)
    {
        return std::nullopt;
    }

    const std::optional<std::string> name = permanentVariableDisplayName(rawId);

    if (!name)
    {
        return std::nullopt;
    }

    return Engine::tr("{stat} +{amount} (Permanent)", {{"stat", Engine::tr(*name)}, {"amount", delta}});
}

void queuePermanentVariableStatusMessage(
    EventRuntimeState &runtimeState,
    uint32_t rawId,
    int32_t delta,
    size_t repeatCount
)
{
    const std::optional<std::string> text = formatPermanentVariableStatusText(rawId, delta);

    if (!text)
    {
        return;
    }

    const size_t count = std::max<size_t>(1, repeatCount);

    for (size_t i = 0; i < count; ++i)
    {
        runtimeState.statusMessages.push_back(*text);
    }
}

Character *resolveCharacterForVariableWrite(Party *pParty, const std::optional<size_t> &memberIndex)
{
    if (pParty == nullptr || !memberIndex.has_value())
    {
        return nullptr;
    }

    return pParty->member(*memberIndex);
}

const Character *resolveCharacterForVariableRead(const Party *pParty, const std::optional<size_t> &memberIndex)
{
    if (pParty == nullptr || !memberIndex.has_value())
    {
        return nullptr;
    }

    return pParty->member(*memberIndex);
}

bool removeInventoryItemFromTargets(Party &party, const std::vector<size_t> &targetMemberIndices, uint32_t objectDescriptionId)
{
    for (size_t memberIndex : targetMemberIndices)
    {
        if (party.removeItemFromMember(memberIndex, objectDescriptionId))
        {
            return true;
        }
    }

    return false;
}

void normalizeItemRange(uint32_t &minimumItemId, uint32_t &maximumItemId)
{
    if (maximumItemId < minimumItemId)
    {
        std::swap(minimumItemId, maximumItemId);
    }
}

int32_t inventoryItemCountInRange(
    const EventRuntimeState &runtimeState,
    const Party *pParty,
    uint32_t minimumItemId,
    uint32_t maximumItemId,
    const std::optional<size_t> &memberIndex)
{
    normalizeItemRange(minimumItemId, maximumItemId);

    int32_t totalCount = 0;

    for (uint32_t itemId = minimumItemId; itemId <= maximumItemId; ++itemId)
    {
        totalCount += EventRuntime::getInventoryItemCount(runtimeState, pParty, itemId, memberIndex);

        if (itemId == std::numeric_limits<uint32_t>::max())
        {
            break;
        }
    }

    return totalCount;
}

void appendRemovedInventoryItemsInRange(
    EventRuntimeState &runtimeState,
    const Party *pParty,
    uint32_t minimumItemId,
    uint32_t maximumItemId,
    uint32_t quantity)
{
    normalizeItemRange(minimumItemId, maximumItemId);

    uint32_t remainingQuantity = quantity;

    for (uint32_t itemId = minimumItemId; itemId <= maximumItemId && remainingQuantity > 0; ++itemId)
    {
        int32_t itemCount = EventRuntime::getInventoryItemCount(runtimeState, pParty, itemId, std::nullopt);

        // Only the packs give up items to a range: the cursor's item is taken by a single item's Subtract.
        if (pParty != nullptr && pParty->heldItemIdForQueries() == itemId)
        {
            itemCount = std::max(0, itemCount - 1);
        }

        while (itemCount > 0 && remainingQuantity > 0)
        {
            runtimeState.removedItemIds.push_back(itemId);
            --itemCount;
            --remainingQuantity;
        }

        if (itemId == std::numeric_limits<uint32_t>::max())
        {
            break;
        }
    }
}

std::optional<CharacterCondition> conditionForEvtVariable(EvtVariable variableId)
{
    switch (variableId)
    {
        case EvtVariable::Cursed: return CharacterCondition::Cursed;
        case EvtVariable::Weak: return CharacterCondition::Weak;
        case EvtVariable::Asleep: return CharacterCondition::Asleep;
        case EvtVariable::Afraid: return CharacterCondition::Fear;
        case EvtVariable::Drunk: return CharacterCondition::Drunk;
        case EvtVariable::Insane: return CharacterCondition::Insane;
        case EvtVariable::PoisonedGreen: return CharacterCondition::PoisonWeak;
        case EvtVariable::DiseasedGreen: return CharacterCondition::DiseaseWeak;
        case EvtVariable::PoisonedYellow: return CharacterCondition::PoisonMedium;
        case EvtVariable::DiseasedYellow: return CharacterCondition::DiseaseMedium;
        case EvtVariable::PoisonedRed: return CharacterCondition::PoisonSevere;
        case EvtVariable::DiseasedRed: return CharacterCondition::DiseaseSevere;
        case EvtVariable::Paralyzed: return CharacterCondition::Paralyzed;
        case EvtVariable::Unconscious: return CharacterCondition::Unconscious;
        case EvtVariable::Dead: return CharacterCondition::Dead;
        case EvtVariable::Stoned: return CharacterCondition::Petrified;
        case EvtVariable::Eradicated: return CharacterCondition::Eradicated;
        default: return std::nullopt;
    }
}

bool isPoisonOrDiseaseCondition(CharacterCondition condition)
{
    return condition == CharacterCondition::PoisonWeak
        || condition == CharacterCondition::PoisonMedium
        || condition == CharacterCondition::PoisonSevere
        || condition == CharacterCondition::DiseaseWeak
        || condition == CharacterCondition::DiseaseMedium
        || condition == CharacterCondition::DiseaseSevere;
}

std::optional<std::string> skillNameForEvtVariable(EvtVariable variableId)
{
    switch (variableId)
    {
        case EvtVariable::StaffSkill: return "Staff";
        case EvtVariable::SwordSkill: return "Sword";
        case EvtVariable::DaggerSkill: return "Dagger";
        case EvtVariable::AxeSkill: return "Axe";
        case EvtVariable::SpearSkill: return "Spear";
        case EvtVariable::BowSkill: return "Bow";
        case EvtVariable::MaceSkill: return "Mace";
        case EvtVariable::BlasterSkill: return "Blaster";
        case EvtVariable::ShieldSkill: return "Shield";
        case EvtVariable::LeatherSkill: return "LeatherArmor";
        case EvtVariable::ChainSkill: return "ChainArmor";
        case EvtVariable::PlateSkill: return "PlateArmor";
        case EvtVariable::FireSkill: return "FireMagic";
        case EvtVariable::AirSkill: return "AirMagic";
        case EvtVariable::WaterSkill: return "WaterMagic";
        case EvtVariable::EarthSkill: return "EarthMagic";
        case EvtVariable::SpiritSkill: return "SpiritMagic";
        case EvtVariable::MindSkill: return "MindMagic";
        case EvtVariable::BodySkill: return "BodyMagic";
        case EvtVariable::LightSkill: return "LightMagic";
        case EvtVariable::DarkSkill: return "DarkMagic";
        case EvtVariable::IdentifyItemSkill: return "IdentifyItem";
        case EvtVariable::MerchantSkill: return "Merchant";
        case EvtVariable::RepairSkill: return "RepairItem";
        case EvtVariable::BodybuildingSkill: return "Bodybuilding";
        case EvtVariable::MeditationSkill: return "Meditation";
        case EvtVariable::PerceptionSkill: return "Perception";
        case EvtVariable::DiplomacySkill: return "Diplomacy";
        case EvtVariable::ThieverySkill: return "Thievery";
        case EvtVariable::DisarmTrapSkill: return "DisarmTraps";
        case EvtVariable::DodgeSkill: return "Dodging";
        case EvtVariable::UnarmedSkill: return "Unarmed";
        case EvtVariable::IdentifyMonsterSkill: return "IdentifyMonster";
        case EvtVariable::ArmsmasterSkill: return "Armsmaster";
        case EvtVariable::StealingSkill: return "Stealing";
        case EvtVariable::AlchemySkill: return "Alchemy";
        case EvtVariable::LearningSkill: return "Learning";
        case EvtVariable::EnergyGunsSkill: return "EnergyGuns";
        case EvtVariable::EnergyBladesSkill: return "EnergyBlades";
        case EvtVariable::ShieldTechSkill: return "ShieldTech";
        case EvtVariable::HackingSkill: return "Hacking";
        // Implants exist only with a world that provides them: without, the variable names no skill.
        case EvtVariable::ImplantsSkill:
            return implantsAvailable() ? std::optional<std::string>("Implants") : std::nullopt;
        default: return std::nullopt;
    }
}

SkillMastery masteryFromJoinedValue(uint16_t joinedValue)
{
    if ((joinedValue & static_cast<uint16_t>(EvtSkillJoinedMask::Master)) != 0)
    {
        return SkillMastery::Grandmaster;
    }

    if ((joinedValue & static_cast<uint16_t>(EvtSkillJoinedMask::Expert)) != 0)
    {
        return SkillMastery::Master;
    }

    if ((joinedValue & static_cast<uint16_t>(EvtSkillJoinedMask::Normal)) != 0)
    {
        return SkillMastery::Expert;
    }

    return (joinedValue & static_cast<uint16_t>(EvtSkillJoinedMask::Level)) != 0
        ? SkillMastery::Normal
        : SkillMastery::None;
}

uint16_t joinedSkillValue(uint32_t level, SkillMastery mastery)
{
    uint16_t joinedValue = static_cast<uint16_t>(
        std::min<uint32_t>(level, static_cast<uint16_t>(EvtSkillJoinedMask::Level)));

    switch (mastery)
    {
        case SkillMastery::Expert:
            joinedValue |= static_cast<uint16_t>(EvtSkillJoinedMask::Normal);
            break;

        case SkillMastery::Master:
            joinedValue |= static_cast<uint16_t>(EvtSkillJoinedMask::Expert);
            break;

        case SkillMastery::Grandmaster:
            joinedValue |= static_cast<uint16_t>(EvtSkillJoinedMask::Master);
            break;

        case SkillMastery::Normal:
        case SkillMastery::None:
        default:
            break;
    }

    return joinedValue;
}

EvtSeason currentSeasonFromRuntimeState(const EventRuntimeState &runtimeState)
{
    const int currentDayOfYear = std::max(1, currentGameMinutesFromRuntimeState(runtimeState) / (60 * 24));
    const int monthIndex = (resolveMonthFromDayOfYear(currentDayOfYear) - 1) % 12;

    if (monthIndex <= 2)
    {
        return EvtSeason::Spring;
    }

    if (monthIndex <= 5)
    {
        return EvtSeason::Summer;
    }

    if (monthIndex <= 8)
    {
        return EvtSeason::Autumn;
    }

    return EvtSeason::Winter;
}

// The rolls of events (RandomJump, RandomBetween, random GiveItem and SummonRandomItem): a SplitMix64 stream seeded
// from the system's random source on the first roll after a map loads, as MM6-MM8 roll with rand() seeded at start.
// The state is not saved, so the loot of a fire, heap or smith differs between games and between reloads. A test sets
// eventRandomState to a nonzero value for a fixed sequence.
uint32_t nextEventRandom(EventRuntimeState &runtimeState)
{
    while (runtimeState.eventRandomState == 0)
    {
        std::random_device randomDevice;
        runtimeState.eventRandomState = (uint64_t(randomDevice()) << 32) ^ randomDevice();
    }

    runtimeState.eventRandomState += 0x9e3779b97f4a7c15ull;
    uint64_t mixed = runtimeState.eventRandomState;
    mixed = (mixed ^ (mixed >> 30)) * 0xbf58476d1ce4e5b9ull;
    mixed = (mixed ^ (mixed >> 27)) * 0x94d049bb133111ebull;
    mixed ^= mixed >> 31;
    return uint32_t(mixed >> 32);
}

std::optional<PortraitId> eventPortraitId(uint32_t rawPortraitId)
{
    if (rawPortraitId == 0)
    {
        return std::nullopt;
    }

    const PortraitId portraitId = static_cast<PortraitId>(rawPortraitId);
    return portraitId == PortraitId::Invalid ? std::nullopt : std::optional<PortraitId>(portraitId);
}

uint32_t eventReferenceId(lua_Integer rawId)
{
    if (rawId < 0)
    {
        const int64_t signedId = static_cast<int64_t>(rawId);
        const uint64_t magnitude = static_cast<uint64_t>(-(signedId + 1)) + 1;
        return static_cast<uint32_t>(magnitude);
    }

    const uint64_t unsignedId = static_cast<uint64_t>(rawId);

    if (unsignedId > static_cast<uint64_t>(std::numeric_limits<int32_t>::max())
        && unsignedId <= static_cast<uint64_t>(std::numeric_limits<uint32_t>::max()))
    {
        const int64_t signedId = static_cast<int64_t>(unsignedId) -
            (static_cast<int64_t>(std::numeric_limits<uint32_t>::max()) + 1);
        return static_cast<uint32_t>(signedId < 0 ? -signedId : signedId);
    }

    return static_cast<uint32_t>(rawId);
}

std::string damageStatusForEvtVariable(const std::vector<size_t> &targetMemberIndices)
{
    return targetMemberIndices.size() > 1 ? "event damaged party" : "event damaged member";
}

void queuePendingSound(
    EventRuntimeState &runtimeState,
    uint32_t soundId,
    int32_t x,
    int32_t y,
    bool positional)
{
    if (soundId == 0)
    {
        return;
    }

    EventRuntimeState::PendingSound request = {};
    request.soundId = soundId;
    request.soundScope = soundId >= 30000 ? SoundScope::World : SoundScope::Engine;
    request.x = x;
    request.y = y;
    request.positional = positional;
    runtimeState.pendingSounds.push_back(std::move(request));
}

void queuePendingSoundOnce(
    EventRuntimeState &runtimeState,
    uint32_t soundId,
    int32_t x,
    int32_t y,
    bool positional)
{
    if (!positional)
    {
        const SoundScope soundScope = soundId >= 30000 ? SoundScope::World : SoundScope::Engine;
        const bool alreadyQueued = std::any_of(
            runtimeState.pendingSounds.begin(),
            runtimeState.pendingSounds.end(),
            [soundId, soundScope](const EventRuntimeState::PendingSound &sound)
            {
                return sound.kind == EventRuntimeState::PendingSound::Kind::PlayOneShot
                    && !sound.positional
                    && sound.soundScope == soundScope
                    && sound.soundId == soundId;
            });

        if (alreadyQueued)
        {
            return;
        }
    }

    queuePendingSound(runtimeState, soundId, x, y, positional);
}

void queuePendingSoundByName(
    EventRuntimeState &runtimeState,
    const std::string &soundName,
    int32_t x,
    int32_t y,
    int32_t z,
    bool positional)
{
    if (soundName.empty())
    {
        return;
    }

    EventRuntimeState::PendingSound request = {};
    request.soundScope = SoundScope::World;
    request.soundName = soundName;
    request.x = x;
    request.y = y;
    request.z = z;
    request.positional = positional;
    request.hasExplicitZ = positional;
    runtimeState.pendingSounds.push_back(std::move(request));
}

std::optional<std::string> skillNameForCheckSkillArgument(uint32_t rawSkillId)
{
    switch (rawSkillId)
    {
        case 29:
        case 31:
            return "Perception";
        case 33:
            return "DisarmTraps";
        default:
            break;
    }

    return skillNameForEvtVariable(static_cast<EvtVariable>(rawSkillId));
}

int masteryEffectiveMultiplier(SkillMastery mastery)
{
    switch (mastery)
    {
        case SkillMastery::Expert: return 2;
        case SkillMastery::Master: return 3;
        case SkillMastery::Grandmaster: return 5;
        case SkillMastery::Normal: return 1;
        case SkillMastery::None:
        default:
            return 0;
    }
}

int characterEffectiveSkillCheckValue(const Character &member, const std::string &skillName)
{
    if (skillName == "Perception")
    {
        return GameMechanics::resolveCharacterPerceptionValue(member);
    }

    if (skillName == "DisarmTraps")
    {
        return GameMechanics::resolveCharacterDisarmTrapValue(member);
    }

    if (!GameMechanics::canAct(member))
    {
        return 0;
    }

    const CharacterSkill *pSkill = member.findSkill(skillName);

    if (pSkill == nullptr || pSkill->level == 0 || pSkill->mastery == SkillMastery::None)
    {
        return 0;
    }

    return static_cast<int>(pSkill->level) * masteryEffectiveMultiplier(pSkill->mastery);
}

bool characterMeetsSkillCheck(
    const Character &member,
    const std::string &skillName,
    uint32_t rawMastery,
    uint32_t level)
{
    const CharacterSkill *pSkill = member.findSkill(skillName);

    if (pSkill == nullptr)
    {
        return false;
    }

    if (rawMastery == 0)
    {
        return characterEffectiveSkillCheckValue(member, skillName) >= static_cast<int>(level);
    }

    const SkillMastery mastery = normalizeCheckSkillMastery(rawMastery);
    return pSkill->mastery >= mastery
        && characterEffectiveSkillCheckValue(member, skillName) >= static_cast<int>(level);
}

bool characterHasLearnedSkill(const Character &member, const std::string &skillName)
{
    const CharacterSkill *pSkill = member.findSkill(skillName);
    return pSkill != nullptr && pSkill->level > 0 && pSkill->mastery != SkillMastery::None;
}

// Sets a canonical skill to the level and mastery, or removes it when either is zero; returns whether the member
// learned the skill by it.
bool setCharacterSkillValue(
    Party *pParty,
    Character &member,
    const std::string &skillName,
    uint32_t level,
    SkillMastery mastery)
{
    const ClassMultiplierTable *pClassMultiplierTable = pParty != nullptr ? pParty->classMultiplierTable() : nullptr;
    // Implants' level and mastery decide what the fitted implants give: their bonuses are rebuilt at once.
    const auto rebuildImplants = [pParty, &skillName]()
    {
        if (pParty != nullptr && skillName == "Implants")
        {
            pParty->rebuildMagicalBonusesFromBuffs();
        }
    };

    if (level == 0 || mastery == SkillMastery::None)
    {
        member.skills.erase(skillName);
        GameMechanics::refreshCharacterBaseResources(member, false, pClassMultiplierTable);
        rebuildImplants();
        return false;
    }

    const bool hadLearnedSkill = characterHasLearnedSkill(member, skillName);
    CharacterSkill &skill = member.skills[skillName];
    skill.name = skillName;
    skill.level = level;
    skill.mastery = mastery;
    GameMechanics::refreshCharacterBaseResources(member, false, pClassMultiplierTable);
    rebuildImplants();
    return !hadLearnedSkill;
}

SkillMastery normalizeCheckSkillMastery(uint32_t rawMastery)
{
    switch (rawMastery)
    {
        case 1: return SkillMastery::Expert;
        case 2: return SkillMastery::Master;
        default: return SkillMastery::Grandmaster;
    }
}

int resolveCharacterAge(const Character &member)
{
    return GameMechanics::characterAge(member);
}

int resolveMonthFromDayOfYear(int dayOfYear)
{
    const int normalizedDayOfYear = std::max(1, dayOfYear);
    return ((normalizedDayOfYear - 1) / OeDaysPerMonth) + 1;
}

int currentGameMinutesFromRuntimeState(const EventRuntimeState &runtimeState)
{
    const auto hourIt = runtimeState.variables.find(static_cast<uint32_t>(EvtVariable::Hour));
    const auto dayIt = runtimeState.variables.find(static_cast<uint32_t>(EvtVariable::DayOfYear));
    const int hour = hourIt != runtimeState.variables.end() ? std::max(0, hourIt->second) : 0;
    const int dayOfYear = dayIt != runtimeState.variables.end() ? std::max(1, dayIt->second) : 1;
    return ((dayOfYear - 1) * 24 + hour) * 60;
}

float conditionStartGameMinutes(
    const EventRuntimeState &runtimeState,
    const ISceneEventContext *pSceneEventContext)
{
    if (pSceneEventContext != nullptr)
    {
        return std::max(0.0f, pSceneEventContext->currentGameMinutes());
    }

    return static_cast<float>(currentGameMinutesFromRuntimeState(runtimeState));
}

bool isTradingTriangleBuyTopic(uint16_t topicId)
{
    switch (topicId)
    {
        case 250:
        case 252:
        case 254:
        case 256:
        case 258:
        case 260:
        case 262:
        case 264:
        case 266:
            return true;

        default:
            return false;
    }
}

int resolveCharacterBaseArmorClass(const Character &member, const Party *pParty)
{
    if (pParty == nullptr)
    {
        return member.armorClassModifier;
    }

    const CharacterSheetSummary summary = GameMechanics::buildCharacterSheetSummary(
        member,
        pParty->itemTable(),
        pParty->standardItemEnchantTable(),
        pParty->specialItemEnchantTable());
    return summary.armorClass.base + member.armorClassModifier;
}

int resolveCharacterActualArmorClass(const Character &member, const Party *pParty)
{
    if (pParty == nullptr)
    {
        return member.armorClassModifier;
    }

    const CharacterSheetSummary summary = GameMechanics::buildCharacterSheetSummary(
        member,
        pParty->itemTable(),
        pParty->standardItemEnchantTable(),
        pParty->specialItemEnchantTable());
    return summary.armorClass.actual + member.armorClassModifier;
}

int resolveCharacterMajorConditionValue(const Character &member)
{
    for (int conditionIndex = static_cast<int>(CharacterCondition::Eradicated);
         conditionIndex >= static_cast<int>(CharacterCondition::Cursed);
         --conditionIndex)
    {
        if (member.conditions.test(static_cast<size_t>(conditionIndex)))
        {
            return conditionIndex;
        }
    }

    return 0;
}

bool activePartyHasRosterMember(const Party *pParty, uint32_t rosterId)
{
    if (pParty == nullptr || rosterId == 0)
    {
        return false;
    }

    for (const Character &member : pParty->members())
    {
        if (member.rosterId == rosterId)
        {
            return true;
        }
    }

    return false;
}

int32_t readCharacterVariableValue(const Character &member, uint32_t rawId)
{
    switch (static_cast<EvtVariable>(rawId & 0xFFFFu))
    {
        case EvtVariable::MightBonus:
        case EvtVariable::ActualMight:
            return member.temporaryEventBonuses.might;

        case EvtVariable::IntellectBonus:
        case EvtVariable::ActualIntellect:
            return member.temporaryEventBonuses.intellect;

        case EvtVariable::PersonalityBonus:
        case EvtVariable::ActualPersonality:
            return member.temporaryEventBonuses.personality;

        case EvtVariable::EnduranceBonus:
        case EvtVariable::ActualEndurance:
            return member.temporaryEventBonuses.endurance;

        case EvtVariable::SpeedBonus:
        case EvtVariable::ActualSpeed:
            return member.temporaryEventBonuses.speed;

        case EvtVariable::AccuracyBonus:
        case EvtVariable::ActualAccuracy:
            return member.temporaryEventBonuses.accuracy;

        case EvtVariable::LuckBonus:
        case EvtVariable::ActualLuck:
            return member.temporaryEventBonuses.luck;

        case EvtVariable::BaseMight:
            return static_cast<int32_t>(member.might);

        case EvtVariable::BaseIntellect:
            return static_cast<int32_t>(member.intellect);

        case EvtVariable::BasePersonality:
            return static_cast<int32_t>(member.personality);

        case EvtVariable::BaseEndurance:
            return static_cast<int32_t>(member.endurance);

        case EvtVariable::BaseSpeed:
            return static_cast<int32_t>(member.speed);

        case EvtVariable::BaseAccuracy:
            return static_cast<int32_t>(member.accuracy);

        case EvtVariable::BaseLuck:
            return static_cast<int32_t>(member.luck);

        case EvtVariable::FireResistance:
            return member.baseResistances.fire;

        case EvtVariable::AirResistance:
            return member.baseResistances.air;

        case EvtVariable::WaterResistance:
            return member.baseResistances.water;

        case EvtVariable::EarthResistance:
            return member.baseResistances.earth;

        case EvtVariable::SpiritResistance:
            return member.baseResistances.spirit;

        case EvtVariable::MindResistance:
            return member.baseResistances.mind;

        case EvtVariable::BodyResistance:
            return member.baseResistances.body;

        case EvtVariable::LightResistance:
            return member.baseResistances.light;

        case EvtVariable::DarkResistance:
            return member.baseResistances.dark;

        case EvtVariable::PhysicalResistance:
            return member.baseResistances.physical;

        case EvtVariable::MagicResistance:
            return member.baseResistances.magic;

        case EvtVariable::FireResistanceBonus:
            return member.temporaryEventBonuses.resistances.fire;

        case EvtVariable::AirResistanceBonus:
            return member.temporaryEventBonuses.resistances.air;

        case EvtVariable::WaterResistanceBonus:
            return member.temporaryEventBonuses.resistances.water;

        case EvtVariable::EarthResistanceBonus:
            return member.temporaryEventBonuses.resistances.earth;

        case EvtVariable::SpiritResistanceBonus:
            return member.temporaryEventBonuses.resistances.spirit;

        case EvtVariable::MindResistanceBonus:
            return member.temporaryEventBonuses.resistances.mind;

        case EvtVariable::BodyResistanceBonus:
            return member.temporaryEventBonuses.resistances.body;

        case EvtVariable::LightResistanceBonus:
            return member.temporaryEventBonuses.resistances.light;

        case EvtVariable::DarkResistanceBonus:
            return member.temporaryEventBonuses.resistances.dark;

        case EvtVariable::PhysicalResistanceBonus:
            return member.temporaryEventBonuses.resistances.physical;

        case EvtVariable::MagicResistanceBonus:
            return member.temporaryEventBonuses.resistances.magic;

        default: break;
    }

    return 0;
}

int32_t readCharacterActualStatValue(const Character &member, uint32_t rawId, const Party *pParty)
{
    return GameMechanics::resolveCharacterDisplayedActualPrimaryStat(
        member,
        rawId & 0xFFFFu,
        pParty != nullptr ? pParty->itemTable() : nullptr,
        pParty != nullptr ? pParty->standardItemEnchantTable() : nullptr,
        pParty != nullptr ? pParty->specialItemEnchantTable() : nullptr);
}

void writeCharacterVariableValue(Character &member, uint32_t rawId, int32_t value)
{
    // An event raises nothing above 255. What stands higher already (MAW's potions for good) it does not lower.
    const int clampedValue = std::clamp(value, 0, std::max(255, readCharacterVariableValue(member, rawId)));

    switch (static_cast<EvtVariable>(rawId & 0xFFFFu))
    {
        case EvtVariable::MightBonus:
        case EvtVariable::ActualMight:
            member.temporaryEventBonuses.might = clampedValue;
            return;

        case EvtVariable::IntellectBonus:
        case EvtVariable::ActualIntellect:
            member.temporaryEventBonuses.intellect = clampedValue;
            return;

        case EvtVariable::PersonalityBonus:
        case EvtVariable::ActualPersonality:
            member.temporaryEventBonuses.personality = clampedValue;
            return;

        case EvtVariable::EnduranceBonus:
        case EvtVariable::ActualEndurance:
            member.temporaryEventBonuses.endurance = clampedValue;
            return;

        case EvtVariable::SpeedBonus:
        case EvtVariable::ActualSpeed:
            member.temporaryEventBonuses.speed = clampedValue;
            return;

        case EvtVariable::AccuracyBonus:
        case EvtVariable::ActualAccuracy:
            member.temporaryEventBonuses.accuracy = clampedValue;
            return;

        case EvtVariable::LuckBonus:
        case EvtVariable::ActualLuck:
            member.temporaryEventBonuses.luck = clampedValue;
            return;

        case EvtVariable::BaseMight:
            member.might = clampedValue;
            return;

        case EvtVariable::BaseIntellect:
            member.intellect = clampedValue;
            return;

        case EvtVariable::BasePersonality:
            member.personality = clampedValue;
            return;

        case EvtVariable::BaseEndurance:
            member.endurance = clampedValue;
            return;

        case EvtVariable::BaseSpeed:
            member.speed = clampedValue;
            return;

        case EvtVariable::BaseAccuracy:
            member.accuracy = clampedValue;
            return;

        case EvtVariable::BaseLuck:
            member.luck = clampedValue;
            return;

        case EvtVariable::FireResistance:
            member.baseResistances.fire = clampedValue;
            return;

        case EvtVariable::AirResistance:
            member.baseResistances.air = clampedValue;
            return;

        case EvtVariable::WaterResistance:
            member.baseResistances.water = clampedValue;
            return;

        case EvtVariable::EarthResistance:
            member.baseResistances.earth = clampedValue;
            return;

        case EvtVariable::SpiritResistance:
            member.baseResistances.spirit = clampedValue;
            return;

        case EvtVariable::MindResistance:
            member.baseResistances.mind = clampedValue;
            return;

        case EvtVariable::BodyResistance:
            member.baseResistances.body = clampedValue;
            return;

        case EvtVariable::LightResistance:
            member.baseResistances.light = clampedValue;
            return;

        case EvtVariable::DarkResistance:
            member.baseResistances.dark = clampedValue;
            return;

        case EvtVariable::PhysicalResistance:
            member.baseResistances.physical = clampedValue;
            return;

        case EvtVariable::MagicResistance:
            member.baseResistances.magic = clampedValue;
            return;

        case EvtVariable::FireResistanceBonus:
            member.temporaryEventBonuses.resistances.fire = clampedValue;
            return;

        case EvtVariable::AirResistanceBonus:
            member.temporaryEventBonuses.resistances.air = clampedValue;
            return;

        case EvtVariable::WaterResistanceBonus:
            member.temporaryEventBonuses.resistances.water = clampedValue;
            return;

        case EvtVariable::EarthResistanceBonus:
            member.temporaryEventBonuses.resistances.earth = clampedValue;
            return;

        case EvtVariable::SpiritResistanceBonus:
            member.temporaryEventBonuses.resistances.spirit = clampedValue;
            return;

        case EvtVariable::MindResistanceBonus:
            member.temporaryEventBonuses.resistances.mind = clampedValue;
            return;

        case EvtVariable::BodyResistanceBonus:
            member.temporaryEventBonuses.resistances.body = clampedValue;
            return;

        case EvtVariable::LightResistanceBonus:
            member.temporaryEventBonuses.resistances.light = clampedValue;
            return;

        case EvtVariable::DarkResistanceBonus:
            member.temporaryEventBonuses.resistances.dark = clampedValue;
            return;

        case EvtVariable::PhysicalResistanceBonus:
            member.temporaryEventBonuses.resistances.physical = clampedValue;
            return;

        case EvtVariable::MagicResistanceBonus:
            member.temporaryEventBonuses.resistances.magic = clampedValue;
            return;

        default: break;
    }
}

int resolveCharacterEffectiveMaxHealth(const Character &member)
{
    return GameMechanics::calculateEffectiveCharacterMaxHealth(member);
}

int resolveCharacterEffectiveMaxSpellPoints(const Character &member)
{
    return GameMechanics::calculateEffectiveCharacterMaxSpellPoints(member);
}

int floorToInt(float value)
{
    return static_cast<int>(std::floor(value));
}

int32_t clockVariableValue(EvtVariable variableId, const ISceneEventContext &sceneEventContext)
{
    constexpr int MinutesPerDay = 24 * 60;
    const int totalMinutes = std::max(0, floorToInt(sceneEventContext.currentGameMinutes()));
    const int totalDays = totalMinutes / MinutesPerDay;

    switch (variableId)
    {
        case EvtVariable::Hour:
            return (totalMinutes / 60) % 24;
        case EvtVariable::DayOfYear:
            return (totalDays % OeDaysPerYear) + 1;
        case EvtVariable::DayOfWeek:
            return totalDays % OeDaysPerWeek;
        default:
            return 0;
    }
}

void syncTimeVariablesFromSceneContext(EventRuntimeState &runtimeState, const ISceneEventContext *pSceneEventContext)
{
    if (pSceneEventContext == nullptr)
    {
        return;
    }

    for (const EvtVariable variableId : {EvtVariable::Hour, EvtVariable::DayOfYear, EvtVariable::DayOfWeek})
    {
        runtimeState.variables[static_cast<uint32_t>(variableId)] =
            clockVariableValue(variableId, *pSceneEventContext);
    }
}

bool isClockVariable(EventRuntime::VariableKind kind)
{
    return kind == EventRuntime::VariableKind::Hour
        || kind == EventRuntime::VariableKind::DayOfYear
        || kind == EventRuntime::VariableKind::DayOfWeek;
}
}

EventRuntime::VariableRef EventRuntime::decodeVariable(uint64_t rawId)
{
    VariableRef variable = {};
    variable.rawId = static_cast<uint32_t>(rawId);
    variable.tag = static_cast<uint16_t>(rawId & 0xFFFF);
    variable.index = static_cast<uint32_t>(rawId >> 16);

    if (variable.tag == 0x013Cu)
    {
        variable.tag = static_cast<uint16_t>(EvtVariable::Invisible);
    }
    else if (variable.tag == 0x013Du)
    {
        variable.tag = static_cast<uint16_t>(EvtVariable::ItemEquipped);
    }

    const EvtVariable variableId = static_cast<EvtVariable>(variable.tag);

    if (variableId == EvtVariable::QBits)
    {
        variable.kind = VariableKind::QBits;
        variable.rawId = variable.index;
        return variable;
    }

    if (variableId == EvtVariable::Inventory)
    {
        variable.kind = VariableKind::Inventory;
        variable.rawId = variable.index;
        return variable;
    }

    if (variableId == EvtVariable::Awards)
    {
        variable.kind = VariableKind::Awards;
        return variable;
    }

    if (variableId == EvtVariable::Players)
    {
        variable.kind = VariableKind::Players;
        return variable;
    }

    if (variableId >= EvtVariable::MapPersistentVariableBegin && variableId <= EvtVariable::MapPersistentVariableEnd)
    {
        variable.kind = VariableKind::MapPersistent;
        variable.index = static_cast<uint32_t>(variableId)
            - static_cast<uint32_t>(EvtVariable::MapPersistentVariableBegin);
        variable.rawId = variable.index;
        return variable;
    }

    if (variableId >= EvtVariable::MapPersistentDecorVariableBegin
        && variableId <= EvtVariable::MapPersistentDecorVariableEnd)
    {
        variable.kind = VariableKind::DecorPersistent;
        variable.index = static_cast<uint32_t>(variableId)
            - static_cast<uint32_t>(EvtVariable::MapPersistentDecorVariableBegin);
        variable.rawId = variable.index;
        return variable;
    }

    if (variable.index != 0 && variableId == EvtVariable::IsIntellectMoreThanBase)
    {
        variable.kind = VariableKind::AutoNote;
        variable.rawId = rawId;
        return variable;
    }

    if (variable.index != 0 && variableId == EvtVariable::AutoNotes)
    {
        variable.kind = VariableKind::AutoNote;
        variable.rawId = rawId;
        return variable;
    }

    if (variable.index != 0 && variable.tag == 0x00E9u)
    {
        variable.kind = VariableKind::BoolFlag;
        variable.rawId = rawId;
        return variable;
    }

    if (variableId >= EvtVariable::HistoryBegin && variableId <= EvtVariable::HistoryEnd)
    {
        variable.kind = VariableKind::History;
        variable.rawId = static_cast<uint32_t>(variableId);
        variable.index = static_cast<uint32_t>(variableId)
            - static_cast<uint32_t>(EvtVariable::HistoryBegin) + 1;
        return variable;
    }

    switch (variableId)
    {
        case EvtVariable::Food:
        case EvtVariable::RandomFood:
            variable.kind = VariableKind::Food;
            break;

        case EvtVariable::AutoNotes:
            variable.kind = VariableKind::AutoNote;
            break;

        case EvtVariable::ClassId:
            variable.kind = VariableKind::ClassId;
            break;

        case EvtVariable::Experience:
            variable.kind = VariableKind::Experience;
            break;

        case EvtVariable::CurrentHealth:
            variable.kind = VariableKind::CurrentHealth;
            break;

        case EvtVariable::MaxHealth:
            variable.kind = VariableKind::MaxHealth;
            break;

        case EvtVariable::CurrentSpellPoints:
            variable.kind = VariableKind::CurrentSpellPoints;
            break;

        case EvtVariable::MaxSpellPoints:
            variable.kind = VariableKind::MaxSpellPoints;
            break;

        case EvtVariable::Hour:
            variable.kind = VariableKind::Hour;
            break;

        case EvtVariable::DayOfYear:
            variable.kind = VariableKind::DayOfYear;
            break;

        case EvtVariable::DayOfWeek:
            variable.kind = VariableKind::DayOfWeek;
            break;

        case EvtVariable::Gold:
        case EvtVariable::RandomGold:
            variable.kind = VariableKind::Gold;
            break;

        case EvtVariable::GoldInBank:
            variable.kind = VariableKind::GoldInBank;
            break;

        case EvtVariable::BaseLevel:
            variable.kind = VariableKind::BaseLevel;
            break;

        case EvtVariable::LevelBonus:
            variable.kind = VariableKind::LevelBonus;
            break;

        case EvtVariable::Sex:
            variable.kind = VariableKind::Sex;
            break;

        case EvtVariable::Race:
            variable.kind = VariableKind::Race;
            break;

        case EvtVariable::Age:
            variable.kind = VariableKind::Age;
            break;

        case EvtVariable::ActualArmorClass:
            variable.kind = VariableKind::ArmorClass;
            break;

        case EvtVariable::ArmorClassBonus:
            variable.kind = VariableKind::ArmorClassBonus;
            break;

        case EvtVariable::BaseMight:
        case EvtVariable::BaseIntellect:
        case EvtVariable::BasePersonality:
        case EvtVariable::BaseEndurance:
        case EvtVariable::BaseSpeed:
        case EvtVariable::BaseAccuracy:
        case EvtVariable::BaseLuck:
            variable.kind = VariableKind::BaseStat;
            break;

        case EvtVariable::ActualMight:
        case EvtVariable::ActualIntellect:
        case EvtVariable::ActualPersonality:
        case EvtVariable::ActualEndurance:
        case EvtVariable::ActualSpeed:
        case EvtVariable::ActualAccuracy:
        case EvtVariable::ActualLuck:
            variable.kind = VariableKind::ActualStat;
            break;

        case EvtVariable::IsMightMoreThanBase:
        case EvtVariable::IsIntellectMoreThanBase:
        case EvtVariable::IsPersonalityMoreThanBase:
        case EvtVariable::IsEnduranceMoreThanBase:
        case EvtVariable::IsSpeedMoreThanBase:
        case EvtVariable::IsAccuracyMoreThanBase:
        case EvtVariable::IsLuckMoreThanBase:
            variable.kind = VariableKind::StatMoreThanBase;
            break;

        case EvtVariable::MightBonus:
        case EvtVariable::IntellectBonus:
        case EvtVariable::PersonalityBonus:
        case EvtVariable::EnduranceBonus:
        case EvtVariable::SpeedBonus:
        case EvtVariable::AccuracyBonus:
        case EvtVariable::LuckBonus:
            variable.kind = VariableKind::StatBonus;
            break;

        case EvtVariable::FireResistance:
        case EvtVariable::AirResistance:
        case EvtVariable::WaterResistance:
        case EvtVariable::EarthResistance:
        case EvtVariable::SpiritResistance:
        case EvtVariable::MindResistance:
        case EvtVariable::BodyResistance:
        case EvtVariable::LightResistance:
        case EvtVariable::DarkResistance:
        case EvtVariable::PhysicalResistance:
        case EvtVariable::MagicResistance:
            variable.kind = VariableKind::BaseResistance;
            break;

        case EvtVariable::FireResistanceBonus:
        case EvtVariable::AirResistanceBonus:
        case EvtVariable::WaterResistanceBonus:
        case EvtVariable::EarthResistanceBonus:
        case EvtVariable::SpiritResistanceBonus:
        case EvtVariable::MindResistanceBonus:
        case EvtVariable::BodyResistanceBonus:
        case EvtVariable::LightResistanceBonus:
        case EvtVariable::DarkResistanceBonus:
        case EvtVariable::PhysicalResistanceBonus:
        case EvtVariable::MagicResistanceBonus:
            variable.kind = VariableKind::ResistanceBonus;
            break;

        case EvtVariable::StaffSkill:
        case EvtVariable::SwordSkill:
        case EvtVariable::DaggerSkill:
        case EvtVariable::AxeSkill:
        case EvtVariable::SpearSkill:
        case EvtVariable::BowSkill:
        case EvtVariable::MaceSkill:
        case EvtVariable::BlasterSkill:
        case EvtVariable::ShieldSkill:
        case EvtVariable::LeatherSkill:
        case EvtVariable::ChainSkill:
        case EvtVariable::PlateSkill:
        case EvtVariable::FireSkill:
        case EvtVariable::AirSkill:
        case EvtVariable::WaterSkill:
        case EvtVariable::EarthSkill:
        case EvtVariable::SpiritSkill:
        case EvtVariable::MindSkill:
        case EvtVariable::BodySkill:
        case EvtVariable::LightSkill:
        case EvtVariable::DarkSkill:
        case EvtVariable::IdentifyItemSkill:
        case EvtVariable::MerchantSkill:
        case EvtVariable::RepairSkill:
        case EvtVariable::BodybuildingSkill:
        case EvtVariable::MeditationSkill:
        case EvtVariable::PerceptionSkill:
        case EvtVariable::DiplomacySkill:
        case EvtVariable::ThieverySkill:
        case EvtVariable::DisarmTrapSkill:
        case EvtVariable::DodgeSkill:
        case EvtVariable::UnarmedSkill:
        case EvtVariable::IdentifyMonsterSkill:
        case EvtVariable::ArmsmasterSkill:
        case EvtVariable::StealingSkill:
        case EvtVariable::AlchemySkill:
        case EvtVariable::LearningSkill:
        case EvtVariable::EnergyGunsSkill:
        case EvtVariable::EnergyBladesSkill:
        case EvtVariable::ShieldTechSkill:
        case EvtVariable::HackingSkill:
        case EvtVariable::ImplantsSkill:
            variable.kind = VariableKind::Skill;
            break;

        case EvtVariable::Cursed:
        case EvtVariable::Weak:
        case EvtVariable::Asleep:
        case EvtVariable::Afraid:
        case EvtVariable::Drunk:
        case EvtVariable::Insane:
        case EvtVariable::PoisonedGreen:
        case EvtVariable::DiseasedGreen:
        case EvtVariable::PoisonedYellow:
        case EvtVariable::DiseasedYellow:
        case EvtVariable::PoisonedRed:
        case EvtVariable::DiseasedRed:
        case EvtVariable::Paralyzed:
        case EvtVariable::Unconscious:
        case EvtVariable::Dead:
        case EvtVariable::Stoned:
        case EvtVariable::Eradicated:
            variable.kind = VariableKind::Condition;
            break;

        case EvtVariable::MajorCondition:
            variable.kind = VariableKind::MajorCondition;
            break;

        case EvtVariable::PlayerBits:
        case EvtVariable::Npcs2:
        case EvtVariable::IsFlying:
        case EvtVariable::HiredNpcHasSpeciality:
        case EvtVariable::NumSkillPoints:
        case EvtVariable::MonthIs:
        case EvtVariable::Counter1:
        case EvtVariable::Counter2:
        case EvtVariable::Counter3:
        case EvtVariable::Counter4:
        case EvtVariable::Counter5:
        case EvtVariable::Counter6:
        case EvtVariable::Counter7:
        case EvtVariable::Counter8:
        case EvtVariable::Counter9:
        case EvtVariable::Counter10:
        case EvtVariable::ReputationInCurrentLocation:
        case EvtVariable::Unknown1:
        case EvtVariable::NumDeaths:
        case EvtVariable::NumBounties:
        case EvtVariable::PrisonTerms:
        case EvtVariable::ArenaWinsPage:
        case EvtVariable::ArenaWinsSquire:
        case EvtVariable::ArenaWinsKnight:
        case EvtVariable::ArenaWinsLord:
        case EvtVariable::Invisible:
        case EvtVariable::ItemEquipped:
            variable.kind = VariableKind::PartyState;
            break;

        case EvtVariable::CircusPrises:
            variable.kind = VariableKind::CircusPrises;
            break;

        default:
            variable.kind = VariableKind::Generic;
            break;
    }

    return variable;
}

int32_t EventRuntime::getVariableValue(
    const EventRuntimeState &runtimeState,
    const VariableRef &variable,
    const Party *pParty,
    const std::optional<size_t> &memberIndex,
    const ISceneEventContext *pSceneEventContext
)
{
    const EvtVariable variableId = static_cast<EvtVariable>(variable.tag);

    if (variable.kind == VariableKind::Inventory)
    {
        return getInventoryItemCount(runtimeState, pParty, variable.rawId, memberIndex);
    }

    // The hour and day always come from the clock. Older saves can hold a member or party value under these tags
    // (MM6 6d17's AddValue(Hour, 900) stored hour 919), and it must not shadow the clock.
    if (isClockVariable(variable.kind))
    {
        if (pSceneEventContext != nullptr)
        {
            return clockVariableValue(variableId, *pSceneEventContext);
        }

        const auto iterator = runtimeState.variables.find(static_cast<uint32_t>(variableId));
        return iterator != runtimeState.variables.end() ? iterator->second : 0;
    }

    if (variable.kind == VariableKind::Players)
    {
        if (pParty == nullptr)
        {
            return 0;
        }

        return pParty->hasRosterMember(variable.index) ? static_cast<int32_t>(variable.index) : 0;
    }

    if (variable.kind == VariableKind::Food)
    {
        if (pParty != nullptr)
        {
            return pParty->food();
        }

        const std::unordered_map<uint32_t, int32_t>::const_iterator iterator = runtimeState.variables.find(variable.rawId);
        return iterator != runtimeState.variables.end() ? iterator->second : 0;
    }

    if (variable.kind == VariableKind::AutoNote)
    {
        if (pParty != nullptr && variable.index != 0)
        {
            return pParty->campaign().hasAutonote(variable.index) ? 1 : 0;
        }

        const std::unordered_map<uint32_t, int32_t>::const_iterator iterator = runtimeState.variables.find(variable.rawId);
        return iterator != runtimeState.variables.end() ? iterator->second : 0;
    }

    if (variable.kind == VariableKind::History)
    {
        if (pParty != nullptr)
        {
            return partyHasHistoryEntry(*pParty, runtimeState, variable.index) ? 1 : 0;
        }

        const std::unordered_map<uint32_t, int32_t> &historyTimes =
            historyEventTimesForContinent(runtimeState, runtimeState.activeHistoryContinentId);
        return historyTimes.find(variable.index) != historyTimes.end() ? 1 : 0;
    }

    if (variable.kind == VariableKind::Awards)
    {
        const std::unordered_map<uint32_t, int32_t>::const_iterator overrideIt =
            runtimeState.variables.find(variable.rawId);

        if (overrideIt != runtimeState.variables.end())
        {
            return overrideIt->second;
        }

        if (pParty == nullptr)
        {
            return 0;
        }

        if (memberIndex)
        {
            return pParty->hasAward(*memberIndex, variable.index) ? static_cast<int32_t>(variable.index) : 0;
        }

        return pParty->hasAward(variable.index) ? static_cast<int32_t>(variable.index) : 0;
    }

    if (variable.kind == VariableKind::CircusPrises)
    {
        return getInventoryItemCount(runtimeState, pParty, Mm6CircusLodestoneItemId, std::nullopt)
            * Mm6CircusLodestonePoints
            + getInventoryItemCount(runtimeState, pParty, Mm6CircusHarpyFeatherItemId, std::nullopt)
                * Mm6CircusHarpyFeatherPoints
            + getInventoryItemCount(runtimeState, pParty, Mm6CircusFourLeafCloverItemId, std::nullopt)
                * Mm6CircusFourLeafCloverPoints;
    }

    if (variable.kind == VariableKind::ClassId)
    {
        if (!memberIndex || pParty == nullptr)
        {
            return 0;
        }

        const Character *pMember = pParty->member(*memberIndex);

        if (pMember == nullptr)
        {
            return 0;
        }

        const std::optional<uint32_t> classId = tableBackedClassIdForName(pParty, scriptClassName(pParty, *pMember));
        return classId ? static_cast<int32_t>(*classId) : 0;
    }

    if (variable.kind == VariableKind::Experience)
    {
        if (!memberIndex || pParty == nullptr)
        {
            return 0;
        }

        const Character *pMember = pParty->member(*memberIndex);
        return pMember != nullptr
            ? static_cast<int32_t>(std::min<uint64_t>(pMember->experience, uint64_t(std::numeric_limits<int32_t>::max())))
            : 0;
    }

    if (variable.kind == VariableKind::CurrentHealth
        || variable.kind == VariableKind::MaxHealth
        || variable.kind == VariableKind::CurrentSpellPoints
        || variable.kind == VariableKind::MaxSpellPoints)
    {
        const Character *pMember = resolveCharacterForVariableRead(pParty, memberIndex);

        if (pMember == nullptr)
        {
            return 0;
        }

        switch (variable.kind)
        {
            case VariableKind::CurrentHealth:
                return pMember->health;

            case VariableKind::MaxHealth:
                return resolveCharacterEffectiveMaxHealth(*pMember);

            case VariableKind::CurrentSpellPoints:
                return pMember->spellPoints;

            case VariableKind::MaxSpellPoints:
                return resolveCharacterEffectiveMaxSpellPoints(*pMember);

            default:
                break;
        }

        return 0;
    }

    if (variable.kind == VariableKind::Gold)
    {
        return pParty != nullptr ? pParty->gold() : 0;
    }

    if (variable.kind == VariableKind::GoldInBank)
    {
        return pParty != nullptr ? pParty->bankGold() : 0;
    }

    if (variable.kind == VariableKind::BaseLevel
        || variable.kind == VariableKind::LevelBonus
        || variable.kind == VariableKind::Sex
        || variable.kind == VariableKind::Race
        || variable.kind == VariableKind::Age
        || variable.kind == VariableKind::ArmorClass
        || variable.kind == VariableKind::ArmorClassBonus)
    {
        const Character *pMember = resolveCharacterForVariableRead(pParty, memberIndex);

        if (pMember == nullptr)
        {
            return 0;
        }

        switch (variable.kind)
        {
            case VariableKind::BaseLevel:
                return static_cast<int32_t>(pMember->level);

            case VariableKind::LevelBonus:
                return pMember->levelModifier;

            case VariableKind::Sex:
                return static_cast<int32_t>(pMember->sexId);

            case VariableKind::Race:
                return static_cast<int32_t>(pMember->raceId);

            case VariableKind::Age:
                return resolveCharacterAge(*pMember);

            case VariableKind::ArmorClass:
                return resolveCharacterActualArmorClass(*pMember, pParty);

            case VariableKind::ArmorClassBonus:
                return pMember->armorClassModifier;

            default:
                break;
        }

        return 0;
    }

    if (variable.kind == VariableKind::BaseStat
        || variable.kind == VariableKind::ActualStat
        || variable.kind == VariableKind::StatBonus
        || variable.kind == VariableKind::BaseResistance
        || variable.kind == VariableKind::ResistanceBonus)
    {
        if (!memberIndex || pParty == nullptr)
        {
            return 0;
        }

        const Character *pMember = pParty->member(*memberIndex);
        if (pMember == nullptr)
        {
            return 0;
        }

        if (variable.kind == VariableKind::ActualStat)
        {
            return readCharacterActualStatValue(*pMember, variable.rawId, pParty);
        }

        return readCharacterVariableValue(*pMember, variable.rawId);
    }

    if (variable.kind == VariableKind::StatMoreThanBase)
    {
        const Character *pMember = resolveCharacterForVariableRead(pParty, memberIndex);

        if (pMember == nullptr)
        {
            return 0;
        }

        EvtVariable actualVariableId = EvtVariable::ActualMight;
        EvtVariable baseVariableId = EvtVariable::BaseMight;

        switch (variableId)
        {
            case EvtVariable::IsMightMoreThanBase:
                actualVariableId = EvtVariable::ActualMight;
                baseVariableId = EvtVariable::BaseMight;
                break;

            case EvtVariable::IsIntellectMoreThanBase:
                actualVariableId = EvtVariable::ActualIntellect;
                baseVariableId = EvtVariable::BaseIntellect;
                break;

            case EvtVariable::IsPersonalityMoreThanBase:
                actualVariableId = EvtVariable::ActualPersonality;
                baseVariableId = EvtVariable::BasePersonality;
                break;

            case EvtVariable::IsEnduranceMoreThanBase:
                actualVariableId = EvtVariable::ActualEndurance;
                baseVariableId = EvtVariable::BaseEndurance;
                break;

            case EvtVariable::IsSpeedMoreThanBase:
                actualVariableId = EvtVariable::ActualSpeed;
                baseVariableId = EvtVariable::BaseSpeed;
                break;

            case EvtVariable::IsAccuracyMoreThanBase:
                actualVariableId = EvtVariable::ActualAccuracy;
                baseVariableId = EvtVariable::BaseAccuracy;
                break;

            case EvtVariable::IsLuckMoreThanBase:
                actualVariableId = EvtVariable::ActualLuck;
                baseVariableId = EvtVariable::BaseLuck;
                break;

            default:
                break;
        }

        const int actualValue = readCharacterActualStatValue(*pMember, static_cast<uint32_t>(actualVariableId), pParty);
        const int baseValue = GameMechanics::resolveCharacterDisplayedBasePrimaryStat(
            *pMember,
            static_cast<uint32_t>(baseVariableId),
            pParty != nullptr ? pParty->itemTable() : nullptr,
            pParty != nullptr ? pParty->standardItemEnchantTable() : nullptr,
            pParty != nullptr ? pParty->specialItemEnchantTable() : nullptr);
        return actualValue >= baseValue ? 1 : 0;
    }

    if (variable.kind == VariableKind::Skill)
    {
        const std::optional<std::string> skillName = skillNameForEvtVariable(variableId);

        if (!skillName)
        {
            return 0;
        }

        const Character *pMember =
            pParty != nullptr && Party::isPartyWideUtilitySkill(*skillName)
                ? pParty->bestPartyWideUtilitySkillMember(*skillName)
                : resolveCharacterForVariableRead(pParty, memberIndex);

        if (pMember == nullptr)
        {
            return 0;
        }

        const CharacterSkill *pSkill = pMember->findSkill(*skillName);

        if (pSkill == nullptr)
        {
            return 0;
        }

        return joinedSkillValue(pSkill->level, pSkill->mastery);
    }

    if (variable.kind == VariableKind::Condition)
    {
        const Character *pMember = resolveCharacterForVariableRead(pParty, memberIndex);

        if (pMember == nullptr)
        {
            return 0;
        }

        const std::optional<CharacterCondition> condition = conditionForEvtVariable(variableId);

        if (!condition)
        {
            return 0;
        }

        return pMember->conditions.test(static_cast<size_t>(*condition)) ? 1 : 0;
    }

    if (variable.kind == VariableKind::MajorCondition)
    {
        const Character *pMember = resolveCharacterForVariableRead(pParty, memberIndex);
        return pMember != nullptr ? resolveCharacterMajorConditionValue(*pMember) : 0;
    }

    if (variable.kind == VariableKind::MapPersistent)
    {
        return variable.index < runtimeState.mapVars.size() ? runtimeState.mapVars[variable.index] : 0;
    }

    if (variable.kind == VariableKind::DecorPersistent)
    {
        return variable.index < runtimeState.decorVars.size() ? runtimeState.decorVars[variable.index] : 0;
    }

    if (variable.kind == VariableKind::QBits || variable.kind == VariableKind::BoolFlag)
    {
        if (variable.kind == VariableKind::QBits
            && variable.rawId >= 400
            && variable.rawId <= 449
            && pParty != nullptr)
        {
            const uint32_t rosterId = variable.rawId - 400;
            return (pParty->campaign().hasQuestBit(variable.rawId) || pParty->hasRosterMember(rosterId)) ? 1 : 0;
        }

        if (variable.kind == VariableKind::QBits && pParty != nullptr)
        {
            return pParty->campaign().hasQuestBit(variable.rawId) ? 1 : 0;
        }

        const std::unordered_map<uint32_t, int32_t>::const_iterator iterator = runtimeState.variables.find(variable.rawId);
        return iterator != runtimeState.variables.end() ? iterator->second : 0;
    }

    if (variable.kind == VariableKind::PartyState)
    {
        const Character *pMember = resolveCharacterForVariableRead(pParty, memberIndex);

        switch (variableId)
        {
            case EvtVariable::PlayerBits:
                return pMember != nullptr
                    ? (pMember->playerBits.contains(variable.index) ? 1 : 0)
                    : 0;

            case EvtVariable::Npcs2:
                return pMember != nullptr
                    ? ((pMember->npcs2 & (1u << std::min<uint32_t>(variable.index, MaxBitfieldFlagIndex))) != 0 ? 1 : 0)
                    : 0;

            case EvtVariable::IsFlying:
                if (pParty == nullptr || !pParty->hasPartyBuff(PartyBuffId::Fly))
                {
                    return 0;
                }

                if (pSceneEventContext == nullptr)
                {
                    return 1;
                }

                {
                    const IGameplayWorldRuntime *pWorldRuntime =
                        dynamic_cast<const IGameplayWorldRuntime *>(pSceneEventContext);
                    return pWorldRuntime != nullptr && pWorldRuntime->partyIsFlyingForEventChecks() ? 1 : 0;
                }

            case EvtVariable::HiredNpcHasSpeciality:
                for (const EventRuntimeState::HiredNpcFollower &follower : runtimeState.hiredNpcFollowers)
                {
                    if (follower.professionId == variable.index)
                    {
                        return 1;
                    }
                }
                return 0;

            case EvtVariable::NumSkillPoints:
                return pMember != nullptr ? static_cast<int32_t>(pMember->skillPoints) : 0;

            case EvtVariable::MonthIs:
                // Legacy EVT months are zero-based; the display calendar is one-based.
                return resolveMonthFromDayOfYear(getVariableValue(
                    runtimeState,
                    decodeVariable(static_cast<uint32_t>(EvtVariable::DayOfYear)),
                    pParty,
                    std::nullopt,
                    pSceneEventContext)) - 1;

            case EvtVariable::Counter1:
            case EvtVariable::Counter2:
            case EvtVariable::Counter3:
            case EvtVariable::Counter4:
            case EvtVariable::Counter5:
            case EvtVariable::Counter6:
            case EvtVariable::Counter7:
            case EvtVariable::Counter8:
            case EvtVariable::Counter9:
            case EvtVariable::Counter10:
                return pParty != nullptr ? pParty->campaign().eventVariableValue(variable.tag) : 0;

            case EvtVariable::ReputationInCurrentLocation:
                return boundGameRules().monsters.reputationCounts() ? runtimeState.currentLocationReputation : 0;

            case EvtVariable::Unknown1:
            case EvtVariable::NumDeaths:
            case EvtVariable::NumBounties:
            case EvtVariable::PrisonTerms:
            case EvtVariable::ArenaWinsPage:
            case EvtVariable::ArenaWinsSquire:
            case EvtVariable::ArenaWinsKnight:
            case EvtVariable::ArenaWinsLord:
                return pParty != nullptr ? pParty->campaign().eventVariableValue(variable.tag) : 0;

            case EvtVariable::Invisible:
                return pParty != nullptr && pParty->hasPartyBuff(PartyBuffId::Invisibility) ? 1 : 0;

            default:
                break;
        }
    }

    if (pParty != nullptr)
    {
        const int32_t partyValue = pParty->campaign().eventVariableValue(variable.tag);

        if (partyValue != 0)
        {
            return partyValue;
        }
    }

    if (const Character *pMember = resolveCharacterForVariableRead(pParty, memberIndex))
    {
        const auto memberIt = pMember->eventVariables.find(variable.tag);

        if (memberIt != pMember->eventVariables.end())
        {
            return memberIt->second;
        }
    }

    const std::unordered_map<uint32_t, int32_t>::const_iterator iterator = runtimeState.variables.find(variable.rawId);
    return iterator != runtimeState.variables.end() ? iterator->second : 0;
}

void EventRuntime::setVariableValue(
    EventRuntimeState &runtimeState,
    const VariableRef &variable,
    int32_t value,
    Party *pParty,
    const std::vector<size_t> &targetMemberIndices,
    const ISceneEventContext *pSceneEventContext
)
{
    // Scripts cannot move or pin the clock: the original engine ignores writes to the hour and day variables.
    if (isClockVariable(variable.kind))
    {
        return;
    }

    const EvtVariable variableId = static_cast<EvtVariable>(variable.tag);
    const std::optional<size_t> memberIndex = singleTargetMemberIndex(targetMemberIndices);
    const int32_t previousValue = getVariableValue(runtimeState, variable, pParty, memberIndex);

    if (variable.kind == VariableKind::Inventory)
    {
        if (value != 0)
        {
            runtimeState.grantedItemIds.push_back(variable.rawId);
        }
        else if (pParty != nullptr && !targetMemberIndices.empty())
        {
            removeInventoryItemFromTargets(*pParty, targetMemberIndices, variable.rawId);
        }

        return;
    }

    if (variable.kind == VariableKind::Food)
    {
        if (pParty != nullptr)
        {
            pParty->addFood(value - pParty->food());
        }
        else
        {
            runtimeState.variables[variable.rawId] = value;
        }

        if (value > previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AwardGain, pParty, targetMemberIndices);
        }
        else if (value < previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Awards)
    {
        if (pParty != nullptr)
        {
            std::vector<size_t> changedMemberIndices;

            for (size_t memberIndex : targetMemberIndices)
            {
                if (value != 0)
                {
                    if (pParty->hasAward(memberIndex, variable.index))
                    {
                        continue;
                    }

                    pParty->addAward(memberIndex, variable.index);
                    changedMemberIndices.push_back(memberIndex);
                }
                else
                {
                    if (!pParty->hasAward(memberIndex, variable.index))
                    {
                        continue;
                    }

                    pParty->removeAward(memberIndex, variable.index);
                    changedMemberIndices.push_back(memberIndex);
                }
            }

            if (value != 0 && !changedMemberIndices.empty())
            {
                queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AwardGain, pParty, changedMemberIndices);
            }

            return;
        }

        if (value != 0)
        {
            runtimeState.variables[variable.rawId] = static_cast<int32_t>(variable.index);
            runtimeState.grantedAwardIds.push_back(variable.index);
        }
        else
        {
            runtimeState.variables[variable.rawId] = 0;
            runtimeState.removedAwardIds.push_back(variable.index);
        }

        return;
    }

    if (variable.kind == VariableKind::AutoNote)
    {
        const int32_t normalizedValue = value != 0 ? value : 0;

        if (pParty != nullptr && variable.index != 0)
        {
            pParty->campaign().setAutonote(variable.index, normalizedValue != 0);
        }
        else
        {
            runtimeState.variables[variable.rawId] = normalizedValue;
        }

        if (normalizedValue != 0 && previousValue == 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AutoNote, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::History)
    {
        const int32_t normalizedValue = value != 0 ? 1 : 0;

        if (pParty != nullptr)
        {
            if (normalizedValue != 0 && previousValue == 0)
            {
                recordPartyHistoryEntry(*pParty, runtimeState, variable.index);
            }
            else if (normalizedValue == 0)
            {
                pParty->campaign().clearHistoryEvent(
                    normalizedHistoryContinent(runtimeState.activeHistoryContinentId), variable.index);
            }

            return;
        }

        runtimeState.variables[variable.rawId] = normalizedValue;
        std::unordered_map<uint32_t, int32_t> &historyTimes =
            mutableHistoryEventTimesForActiveContinent(runtimeState);

        if (normalizedValue != 0 && previousValue == 0)
        {
            historyTimes[variable.index] = std::max(1, currentGameMinutesFromRuntimeState(runtimeState));
        }
        else if (normalizedValue == 0)
        {
            historyTimes.erase(variable.index);
        }

        synchronizeLegacyHistoryMirror(runtimeState);

        return;
    }

    if (variable.kind == VariableKind::ClassId)
    {
        if (pParty == nullptr)
        {
            return;
        }

        const std::optional<std::string> className =
            tableBackedClassNameForId(pParty, static_cast<uint32_t>(value));

        if (!className)
        {
            return;
        }

        std::vector<size_t> changedMemberIndices;

        for (size_t memberIndex : targetMemberIndices)
        {
            const Character *pMember = pParty->member(memberIndex);
            const std::optional<std::string> memberClassName =
                pMember != nullptr ? scriptClassChange(pParty, *pMember, *className) : std::nullopt;

            if (!memberClassName || pMember->className == *memberClassName)
            {
                continue;
            }

            if (pParty->setMemberClassName(memberIndex, *memberClassName))
            {
                changedMemberIndices.push_back(memberIndex);
            }
        }

        if (!changedMemberIndices.empty())
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AwardGain, pParty, changedMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Experience)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t memberIndex : targetMemberIndices)
        {
            pParty->setMemberExperience(memberIndex, std::max(0, value));
        }

        if (value > previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AwardGain, pParty, targetMemberIndices);
        }
        else if (value < previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::CurrentHealth
        || variable.kind == VariableKind::MaxHealth
        || variable.kind == VariableKind::CurrentSpellPoints
        || variable.kind == VariableKind::MaxSpellPoints)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            switch (variable.kind)
            {
                case VariableKind::CurrentHealth:
                    pMember->health = std::clamp(value, 0, resolveCharacterEffectiveMaxHealth(*pMember));
                    break;

                case VariableKind::MaxHealth:
                    pMember->maxHealth = std::max(1, value);
                    pMember->health = std::clamp(pMember->health, 0, resolveCharacterEffectiveMaxHealth(*pMember));
                    break;

                case VariableKind::CurrentSpellPoints:
                    pMember->spellPoints = std::clamp(value, 0, resolveCharacterEffectiveMaxSpellPoints(*pMember));
                    break;

                case VariableKind::MaxSpellPoints:
                    pMember->maxSpellPoints = std::max(0, value);
                    pMember->spellPoints = std::clamp(pMember->spellPoints, 0, resolveCharacterEffectiveMaxSpellPoints(*pMember));
                    break;

                default:
                    break;
            }
        }

        if (value > previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatIncrease, pParty, targetMemberIndices);
        }
        else if (value < previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Gold)
    {
        if (pParty != nullptr)
        {
            pParty->addGold(value - pParty->gold(), GoldReason::Event);
        }
        else
        {
            runtimeState.variables[variable.rawId] = value;
        }

        if (value > previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AwardGain, pParty, targetMemberIndices);
        }
        else if (value < previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::GoldInBank)
    {
        if (pParty != nullptr)
        {
            const int delta = value - pParty->bankGold();

            if (delta >= 0)
            {
                pParty->depositGoldToBank(delta);
            }
            else
            {
                pParty->withdrawBankGold(-delta);
            }
        }
        else
        {
            runtimeState.variables[variable.rawId] = value;
        }

        if (value > previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AwardGain, pParty, targetMemberIndices);
        }
        else if (value < previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::BaseStat
        || variable.kind == VariableKind::ActualStat
        || variable.kind == VariableKind::StatBonus
        || variable.kind == VariableKind::BaseResistance
        || variable.kind == VariableKind::ResistanceBonus)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t memberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(memberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            writeCharacterVariableValue(*pMember, variable.rawId, value);

            if (variable.kind == VariableKind::BaseStat)
            {
                // Endurance, Intellect and Personality feed max HP and SP through their stat bonus thresholds.
                GameMechanics::refreshCharacterBaseResources(*pMember, false, pParty->classMultiplierTable());
            }
        }

        if (variable.kind == VariableKind::ActualStat
            || variable.kind == VariableKind::StatBonus
            || variable.kind == VariableKind::ResistanceBonus)
        {
            pParty->rebuildMagicalBonusesFromBuffs();
        }

        if (value > previousValue)
        {
            const PortraitFxEventKind kind =
                variable.kind == VariableKind::BaseStat || variable.kind == VariableKind::BaseResistance
                    ? PortraitFxEventKind::StatBaseIncrease
                    : PortraitFxEventKind::StatIncrease;
            queuePortraitFxRequest(runtimeState, kind, pParty, targetMemberIndices);
        }
        else if (value < previousValue)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        if ((variable.kind == VariableKind::BaseStat || variable.kind == VariableKind::BaseResistance)
            && value > previousValue)
        {
            queuePermanentVariableStatusMessage(
                runtimeState,
                variable.rawId,
                value - previousValue,
                targetMemberIndices.size()
            );
        }

        return;
    }

    if (variable.kind == VariableKind::BaseLevel
        || variable.kind == VariableKind::LevelBonus
        || variable.kind == VariableKind::Sex
        || variable.kind == VariableKind::Race
        || variable.kind == VariableKind::Age
        || variable.kind == VariableKind::ArmorClassBonus)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            switch (variable.kind)
            {
                case VariableKind::BaseLevel:
                    pMember->level = std::max(1, value);
                    break;

                case VariableKind::LevelBonus:
                    pMember->levelModifier = value;
                    break;

                case VariableKind::Sex:
                    pMember->sexId = std::max(0, value);
                    break;

                case VariableKind::Race:
                    pMember->raceId = std::max(0, value);
                    break;

                case VariableKind::Age:
                    pMember->ageModifier = value;
                    break;

                case VariableKind::ArmorClassBonus:
                    pMember->armorClassModifier = value;
                    break;

                default:
                    break;
            }
        }

        if (variable.kind == VariableKind::LevelBonus)
        {
            if (value > previousValue)
            {
                queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatIncrease, pParty, targetMemberIndices);
            }
            else if (value < previousValue)
            {
                queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
            }
        }

        return;
    }

    if (variable.kind == VariableKind::Skill)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        const std::optional<std::string> skillName = skillNameForEvtVariable(variableId);

        if (!skillName)
        {
            return;
        }

        const uint16_t joinedValue = static_cast<uint16_t>(std::max(0, value));
        const uint32_t level = joinedValue & 0x3Fu;
        const SkillMastery mastery = masteryFromJoinedValue(joinedValue);
        std::vector<size_t> learnedMemberIndices;

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember != nullptr && setCharacterSkillValue(pParty, *pMember, *skillName, level, mastery))
            {
                learnedMemberIndices.push_back(targetMemberIndex);
            }
        }

        if (!learnedMemberIndices.empty())
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::QuestComplete, pParty, learnedMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Condition)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        const std::optional<CharacterCondition> condition = conditionForEvtVariable(variableId);

        if (!condition)
        {
            return;
        }

        bool changed = false;

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            const Character *pMember = pParty->member(targetMemberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            const bool hadCondition = pMember->conditions.test(static_cast<size_t>(*condition));

            // Protection from Magic stops what it covers, as for a monster's attack (MM7's SetCondition, blockable).
            if (pParty->applyBlockableMemberCondition(
                    targetMemberIndex,
                    *condition,
                    conditionStartGameMinutes(runtimeState, pSceneEventContext))
                && !hadCondition)
            {
                changed = true;
            }
        }

        if (changed && isPoisonOrDiseaseCondition(*condition))
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::Disease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::MajorCondition)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember != nullptr)
            {
                pMember->conditions.reset();
                pMember->conditionStartGameMinutes.fill(0.0f);
            }
        }

        return;
    }

    if (variable.kind == VariableKind::MapPersistent)
    {
        if (variable.index < runtimeState.mapVars.size())
        {
            const int32_t currentValue = static_cast<int32_t>(runtimeState.mapVars[variable.index]);
            const int32_t updatedValue = std::clamp(value, 0, 255);
            runtimeState.mapVars[variable.index] = static_cast<uint8_t>(updatedValue);
            traceIndexedRuntimeValueChange(
                runtimeState,
                "map_var_changed",
                variable.index,
                currentValue,
                updatedValue,
                "set");
        }
        return;
    }

    if (variable.kind == VariableKind::DecorPersistent)
    {
        if (variable.index < runtimeState.decorVars.size())
        {
            const int32_t currentValue = static_cast<int32_t>(runtimeState.decorVars[variable.index]);
            const int32_t updatedValue = std::clamp(value, 0, 255);
            runtimeState.decorVars[variable.index] = static_cast<uint8_t>(updatedValue);
            traceIndexedRuntimeValueChange(
                runtimeState,
                "decor_var_changed",
                variable.index,
                currentValue,
                updatedValue,
                "set");
        }
        return;
    }

    if (variable.kind == VariableKind::PartyState)
    {
        if (variableId == EvtVariable::PlayerBits && pParty != nullptr)
        {
            for (size_t targetMemberIndex : targetMemberIndices)
            {
                Character *pMember = pParty->member(targetMemberIndex);

                if (pMember == nullptr)
                {
                    continue;
                }

                if (value != 0)
                {
                    pMember->playerBits.insert(variable.index);
                }
                else
                {
                    pMember->playerBits.erase(variable.index);
                }
            }

            return;
        }

        if (variableId == EvtVariable::Npcs2 && pParty != nullptr)
        {
            for (size_t targetMemberIndex : targetMemberIndices)
            {
                Character *pMember = pParty->member(targetMemberIndex);

                if (pMember == nullptr || variable.index >= 32)
                {
                    continue;
                }

                if (value != 0)
                {
                    pMember->npcs2 |= (1u << std::min<uint32_t>(variable.index, MaxBitfieldFlagIndex));
                }
                else
                {
                    pMember->npcs2 &= ~(1u << std::min<uint32_t>(variable.index, MaxBitfieldFlagIndex));
                }
            }

            return;
        }

        if ((variableId >= EvtVariable::Counter1 && variableId <= EvtVariable::Counter10) && pParty != nullptr)
        {
            pParty->campaign().setEventVariableValue(variable.tag, currentGameMinutesFromRuntimeState(runtimeState));
            return;
        }

        if (variableId == EvtVariable::NumSkillPoints && pParty != nullptr)
        {
            for (size_t targetMemberIndex : targetMemberIndices)
            {
                Character *pMember = pParty->member(targetMemberIndex);

                if (pMember != nullptr)
                {
                    pMember->skillPoints = std::max(0, value);
                }
            }

            return;
        }

        if (variableId == EvtVariable::ReputationInCurrentLocation)
        {
            runtimeState.currentLocationReputation = clampReputation(value);
            return;
        }

        if (pParty != nullptr)
        {
            if (variableId == EvtVariable::PrisonTerms && value > previousValue)
            {
                pParty->requestSpeech(pParty->activeMemberIndex(), SpeechId::InPrison);
            }

            pParty->campaign().setEventVariableValue(variable.tag, value);
            return;
        }
    }

    if (variable.kind == VariableKind::QBits || variable.kind == VariableKind::BoolFlag)
    {
        const int32_t normalizedValue = value != 0 ? 1 : 0;

        if (variable.kind == VariableKind::QBits && pParty != nullptr)
        {
            pParty->campaign().setQuestBit(variable.rawId, normalizedValue != 0);
        }
        else
        {
            runtimeState.variables[variable.rawId] = normalizedValue;
        }

        if (variable.kind == VariableKind::QBits
            && shouldQueueQuestBitFx(pParty, variable.rawId, previousValue, normalizedValue))
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::QuestComplete, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::History)
    {
        const int32_t normalizedValue = value != 0 ? 1 : 0;

        if (pParty != nullptr)
        {
            if (normalizedValue != 0 && previousValue == 0)
            {
                recordPartyHistoryEntry(*pParty, runtimeState, variable.index);
            }
            else if (normalizedValue == 0)
            {
                pParty->campaign().clearHistoryEvent(
                    normalizedHistoryContinent(runtimeState.activeHistoryContinentId), variable.index);
            }

            return;
        }

        runtimeState.variables[variable.rawId] = normalizedValue;
        std::unordered_map<uint32_t, int32_t> &historyTimes =
            mutableHistoryEventTimesForActiveContinent(runtimeState);

        if (normalizedValue != 0 && previousValue == 0)
        {
            historyTimes[variable.index] = std::max(1, currentGameMinutesFromRuntimeState(runtimeState));
        }
        else if (normalizedValue == 0)
        {
            historyTimes.erase(variable.index);
        }

        synchronizeLegacyHistoryMirror(runtimeState);

        return;
    }

    if (pParty != nullptr && memberIndex)
    {
        Character *pMember = pParty->member(*memberIndex);

        if (pMember != nullptr)
        {
            if (value == 0)
            {
                pMember->eventVariables.erase(variable.tag);
            }
            else
            {
                pMember->eventVariables[variable.tag] = value;
            }
            return;
        }
    }

    if (pParty != nullptr)
    {
        pParty->campaign().setEventVariableValue(variable.tag, value);
        return;
    }

    runtimeState.variables[variable.rawId] = value;
}

namespace
{
// The Age variable's Add and Subtract change the age a member has gained or lost by magic (Character::ageModifier, the
// originals' age modifier) by the amount; a member immune to aging (an AgingImmunity item, D-2.4) gains none (D-27).
void changeMagicalAge(Party *pParty, const std::vector<size_t> &targetMemberIndices, int32_t amount)
{
    for (size_t memberIndex : targetMemberIndices)
    {
        Character *pMember = pParty != nullptr ? pParty->member(memberIndex) : nullptr;

        if (pMember != nullptr && (amount < 0 || !pMember->agingImmune))
        {
            pMember->ageModifier += amount;
        }
    }
}
}

void EventRuntime::addVariableValue(
    EventRuntimeState &runtimeState,
    const VariableRef &variable,
    int32_t value,
    Party *pParty,
    const std::vector<size_t> &targetMemberIndices,
    const ISceneEventContext *pSceneEventContext
)
{
    // Scripts cannot move or pin the clock: the original engine ignores writes to the hour and day variables.
    if (isClockVariable(variable.kind))
    {
        return;
    }

    const EvtVariable variableId = static_cast<EvtVariable>(variable.tag);
    const std::optional<size_t> memberIndex = singleTargetMemberIndex(targetMemberIndices);
    const int32_t previousValue = getVariableValue(runtimeState, variable, pParty, memberIndex);

    if (variable.kind == VariableKind::Inventory)
    {
        if (value > 0)
        {
            runtimeState.grantedItemIds.push_back(static_cast<uint32_t>(value));
        }
        return;
    }

    if (variable.kind == VariableKind::Condition)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        const std::optional<CharacterCondition> condition = conditionForEvtVariable(variableId);

        if (!condition)
        {
            return;
        }

        bool changed = false;

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            const Character *pMember = pParty->member(targetMemberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            const bool hadCondition = pMember->conditions.test(static_cast<size_t>(*condition));

            // Protection from Magic stops what it covers, as for a monster's attack (MM7's SetCondition, blockable).
            if (pParty->applyBlockableMemberCondition(
                    targetMemberIndex,
                    *condition,
                    conditionStartGameMinutes(runtimeState, pSceneEventContext))
                && !hadCondition)
            {
                changed = true;
            }
        }

        if (changed && isPoisonOrDiseaseCondition(*condition))
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::Disease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Food)
    {
        if (pParty != nullptr)
        {
            pParty->addFood(value);
        }
        else
        {
            runtimeState.variables[variable.rawId] = getVariableValue(runtimeState, variable, nullptr) + value;
        }

        if (value > 0)
        {
            runtimeState.statusMessages.push_back(Engine::tr("You find {food} food", {{"food", value}}));
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::QuestComplete, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Awards)
    {
        if (pParty != nullptr)
        {
            std::vector<size_t> changedMemberIndices;

            for (size_t memberIndex : targetMemberIndices)
            {
                if (value > 0)
                {
                    if (pParty->hasAward(memberIndex, variable.index))
                    {
                        continue;
                    }

                    pParty->addAward(memberIndex, variable.index);
                    changedMemberIndices.push_back(memberIndex);
                }
            }

            if (value > 0 && !changedMemberIndices.empty())
            {
                queuePortraitFxRequest(runtimeState, PortraitFxEventKind::QuestComplete, pParty, changedMemberIndices);
            }

            if (value > 0)
            {
                // A co-op session's other players get the award too.
                for (Party *pOtherParty : runtimeState.coopParties)
                {
                    for (size_t memberIndex = 0; pOtherParty != pParty && memberIndex < pOtherParty->memberCount();
                         ++memberIndex)
                    {
                        if (!pOtherParty->hasAward(memberIndex, variable.index))
                        {
                            pOtherParty->addAward(memberIndex, variable.index);
                        }
                    }
                }
            }

            return;
        }

        if (value > 0)
        {
            runtimeState.variables[variable.rawId] = static_cast<int32_t>(variable.index);
            runtimeState.grantedAwardIds.push_back(variable.index);
        }

        return;
    }

    if (variable.kind == VariableKind::AutoNote)
    {
        const int32_t updatedValue = previousValue != 0 ? previousValue : value;

        if (pParty != nullptr && variable.index != 0)
        {
            pParty->campaign().setAutonote(variable.index, updatedValue != 0);
        }
        else
        {
            runtimeState.variables[variable.rawId] = updatedValue;
        }

        if (updatedValue != 0 && previousValue == 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AutoNote, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::History)
    {
        // Legacy History Add records a milestone regardless of its argument (usually zero).
        if (pParty != nullptr)
        {
            if (previousValue == 0)
            {
                recordPartyHistoryEntry(*pParty, runtimeState, variable.index);
            }

            return;
        }

        runtimeState.variables[variable.rawId] = 1;
        std::unordered_map<uint32_t, int32_t> &historyTimes =
            mutableHistoryEventTimesForActiveContinent(runtimeState);

        if (previousValue == 0)
        {
            historyTimes[variable.index] = std::max(1, currentGameMinutesFromRuntimeState(runtimeState));
            synchronizeLegacyHistoryMirror(runtimeState);
        }

        return;
    }

    if (variable.kind == VariableKind::ClassId)
    {
        setVariableValue(runtimeState, variable, value, pParty, targetMemberIndices, pSceneEventContext);
        return;
    }

    if (variable.kind == VariableKind::Experience)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        const int64_t experience = runtimeState.unscaledExperience
            ? int64_t(value)
            : pParty->rules().experience.eventExperience(
                *pParty, value, runtimeState.activeHistoryContinentId, targetMemberIndices.size());

        for (size_t memberIndex : targetMemberIndices)
        {
            pParty->addExperienceToMember(memberIndex, experience, ExperienceReason::Event);
        }

        if (experience > 0)
        {
            // A co-op session's other players earn it too, each member the same amount.
            for (Party *pOtherParty : runtimeState.coopParties)
            {
                for (size_t memberIndex = 0; pOtherParty != pParty && memberIndex < pOtherParty->memberCount();
                     ++memberIndex)
                {
                    pOtherParty->addExperienceToMember(memberIndex, experience, ExperienceReason::Event);
                }
            }
        }

        if (experience > 0)
        {
            runtimeState.handlerExperienceAward += experience;
        }

        if (experience > 0 && pParty->statistics() != nullptr)
        {
            pParty->statistics()->recordExperienceAward(uint64_t(experience) * targetMemberIndices.size());
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::QuestComplete, pParty, targetMemberIndices);
        }
        else if (value < 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::CurrentHealth
        || variable.kind == VariableKind::CurrentSpellPoints)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            if (variable.kind == VariableKind::CurrentHealth)
            {
                pMember->health = std::clamp(pMember->health + value, 0, resolveCharacterEffectiveMaxHealth(*pMember));
            }
            else
            {
                pMember->spellPoints = std::clamp(
                    pMember->spellPoints + value,
                    0,
                    resolveCharacterEffectiveMaxSpellPoints(*pMember)
                );
            }
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatIncrease, pParty, targetMemberIndices);
        }
        else if (value < 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Gold)
    {
        if (pParty != nullptr)
        {
            pParty->addGold(value, GoldReason::Event);

            // Gold an event gives is a reward for every player of a co-op session; gold it takes is the acting
            // party's to pay.
            for (Party *pOtherParty : runtimeState.coopParties)
            {
                if (value > 0 && pOtherParty != pParty)
                {
                    pOtherParty->addGold(value, GoldReason::Event);
                }
            }
        }
        else
        {
            runtimeState.variables[variable.rawId] = previousValue + value;
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AwardGain, pParty, targetMemberIndices);
        }
        else if (value < 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::GoldInBank)
    {
        if (pParty != nullptr)
        {
            pParty->depositGoldToBank(value);
        }
        else
        {
            runtimeState.variables[variable.rawId] = previousValue + value;
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AwardGain, pParty, targetMemberIndices);
        }
        else if (value < 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::BaseStat
        || variable.kind == VariableKind::ActualStat
        || variable.kind == VariableKind::StatBonus
        || variable.kind == VariableKind::BaseResistance
        || variable.kind == VariableKind::ResistanceBonus)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t memberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(memberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            const int32_t currentValue = readCharacterVariableValue(*pMember, variable.rawId);
            writeCharacterVariableValue(*pMember, variable.rawId, currentValue + value);

            if (variable.kind == VariableKind::BaseStat)
            {
                // Endurance, Intellect and Personality feed max HP and SP through their stat bonus thresholds.
                GameMechanics::refreshCharacterBaseResources(*pMember, false, pParty->classMultiplierTable());
            }
        }

        if (variable.kind == VariableKind::ActualStat
            || variable.kind == VariableKind::StatBonus
            || variable.kind == VariableKind::ResistanceBonus)
        {
            pParty->rebuildMagicalBonusesFromBuffs();
        }

        if (value > 0)
        {
            const PortraitFxEventKind kind =
                variable.kind == VariableKind::BaseStat || variable.kind == VariableKind::BaseResistance
                    ? PortraitFxEventKind::StatBaseIncrease
                    : PortraitFxEventKind::StatIncrease;
            queuePortraitFxRequest(runtimeState, kind, pParty, targetMemberIndices);
        }
        else if (value < 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        if ((variable.kind == VariableKind::BaseStat || variable.kind == VariableKind::BaseResistance)
            && value > 0)
        {
            queuePermanentVariableStatusMessage(
                runtimeState,
                variable.rawId,
                value,
                targetMemberIndices.size()
            );
        }

        return;
    }

    if (variable.kind == VariableKind::Age)
    {
        changeMagicalAge(pParty, targetMemberIndices, value);
        return;
    }

    if (variable.kind == VariableKind::MapPersistent)
    {
        if (variable.index < runtimeState.mapVars.size())
        {
            const int32_t currentValue = static_cast<int32_t>(runtimeState.mapVars[variable.index]);
            const int updatedValue = std::clamp(static_cast<int>(currentValue) + value, 0, 255);
            runtimeState.mapVars[variable.index] = static_cast<uint8_t>(updatedValue);
            traceIndexedRuntimeValueChange(
                runtimeState,
                "map_var_changed",
                variable.index,
                currentValue,
                updatedValue,
                "add");
        }
        return;
    }

    if (variable.kind == VariableKind::DecorPersistent)
    {
        if (variable.index < runtimeState.decorVars.size())
        {
            const int32_t currentValue = static_cast<int32_t>(runtimeState.decorVars[variable.index]);
            const int updatedValue = std::clamp(static_cast<int>(currentValue) + value, 0, 255);
            runtimeState.decorVars[variable.index] = static_cast<uint8_t>(updatedValue);
            traceIndexedRuntimeValueChange(
                runtimeState,
                "decor_var_changed",
                variable.index,
                currentValue,
                updatedValue,
                "add");
        }
        return;
    }

    if (variable.kind == VariableKind::PartyState && variableId == EvtVariable::PlayerBits && pParty != nullptr)
    {
        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember != nullptr && value != 0)
            {
                pMember->playerBits.insert(variable.index);
            }
        }

        return;
    }

    if (variable.kind == VariableKind::Skill)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        const std::optional<std::string> skillName = skillNameForEvtVariable(variableId);

        if (!skillName)
        {
            return;
        }

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            const bool hadLearnedSkill = characterHasLearnedSkill(*pMember, *skillName);
            CharacterSkill &skill = pMember->skills[*skillName];
            skill.name = *skillName;
            skill.level = std::max(0, static_cast<int>(skill.level) + value);

            if (skill.level == 0)
            {
                skill.mastery = SkillMastery::None;
                pMember->skills.erase(*skillName);
            }
            else if (skill.mastery == SkillMastery::None)
            {
                skill.mastery = SkillMastery::Normal;
            }

            if (!hadLearnedSkill && characterHasLearnedSkill(*pMember, *skillName))
            {
                queuePortraitFxRequest(runtimeState, PortraitFxEventKind::QuestComplete, pParty, {targetMemberIndex});
            }

            GameMechanics::refreshCharacterBaseResources(
                *pMember,
                false,
                pParty != nullptr ? pParty->classMultiplierTable() : nullptr);
        }

        return;
    }

    if (variable.kind == VariableKind::PartyState)
    {
        if ((variableId >= EvtVariable::Counter1 && variableId <= EvtVariable::Counter10) && pParty != nullptr)
        {
            pParty->campaign().setEventVariableValue(variable.tag, currentGameMinutesFromRuntimeState(runtimeState));
            return;
        }

        if (variableId == EvtVariable::NumSkillPoints && pParty != nullptr)
        {
            for (size_t targetMemberIndex : targetMemberIndices)
            {
                Character *pMember = pParty->member(targetMemberIndex);

                if (pMember != nullptr)
                {
                    const int updatedSkillPoints = std::max(0, int(pMember->skillPoints) + value);
                    pMember->skillPoints = updatedSkillPoints;
                }
            }

            if (value > 0)
            {
                queuePortraitFxRequest(runtimeState, PortraitFxEventKind::AwardGain, pParty, targetMemberIndices);
            }
            else if (value < 0)
            {
                queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
            }

            return;
        }

        if (variableId == EvtVariable::ReputationInCurrentLocation)
        {
            runtimeState.currentLocationReputation = int(std::clamp<int64_t>(
                int64_t(runtimeState.currentLocationReputation) + value, MinReputation, MaxReputation));
            return;
        }

        if (pParty != nullptr)
        {
            if (variableId == EvtVariable::PrisonTerms && value > 0)
            {
                pParty->requestSpeech(pParty->activeMemberIndex(), SpeechId::InPrison);
            }

            pParty->campaign().addEventVariableValue(variable.tag, value);
            return;
        }
    }

    if (variable.kind == VariableKind::QBits || variable.kind == VariableKind::BoolFlag)
    {
        const int32_t normalizedValue = value != 0 ? 1 : 0;

        if (variable.kind == VariableKind::QBits && pParty != nullptr)
        {
            pParty->campaign().setQuestBit(variable.rawId, normalizedValue != 0);
        }
        else
        {
            runtimeState.variables[variable.rawId] = normalizedValue;
        }

        if (variable.kind == VariableKind::QBits
            && shouldQueueQuestBitFx(pParty, variable.rawId, previousValue, normalizedValue))
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::QuestComplete, pParty, targetMemberIndices);
        }

        return;
    }

    if (pParty != nullptr && memberIndex)
    {
        Character *pMember = pParty->member(*memberIndex);

        if (pMember != nullptr)
        {
            const int32_t currentValue = getVariableValue(runtimeState, variable, pParty, memberIndex);
            const int32_t updatedValue = currentValue + value;

            if (updatedValue == 0)
            {
                pMember->eventVariables.erase(variable.tag);
            }
            else
            {
                pMember->eventVariables[variable.tag] = updatedValue;
            }
            return;
        }
    }

    runtimeState.variables[variable.rawId] = getVariableValue(runtimeState, variable, nullptr) + value;
}

void EventRuntime::subtractVariableValue(
    EventRuntimeState &runtimeState,
    const VariableRef &variable,
    int32_t value,
    Party *pParty,
    const std::vector<size_t> &targetMemberIndices
)
{
    // Scripts cannot move or pin the clock: the original engine ignores writes to the hour and day variables.
    if (isClockVariable(variable.kind))
    {
        return;
    }

    const EvtVariable variableId = static_cast<EvtVariable>(variable.tag);
    const std::optional<size_t> memberIndex = singleTargetMemberIndex(targetMemberIndices);
    const int32_t previousValue = getVariableValue(runtimeState, variable, pParty, memberIndex);

    if (variable.kind == VariableKind::Inventory)
    {
        if (value > 0 && takeHeldItemInstead(runtimeState, pParty, static_cast<uint32_t>(value)))
        {
            return;
        }

        if (pParty != nullptr && !targetMemberIndices.empty())
        {
            if (value > 0)
            {
                removeInventoryItemFromTargets(*pParty, targetMemberIndices, static_cast<uint32_t>(value));
            }
            return;
        }

        if (value > 0)
        {
            runtimeState.removedItemIds.push_back(static_cast<uint32_t>(value));
        }
        return;
    }

    if (variable.kind == VariableKind::Condition)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        const std::optional<CharacterCondition> condition = conditionForEvtVariable(variableId);

        if (!condition)
        {
            return;
        }

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            pParty->clearMemberCondition(targetMemberIndex, *condition);
        }

        return;
    }

    if (variable.kind == VariableKind::AutoNote)
    {
        if (value > 0)
        {
            if (pParty != nullptr && variable.index != 0)
            {
                pParty->campaign().setAutonote(variable.index, false);
            }
            else
            {
                runtimeState.variables[variable.rawId] = 0;
            }
        }

        return;
    }

    if (variable.kind == VariableKind::History)
    {
        if (value > 0 && pParty != nullptr)
        {
            pParty->campaign().clearHistoryEvent(
                normalizedHistoryContinent(runtimeState.activeHistoryContinentId), variable.index);
        }
        else if (value > 0)
        {
            runtimeState.variables[variable.rawId] = 0;
            std::unordered_map<uint32_t, int32_t> &historyTimes =
                mutableHistoryEventTimesForActiveContinent(runtimeState);
            historyTimes.erase(variable.index);
            synchronizeLegacyHistoryMirror(runtimeState);
        }

        return;
    }

    if (variable.kind == VariableKind::Food)
    {
        if (pParty != nullptr)
        {
            pParty->addFood(-value);
        }
        else
        {
            runtimeState.variables[variable.rawId] = getVariableValue(runtimeState, variable, nullptr) - value;
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Awards)
    {
        if (pParty != nullptr)
        {
            for (size_t memberIndex : targetMemberIndices)
            {
                if (value > 0)
                {
                    pParty->removeAward(memberIndex, variable.index);
                }
            }

            return;
        }

        if (value > 0)
        {
            runtimeState.variables[variable.rawId] = 0;
            runtimeState.removedAwardIds.push_back(variable.index);
        }

        return;
    }

    if (variable.kind == VariableKind::ClassId)
    {
        return;
    }

    if (variable.kind == VariableKind::Experience)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t memberIndex : targetMemberIndices)
        {
            pParty->addExperienceToMember(memberIndex, -static_cast<int64_t>(value));
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::CurrentHealth
        || variable.kind == VariableKind::CurrentSpellPoints)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            if (variable.kind == VariableKind::CurrentHealth)
            {
                pMember->health = std::clamp(pMember->health - value, 0, resolveCharacterEffectiveMaxHealth(*pMember));
            }
            else
            {
                pMember->spellPoints = std::clamp(
                    pMember->spellPoints - value,
                    0,
                    resolveCharacterEffectiveMaxSpellPoints(*pMember)
                );
            }
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Gold)
    {
        if (pParty != nullptr)
        {
            pParty->addGold(-value, GoldReason::Event);
        }
        else
        {
            runtimeState.variables[variable.rawId] = getVariableValue(runtimeState, variable, nullptr) - value;
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::GoldInBank)
    {
        if (pParty != nullptr)
        {
            pParty->withdrawBankGold(value);
        }
        else
        {
            runtimeState.variables[variable.rawId] = getVariableValue(runtimeState, variable, nullptr) - value;
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::BaseStat
        || variable.kind == VariableKind::ActualStat
        || variable.kind == VariableKind::StatBonus
        || variable.kind == VariableKind::BaseResistance
        || variable.kind == VariableKind::ResistanceBonus)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        for (size_t memberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(memberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            const int32_t currentValue = readCharacterVariableValue(*pMember, variable.rawId);
            writeCharacterVariableValue(*pMember, variable.rawId, currentValue - value);

            if (variable.kind == VariableKind::BaseStat)
            {
                // Endurance, Intellect and Personality feed max HP and SP through their stat bonus thresholds.
                GameMechanics::refreshCharacterBaseResources(*pMember, false, pParty->classMultiplierTable());
            }
        }

        if (variable.kind == VariableKind::ActualStat
            || variable.kind == VariableKind::StatBonus
            || variable.kind == VariableKind::ResistanceBonus)
        {
            pParty->rebuildMagicalBonusesFromBuffs();
        }

        if (value > 0)
        {
            queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
        }

        return;
    }

    if (variable.kind == VariableKind::Age)
    {
        changeMagicalAge(pParty, targetMemberIndices, -value);
        return;
    }

    if (variable.kind == VariableKind::MapPersistent)
    {
        if (variable.index < runtimeState.mapVars.size())
        {
            const int32_t currentValue = static_cast<int32_t>(runtimeState.mapVars[variable.index]);
            const int updatedValue = std::clamp(static_cast<int>(currentValue) - value, 0, 255);
            runtimeState.mapVars[variable.index] = static_cast<uint8_t>(updatedValue);
            traceIndexedRuntimeValueChange(
                runtimeState,
                "map_var_changed",
                variable.index,
                currentValue,
                updatedValue,
                "subtract");
        }
        return;
    }

    if (variable.kind == VariableKind::DecorPersistent)
    {
        if (variable.index < runtimeState.decorVars.size())
        {
            const int32_t currentValue = static_cast<int32_t>(runtimeState.decorVars[variable.index]);
            const int updatedValue = std::clamp(static_cast<int>(currentValue) - value, 0, 255);
            runtimeState.decorVars[variable.index] = static_cast<uint8_t>(updatedValue);
            traceIndexedRuntimeValueChange(
                runtimeState,
                "decor_var_changed",
                variable.index,
                currentValue,
                updatedValue,
                "subtract");
        }
        return;
    }

    if (variable.kind == VariableKind::PartyState && variableId == EvtVariable::PlayerBits && pParty != nullptr)
    {
        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember != nullptr && value != 0)
            {
                pMember->playerBits.erase(variable.index);
            }
        }

        return;
    }

    if (variable.kind == VariableKind::Skill)
    {
        if (pParty == nullptr || targetMemberIndices.empty())
        {
            return;
        }

        const std::optional<std::string> skillName = skillNameForEvtVariable(variableId);

        if (!skillName)
        {
            return;
        }

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            Character *pMember = pParty->member(targetMemberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            CharacterSkill *pSkill = pMember->findSkill(*skillName);

            if (pSkill == nullptr)
            {
                continue;
            }

            pSkill->level = std::max(0, static_cast<int>(pSkill->level) - value);

            if (pSkill->level == 0)
            {
                pMember->skills.erase(*skillName);
            }

            GameMechanics::refreshCharacterBaseResources(
                *pMember,
                false,
                pParty != nullptr ? pParty->classMultiplierTable() : nullptr);
        }

        return;
    }

    if (variable.kind == VariableKind::PartyState)
    {
        if ((variableId >= EvtVariable::Counter1 && variableId <= EvtVariable::Counter10) && pParty != nullptr)
        {
            pParty->campaign().setEventVariableValue(variable.tag, 0);
            return;
        }

        if (variableId == EvtVariable::NumSkillPoints && pParty != nullptr)
        {
            for (size_t targetMemberIndex : targetMemberIndices)
            {
                Character *pMember = pParty->member(targetMemberIndex);

                if (pMember != nullptr)
                {
                    const int updatedSkillPoints = std::max(0, int(pMember->skillPoints) - value);
                    pMember->skillPoints = updatedSkillPoints;
                }
            }

            if (value > 0)
            {
                queuePortraitFxRequest(runtimeState, PortraitFxEventKind::StatDecrease, pParty, targetMemberIndices);
            }

            return;
        }

        if (variableId == EvtVariable::ReputationInCurrentLocation)
        {
            runtimeState.currentLocationReputation = int(std::clamp<int64_t>(
                int64_t(runtimeState.currentLocationReputation) - value, MinReputation, MaxReputation));
            return;
        }

        if (pParty != nullptr)
        {
            pParty->campaign().subtractEventVariableValue(variable.tag, value);
            return;
        }
    }

    if (variable.kind == VariableKind::QBits || variable.kind == VariableKind::BoolFlag)
    {
        if (variable.kind == VariableKind::QBits && pParty != nullptr)
        {
            pParty->campaign().setQuestBit(variable.rawId, false);
        }
        else
        {
            runtimeState.variables[variable.rawId] = 0;
        }

        return;
    }

    if (pParty != nullptr && memberIndex)
    {
        Character *pMember = pParty->member(*memberIndex);

        if (pMember != nullptr)
        {
            const int32_t currentValue = getVariableValue(runtimeState, variable, pParty, memberIndex);
            const int32_t updatedValue = currentValue - value;

            if (updatedValue == 0)
            {
                pMember->eventVariables.erase(variable.tag);
            }
            else
            {
                pMember->eventVariables[variable.tag] = updatedValue;
            }
            return;
        }
    }

    runtimeState.variables[variable.rawId] = getVariableValue(runtimeState, variable, nullptr) - value;
}

void EventRuntime::setQuestBitValue(
    EventRuntimeState &runtimeState,
    Party &party,
    uint32_t qbitId,
    bool value,
    const std::vector<size_t> &targetMemberIndices)
{
    const bool wasSet = party.campaign().hasQuestBit(qbitId);
    party.campaign().setQuestBit(qbitId, value);

    if (shouldQueueQuestBitFx(&party, qbitId, wasSet ? 1 : 0, value ? 1 : 0))
    {
        queuePortraitFxRequest(
            runtimeState,
            PortraitFxEventKind::QuestComplete,
            &party,
            targetMemberIndices);
    }
}

namespace
{
constexpr char LuaScopeMap[] = "map";
constexpr char LuaScopeGlobal[] = "global";
constexpr char LuaScopeCanShowTopic[] = "CanShowTopic";
int LuaSessionRegistryKey = 0;

// A single definition keeps native filter matching and the Lua snapshot in agreement.
void gameplayFields(const ModGameplayEvent &hit, const std::string &map, int amount,
    const auto &number, const auto &text, const auto &boolean)
{
    text("map", toLowerCopy(map).c_str());
    if (hit.hook == ModHook::EventCompleted)
    {
        number("event", hit.event);
        text("scope", hit.global ? "global" : "map");
    }
    else if (hit.hook == ModHook::EquipmentChanged)
    {
        number("member", hit.member);
        number("slot", uint8_t(hit.slot));
        number("previousItem", hit.previousItem);
        number("item", hit.item);
    }
    else if (hit.hook == ModHook::SpellCast)
    {
        number("member", hit.member);
        number("spellId", hit.spellId);
    }
    else
    {
        text("sourceKind", hit.byParty ? "member" : "monster");
        text("targetKind", hit.byParty ? "monster" : "member");
        number(hit.byParty ? "sourceMember" : "targetMember", hit.member);
        number(hit.byParty ? "targetActor" : "sourceActor", hit.actor);
        number(hit.byParty ? "targetMonster" : "sourceMonster", hit.monster);
        text("attack", hit.spellId != 0 ? "spell" : hit.ranged ? "ranged" : "melee");
        number("damageType", hit.damageType);
        number("originalAmount", hit.originalAmount);
        number("amount", amount);
        if (hit.spellId)
        {
            number("spellId", hit.spellId);
        }
        if (hit.weaponItemId)
        {
            number("weaponItemId", hit.weaponItemId);
        }
        if (hit.critical)
        {
            boolean("critical", *hit.critical);
        }
        number("hpBefore", hit.hpBefore);
        number("maxHp", hit.maxHp);
        if (hit.hook == ModHook::DamageApplied)
        {
            number("hpAfter", hit.hpAfter);
            number("hpLost", std::max<int64_t>(0, int64_t(hit.hpBefore) - hit.hpAfter));
            boolean("killed", hit.killed);
        }
    }
}

struct GameplayFilter
{
    mutable bool disabled = false;
    std::unordered_map<std::string, int64_t> numbers;
    std::unordered_map<std::string, std::string> strings;

    bool matches(const ModGameplayEvent &hit, const std::string &map) const
    {
        size_t remaining = numbers.size() + strings.size();
        if (remaining == 0)
        {
            return true;
        }
        const auto number = [&](const char *pKey, int64_t value)
        {
            const auto it = numbers.find(pKey);
            if (it != numbers.end() && it->second == value)
            {
                --remaining;
            }
        };
        const auto text = [&](const char *pKey, const char *pValue)
        {
            const auto it = strings.find(pKey);
            if (it != strings.end() && it->second == pValue)
            {
                --remaining;
            }
        };
        gameplayFields(hit, map, hit.amount, number, text, number);
        return remaining == 0;
    }
};

struct LuaScopeProgram
{
    std::unordered_map<uint16_t, int> handlers;
    std::unordered_map<uint16_t, int> canShowTopicHandlers;
    std::vector<uint16_t> onLoadEventIds;
    std::vector<uint16_t> onLeaveEventIds;
    std::vector<uint16_t> npcEnterHookEventIds;
    std::vector<uint16_t> npcExitHookEventIds;
    std::vector<uint16_t> houseTopicFilterHookEventIds;
    std::vector<uint16_t> houseTopicClickHookEventIds;
    std::vector<uint16_t> restFoodCostHookEventIds;
    std::vector<uint16_t> gameplayActionHookEventIds;
    std::vector<uint16_t> mapRefillHookEventIds;
    std::vector<uint16_t> mapTransitionHookEventIds;
    std::vector<uint16_t> monsterKilledHookEventIds;
    std::vector<uint16_t> monsterDamageHookEventIds;
    std::vector<uint16_t> chestOpenHookEventIds;
    std::vector<uint16_t> inventoryOpenHookEventIds;
    std::vector<uint16_t> dialogueTopicHookEventIds;
    std::array<std::vector<uint16_t>, ModHookNames.size()> modHooks;
    std::unordered_map<uint16_t, GameplayFilter> filters;
};

struct LuaExecutionContext
{
    const EventRuntime *pEventRuntime = nullptr;
    EventRuntimeState *pRuntimeState = nullptr;
    const EventRuntimeState *pReadonlyRuntimeState = nullptr;
    Party *pParty = nullptr;
    const Party *pReadonlyParty = nullptr;
    ISceneEventContext *pSceneEventContext = nullptr;
    const ISceneEventContext *pReadonlySceneEventContext = nullptr;
    PartySelector selector = {};
    std::optional<std::string> pendingMessageText;
    std::optional<bool> canShowTopicVisible;
    size_t initialMessageCount = 0;
    uint16_t currentEventId = 0;
    bool readonly = false;
    bool preservePendingOutputsOnBegin = false;
    bool preserveRuntimeOutputsOnBegin = false;
    bool allowStandaloneMapEventDialogueContext = true;
    bool executingGlobalHandler = false;
    // evt.OpenChest of a chest that stays shut ended the handler, as the original's interpreter does: not an error.
    bool handlerEndedByScript = false;
    // The error that ended it, so that another one after a mod's pcall is not taken for it.
    std::string handlerEndError;
    bool modHandlerFailed = false;
    // The questions this handler asked so far.
    uint32_t promptCount = 0;
};

}

struct LuaSessionCache
{
    Engine::LuaStateOwner lua;
    // Content mods' scripts' environments, when a program has any; after `lua`, so it goes before the state closes.
    std::unique_ptr<ModLuaSandbox> pModSandbox;
    std::optional<std::string> lastError;
    // The last event handler error logged, so a repeating timer that fails each time logs it once.
    std::string lastLoggedError;
    LuaScopeProgram localScope;
    LuaScopeProgram globalScope;
    LuaExecutionContext *pExecutionContext = nullptr;
};

namespace
{
void prepareRuntimeStateForEventExecution(
    EventRuntimeState &runtimeState,
    const ISceneEventContext *pSceneEventContext,
    bool clearPendingOutputs)
{
    runtimeState.lastAffectedMechanismIds.clear();
    runtimeState.openedChestIds.clear();
    runtimeState.openedChestRequests.clear();
    // The items events gave stay until the game hands them over (GameplayHeldItemController::
    // applyGrantedEventItemsToHeldInventory, which clears them): a dialogue's close runs its event in the frame's input
    // step and the hand-over comes after the world step, whose timers and hooks run events too. Cleared here, a timer
    // in that frame lost the item (MM9 Johannes's Book Key, 2026-11-08).
    runtimeState.clearHeldItemRequest = false;
    runtimeState.removedItemIds.clear();
    runtimeState.grantedAwardIds.clear();
    runtimeState.removedAwardIds.clear();

    if (clearPendingOutputs)
    {
        runtimeState.pendingDialogueContext.reset();
        runtimeState.pendingMapMove.reset();
        runtimeState.pendingMovie.reset();
        runtimeState.pendingRosterRecruit.reset();
        runtimeState.pendingReturnToMainMenu = false;
        runtimeState.pendingInputPrompt.reset();
    }

    runtimeState.pendingSounds.clear();
    runtimeState.actorHostilityRequests.clear();
    runtimeState.actorGroupHostilityRequests.clear();
    syncTimeVariablesFromSceneContext(runtimeState, pSceneEventContext);
}

LuaSessionCache *luaSessionFromLua(lua_State *pLuaState)
{
    lua_pushlightuserdata(pLuaState, &LuaSessionRegistryKey);
    lua_rawget(pLuaState, LUA_REGISTRYINDEX);
    LuaSessionCache *pSession = static_cast<LuaSessionCache *>(lua_touserdata(pLuaState, -1));
    lua_pop(pLuaState, 1);
    return pSession;
}

LuaExecutionContext *executionContextFromLua(lua_State *pLuaState)
{
    LuaSessionCache *pSession = luaSessionFromLua(pLuaState);
    return pSession != nullptr ? pSession->pExecutionContext : nullptr;
}

bool luaEventBoolean(lua_State *pLuaState, int index)
{
    if (lua_type(pLuaState, index) == LUA_TNUMBER)
    {
        return lua_tonumber(pLuaState, index) != 0.0;
    }

    return lua_toboolean(pLuaState, index) != 0;
}

const Party *readonlyParty(const LuaExecutionContext *pExecutionContext)
{
    if (pExecutionContext == nullptr)
    {
        return nullptr;
    }

    return pExecutionContext->readonly ? pExecutionContext->pReadonlyParty : pExecutionContext->pParty;
}

const ISceneEventContext *readonlySceneEventContext(const LuaExecutionContext *pExecutionContext)
{
    if (pExecutionContext == nullptr)
    {
        return nullptr;
    }

    return pExecutionContext->readonly
        ? pExecutionContext->pReadonlySceneEventContext
        : pExecutionContext->pSceneEventContext;
}

bool sceneEventContextIsIndoorMap(const LuaExecutionContext *pExecutionContext)
{
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<const IGameplayWorldRuntime *>(pSceneEventContext);
    return pWorldRuntime != nullptr && pWorldRuntime->isIndoorMap();
}

bool eventStringEndsWithIgnoreCase(const std::string &value, std::string_view suffix)
{
    if (value.size() < suffix.size())
    {
        return false;
    }

    const size_t offset = value.size() - suffix.size();

    for (size_t index = 0; index < suffix.size(); ++index)
    {
        const unsigned char valueCharacter = static_cast<unsigned char>(value[offset + index]);
        const unsigned char suffixCharacter = static_cast<unsigned char>(suffix[index]);

        if (std::tolower(valueCharacter) != std::tolower(suffixCharacter))
        {
            return false;
        }
    }

    return true;
}

bool moveToMapLeavesIndoorDungeon(
    const LuaExecutionContext *pExecutionContext,
    const EventRuntimeState::PendingMapMove &move)
{
    return sceneEventContextIsIndoorMap(pExecutionContext)
        && move.mapName.has_value()
        && !move.useMapStartPosition
        && eventStringEndsWithIgnoreCase(*move.mapName, ".odm");
}

EventRuntimeState *writableRuntimeState(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->readonly)
    {
        return nullptr;
    }

    return pExecutionContext->pRuntimeState;
}

const EventRuntimeState *readableRuntimeState(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr)
    {
        return nullptr;
    }

    return pExecutionContext->readonly ? pExecutionContext->pReadonlyRuntimeState : pExecutionContext->pRuntimeState;
}

// Text a script shows, in the interface language: the map's own translation first ("map:oute3"), then the world's and
// the shared one (docs/LOCALIZATION.md). English when no language is active.
std::string localizedEventText(lua_State *pLuaState, std::string_view english)
{
    // A content mod's handler speaks through the mod's own catalogue, never the game's.
    if (const ModLuaSandbox *pSandbox = ModLuaSandbox::fromState(pLuaState); pSandbox != nullptr)
    {
        if (const std::string_view owner = pSandbox->currentOwner(); !owner.empty())
        {
            return Engine::localizeOwned(english, owner, "");
        }
    }

    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const std::string context = pRuntimeState != nullptr ? Engine::mapTextContext(pRuntimeState->mapFileName) : "";
    return Engine::localize(english, context);
}

const Party *readableParty(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    return pExecutionContext != nullptr ? readonlyParty(pExecutionContext) : nullptr;
}

Party *writableParty(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->readonly)
    {
        return nullptr;
    }

    return pExecutionContext->pParty;
}

const EventRuntime *readableEventRuntime(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    return pExecutionContext != nullptr ? pExecutionContext->pEventRuntime : nullptr;
}

std::vector<size_t> selectedTargetMemberIndices(lua_State *pLuaState, bool usePartyWideInventory = false)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    if (pExecutionContext != nullptr && usePartyWideInventory
        && pExecutionContext->selector.kind == PartySelectorKind::None)
    {
        // Unselected inventory removal must search the same party-wide scope as Cmp/HasItem.
        return resolveTargetMemberIndices({PartySelectorKind::All, 0}, readableParty(pLuaState));
    }
    return pExecutionContext != nullptr ? resolveTargetMemberIndices(pExecutionContext->selector, readableParty(pLuaState))
                                        : std::vector<size_t>();
}

// Who an item is subtracted from. Under "Current" the active member gives it up first, else the first member who has
// it: Cmp/HasItem find an item on anyone, and scripts check the party before taking from the active member (MM8's
// Conflux Key, out02 event 75). Other selectors keep their own members.
std::vector<size_t> inventorySubtractTargetMemberIndices(lua_State *pLuaState)
{
    std::vector<size_t> targets = selectedTargetMemberIndices(pLuaState, true);
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const Party *pParty = readableParty(pLuaState);

    if (pExecutionContext == nullptr
        || pParty == nullptr
        || pExecutionContext->selector.kind != PartySelectorKind::Current)
    {
        return targets;
    }

    for (size_t memberIndex = 0; memberIndex < pParty->members().size(); ++memberIndex)
    {
        if (std::find(targets.begin(), targets.end(), memberIndex) == targets.end())
        {
            targets.push_back(memberIndex);
        }
    }

    return targets;
}

int luaBeginEvent(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pExecutionContext != nullptr && pRuntimeState != nullptr)
    {
        pExecutionContext->currentEventId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 1));
        pExecutionContext->selector = {};
        pExecutionContext->pendingMessageText.reset();
        if (!pExecutionContext->preserveRuntimeOutputsOnBegin)
        {
            prepareRuntimeStateForEventExecution(
                *pRuntimeState,
                pExecutionContext->pSceneEventContext,
                !pExecutionContext->preservePendingOutputsOnBegin);
        }
    }

    return 0;
}

// evt._RunReplacedEvent(handler, step?): runs the handler a content mod's replacement took the place of
// (__modapi.original) as the game's own code. What the mod queued before it stays, and the mod's ForPlayer choice is
// back after it. Returns whether it asked the player something.
int luaRunReplacedEvent(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ModLuaSandbox *pSandbox = ModLuaSandbox::fromState(pLuaState);
    luaL_checktype(pLuaState, 1, LUA_TFUNCTION);
    lua_settop(pLuaState, 2);

    if (pExecutionContext == nullptr || pSandbox == nullptr)
    {
        return 0;
    }

    bool failed = false;
    bool asked = false;

    // lua_error does not return: nothing with a destructor may live past this block.
    {
        const PartySelector selector = pExecutionContext->selector;
        const bool preserveRuntimeOutputs = std::exchange(pExecutionContext->preserveRuntimeOutputsOnBegin, true);
        const uint32_t promptCount = pExecutionContext->promptCount;
        std::optional<std::string> pendingMessageText = pExecutionContext->pendingMessageText;
        const EventRuntimeState *pState = pExecutionContext->pRuntimeState;
        // The mod's messages are not the event's: its question still shows its text, and the other way round.
        const size_t modMessageCount = pState != nullptr ? pState->messages.size() : 0u;
        const size_t outerMessageCount = std::exchange(pExecutionContext->initialMessageCount, modMessageCount);
        pSandbox->enterGameCode();
        failed = lua_pcall(pLuaState, 1, 0, 0) != LUA_OK;
        pSandbox->leaveGameCode();
        pExecutionContext->pendingMessageText = std::move(pendingMessageText);
        pExecutionContext->initialMessageCount = pState != nullptr && pState->messages.size() > modMessageCount
            ? pState->messages.size() : outerMessageCount;
        pExecutionContext->selector = selector;
        pExecutionContext->preserveRuntimeOutputsOnBegin = preserveRuntimeOutputs;
        const EventRuntimeState *pRuntimeState = pExecutionContext->pRuntimeState;
        asked = pExecutionContext->promptCount != promptCount && pRuntimeState != nullptr
            && pRuntimeState->pendingInputPrompt
            && pRuntimeState->pendingInputPrompt->eventId == pExecutionContext->currentEventId;
    }

    if (failed)
    {
        return lua_error(pLuaState);
    }

    lua_pushboolean(pLuaState, asked);
    return 1;
}

int luaPromptCount(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    lua_pushinteger(pLuaState, pExecutionContext != nullptr ? pExecutionContext->promptCount : 0);
    return 1;
}

int luaBeginCanShowTopic(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext != nullptr)
    {
        pExecutionContext->currentEventId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 1));
        pExecutionContext->selector = {};
        pExecutionContext->pendingMessageText.reset();
        pExecutionContext->canShowTopicVisible.reset();
    }

    return 0;
}

std::string luaDebugSourceName(const lua_Debug &debugInfo)
{
    const char *pSource = debugInfo.source != nullptr ? debugInfo.source : debugInfo.short_src;

    if (pSource == nullptr || pSource[0] == '\0')
    {
        return "lua";
    }

    if (pSource[0] == '@')
    {
        return std::string(pSource + 1);
    }

    return std::string(pSource);
}

int luaDebugPrint(lua_State *pLuaState)
{
    lua_Debug debugInfo = {};
    std::string sourceName = "lua";
    int lineNumber = 0;

    if (lua_getstack(pLuaState, 1, &debugInfo) != 0
        && lua_getinfo(pLuaState, "Sl", &debugInfo) != 0)
    {
        sourceName = luaDebugSourceName(debugInfo);
        lineNumber = debugInfo.currentline;
    }

    std::string message;
    const int argumentCount = lua_gettop(pLuaState);

    for (int argumentIndex = 1; argumentIndex <= argumentCount; ++argumentIndex)
    {
        if (argumentIndex > 1)
        {
            message += '\t';
        }

        size_t length = 0;
        const char *pText = luaL_tolstring(pLuaState, argumentIndex, &length);

        if (pText != nullptr)
        {
            message.append(pText, length);
        }

        lua_pop(pLuaState, 1);
    }

    std::cout << '[' << sourceName << ':' << lineNumber << "]: " << message << '\n';
    return 0;
}

int luaForPlayer(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext != nullptr)
    {
        pExecutionContext->selector = decodePartySelector(static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)));
    }

    return 0;
}

// The running handler's gifts where another player could share them: null in a game of one party.
EventRuntimeState::HandlerGifts *sharedHandlerGifts(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    return pRuntimeState != nullptr && !pRuntimeState->coopParties.empty() ? &pRuntimeState->handlerGifts : nullptr;
}

void keepHandlerGiftsPersonal(lua_State *pLuaState)
{
    if (EventRuntimeState::HandlerGifts *pGifts = sharedHandlerGifts(pLuaState))
    {
        pGifts->personal = true;
    }
}

enum class HandlerWrite
{
    Add,
    Set,
    Subtract,
};

bool isTemporaryBonus(EventRuntime::VariableKind kind)
{
    return kind == EventRuntime::VariableKind::ActualStat || kind == EventRuntime::VariableKind::StatBonus
        || kind == EventRuntime::VariableKind::ResistanceBonus
        || kind == EventRuntime::VariableKind::ArmorClassBonus;
}

// Notes a variable a handler is about to write, for shareHandlerGifts.
void noteHandlerWrite(
    lua_State *pLuaState,
    const EventRuntime::VariableRef &variable,
    int32_t value,
    HandlerWrite write,
    const std::vector<size_t> &targetMemberIndices)
{
    EventRuntimeState::HandlerGifts *pGifts = sharedHandlerGifts(pLuaState);
    const Party *pParty = readableParty(pLuaState);

    if (pGifts == nullptr || pParty == nullptr)
    {
        return;
    }

    using Kind = EventRuntime::VariableKind;
    const EvtVariable variableId = static_cast<EvtVariable>(variable.tag);
    const bool raises = write != HandlerWrite::Subtract && value > 0;
    const bool lowers = write == HandlerWrite::Subtract ? value > 0 : write == HandlerWrite::Add && value < 0;

    switch (variable.kind)
    {
        case Kind::QBits:
        case Kind::MapPersistent:
            if (variable.kind == Kind::MapPersistent
                && std::find(pGifts->doseCounters.begin(), pGifts->doseCounters.end(), variable.index)
                    != pGifts->doseCounters.end())
            {
                return;
            }

            pGifts->usedUp = pGifts->usedUp
                || (raises
                    && EventRuntime::getVariableValue(
                        *readableRuntimeState(pLuaState), variable, pParty, std::nullopt) == 0);
            return;

        case Kind::Condition:
            pGifts->personal = pGifts->personal || write != HandlerWrite::Subtract;
            return;

        case Kind::ClassId:
            pGifts->personal = true;
            return;

        case Kind::Age:
            pGifts->personal = pGifts->personal || raises;
            return;

        case Kind::Gold:
        case Kind::GoldInBank:
        case Kind::Food:
        case Kind::Experience:
        case Kind::CurrentHealth:
        case Kind::CurrentSpellPoints:
            // An item handed over is not a price here: a quest's reward is everyone's (its experience is).
            pGifts->personal = pGifts->personal || lowers;
            return;

        case Kind::PartyState:
            if (variableId == EvtVariable::PlayerBits)
            {
                pGifts->personal = pGifts->personal || raises;
                return;
            }

            if (variableId != EvtVariable::NumSkillPoints)
            {
                return;
            }

            break;

        case Kind::BaseStat:
        case Kind::BaseResistance:
            break;

        default:
            if (!isTemporaryBonus(variable.kind))
            {
                return;
            }

            break;
    }

    if (lowers)
    {
        pGifts->personal = true;
        return;
    }

    // SetValue of a bonus raises it to the value. No event sets a permanent stat, and AddValue of an armour class
    // bonus does nothing.
    const bool raisedTo = write == HandlerWrite::Set;

    if (!raises || (raisedTo && !isTemporaryBonus(variable.kind))
        || (!raisedTo && variable.kind == Kind::ArmorClassBonus))
    {
        return;
    }

    const auto found = std::find_if(pGifts->gifts.begin(), pGifts->gifts.end(),
        [&](const EventRuntimeState::HandlerGifts::Gift &gift)
        { return gift.rawId == variable.rawId && gift.raisedTo == raisedTo; });
    EventRuntimeState::HandlerGifts::Gift &gift =
        found != pGifts->gifts.end() ? *found : pGifts->gifts.emplace_back();
    gift.rawId = variable.rawId;
    gift.raisedTo = raisedTo;
    gift.amounts.resize(pParty->memberCount());
    // Players.All, or a script's own loop over a party of one.
    const PartySelectorKind selector = executionContextFromLua(pLuaState)->selector.kind;
    gift.everyMember = gift.everyMember || selector == PartySelectorKind::All
        || (selector == PartySelectorKind::Member && pParty->memberCount() == 1);

    for (const size_t memberIndex : targetMemberIndices)
    {
        if (memberIndex < gift.amounts.size())
        {
            int32_t &amount = gift.amounts[memberIndex];
            amount = raisedTo ? std::max(amount, value) : amount + value;
        }
    }
}

int luaShareGift(lua_State *pLuaState)
{
    if (EventRuntimeState::HandlerGifts *pGifts = sharedHandlerGifts(pLuaState))
    {
        pGifts->usedUp = true;
    }

    return 0;
}

// The variable for good that a bonus until rest is one of, for its name.
std::optional<EvtVariable> variableOfTemporaryBonus(uint32_t rawId)
{
    switch (static_cast<EvtVariable>(rawId & 0xFFFFu))
    {
        case EvtVariable::MightBonus:
        case EvtVariable::ActualMight: return EvtVariable::BaseMight;
        case EvtVariable::IntellectBonus:
        case EvtVariable::ActualIntellect: return EvtVariable::BaseIntellect;
        case EvtVariable::PersonalityBonus:
        case EvtVariable::ActualPersonality: return EvtVariable::BasePersonality;
        case EvtVariable::EnduranceBonus:
        case EvtVariable::ActualEndurance: return EvtVariable::BaseEndurance;
        case EvtVariable::SpeedBonus:
        case EvtVariable::ActualSpeed: return EvtVariable::BaseSpeed;
        case EvtVariable::AccuracyBonus:
        case EvtVariable::ActualAccuracy: return EvtVariable::BaseAccuracy;
        case EvtVariable::LuckBonus:
        case EvtVariable::ActualLuck: return EvtVariable::BaseLuck;
        case EvtVariable::FireResistanceBonus: return EvtVariable::FireResistance;
        case EvtVariable::AirResistanceBonus: return EvtVariable::AirResistance;
        case EvtVariable::WaterResistanceBonus: return EvtVariable::WaterResistance;
        case EvtVariable::EarthResistanceBonus: return EvtVariable::EarthResistance;
        case EvtVariable::SpiritResistanceBonus: return EvtVariable::SpiritResistance;
        case EvtVariable::MindResistanceBonus: return EvtVariable::MindResistance;
        case EvtVariable::BodyResistanceBonus: return EvtVariable::BodyResistance;
        case EvtVariable::LightResistanceBonus: return EvtVariable::LightResistance;
        case EvtVariable::DarkResistanceBonus: return EvtVariable::DarkResistance;
        case EvtVariable::PhysicalResistanceBonus: return EvtVariable::PhysicalResistance;
        case EvtVariable::MagicResistanceBonus: return EvtVariable::MagicResistance;
        default: return std::nullopt;
    }
}

std::string temporaryBonusText(const std::string &englishStat, int32_t amount)
{
    return Engine::tr("{stat} +{amount} (Temporary)", {{"stat", Engine::tr(englishStat)}, {"amount", amount}});
}

std::string sharedGiftText(uint32_t rawId, int32_t amount)
{
    if (const std::optional<std::string> text = formatPermanentVariableStatusText(rawId, amount))
    {
        return *text;
    }

    if (const std::optional<EvtVariable> variable = variableOfTemporaryBonus(rawId))
    {
        return temporaryBonusText(permanentVariableDisplayName(static_cast<uint32_t>(*variable)).value_or(""), amount);
    }

    switch (static_cast<EvtVariable>(rawId & 0xFFFFu))
    {
        case EvtVariable::NumSkillPoints:
            return Engine::trn(
                "+{count} skill point", "+{count} skill points", uint64_t(amount), {{"count", amount}});

        case EvtVariable::ArmorClassBonus:
            return temporaryBonusText(std::string(Engine::trNoop("Armor Class")), amount);

        default:
            return std::string();
    }
}

// Whether it raised anything (nothing goes above 255).
bool giveSharedGift(
    Party &party,
    const EventRuntime::VariableRef &variable,
    bool raisedTo,
    int32_t amount,
    const std::vector<size_t> &memberIndices)
{
    bool raised = false;

    for (const size_t memberIndex : memberIndices)
    {
        Character *pMember = party.member(memberIndex);

        if (pMember == nullptr)
        {
            continue;
        }

        if (variable.kind == EventRuntime::VariableKind::PartyState)
        {
            pMember->skillPoints += amount;
            raised = true;
            continue;
        }

        if (variable.kind == EventRuntime::VariableKind::ArmorClassBonus)
        {
            raised = raised || pMember->armorClassModifier < amount;
            pMember->armorClassModifier = std::max(pMember->armorClassModifier, amount);
            continue;
        }

        const int32_t current = readCharacterVariableValue(*pMember, variable.rawId);
        writeCharacterVariableValue(
            *pMember, variable.rawId, raisedTo ? std::max(current, amount) : current + amount);
        raised = raised || readCharacterVariableValue(*pMember, variable.rawId) > current;

        if (variable.kind == EventRuntime::VariableKind::BaseStat)
        {
            GameMechanics::refreshCharacterBaseResources(*pMember, false, party.classMultiplierTable());
        }
    }

    if (isTemporaryBonus(variable.kind))
    {
        party.rebuildMagicalBonusesFromBuffs();
    }

    return raised;
}

// Co-op: a shrine or an altar the running handler used up for the whole world gives every player what it gave the
// acting one. What the whole party got every member of the others gets; what one character got, their active member.
// A bonus until rest is shared only where it was the whole party's. A bonus for a while (MM9's stat stones) always is
// and always goes to every party: the stone's mark is the map's.
void shareHandlerGifts(EventRuntimeState &runtimeState, const Party &giver)
{
    const EventRuntimeState::HandlerGifts &given = runtimeState.handlerGifts;

    const std::vector<EventRuntimeState::HandlerGifts::Gift> gifts =
        given.usedUp && !given.personal ? given.gifts : std::vector<EventRuntimeState::HandlerGifts::Gift>();

    if (gifts.empty() && given.statBuffs.empty())
    {
        return;
    }

    for (Party *pParty : runtimeState.coopParties)
    {
        if (pParty == &giver)
        {
            continue;
        }

        std::string texts;
        bool shared = false;

        for (const EventRuntimeState::HandlerGifts::StatBuff &buff : given.statBuffs)
        {
            // Party::applyTemporaryPrimaryStatBonus's order.
            static constexpr std::array<EvtVariable, 6> Stats = {EvtVariable::BaseMight,
                EvtVariable::BaseIntellect, EvtVariable::BasePersonality, EvtVariable::BaseEndurance,
                EvtVariable::BaseSpeed, EvtVariable::BaseAccuracy};

            if (buff.statIndex >= Stats.size() || buff.power <= 0 || buff.seconds <= 0.0f)
            {
                continue;
            }

            pParty->applyTemporaryPrimaryStatBonus(buff.statIndex, buff.power, buff.seconds);
            texts += (texts.empty() ? "" : ", ") + temporaryBonusText(
                permanentVariableDisplayName(static_cast<uint32_t>(Stats[buff.statIndex])).value_or(""), buff.power);
            shared = true;
        }

        for (const EventRuntimeState::HandlerGifts::Gift &gift : gifts)
        {
            const auto [least, most] = std::minmax_element(gift.amounts.begin(), gift.amounts.end());

            if (most == gift.amounts.end() || *most <= 0)
            {
                continue;
            }

            // A script's loop over the members gave each of them the gift, not one of them all of it.
            const bool everyMember = gift.everyMember || (gift.amounts.size() > 1 && *least > 0);
            const EventRuntime::VariableRef variable = EventRuntime::decodeVariable(gift.rawId);

            if (isTemporaryBonus(variable.kind) && !everyMember)
            {
                continue;
            }

            const int32_t amount = everyMember && *least > 0 ? *least : *most;

            if (!giveSharedGift(*pParty, variable, gift.raisedTo, amount, resolveTargetMemberIndices(
                    {everyMember ? PartySelectorKind::All : PartySelectorKind::Current, 0}, pParty)))
            {
                continue;
            }

            const std::string text = sharedGiftText(gift.rawId, amount);
            texts += (texts.empty() || text.empty() ? "" : ", ") + text;
            shared = true;
        }

        const Character *pGiver = giver.activeMember();

        if (shared && pGiver != nullptr)
        {
            runtimeState.coopNotices.emplace_back(pParty, texts.empty()
                ? Engine::tr("{name} shares a blessing.", {{"name", pGiver->name}})
                : Engine::tr("{name} shares a blessing: {gift}", {{"name", pGiver->name}, {"gift", texts}}));
        }
    }
}

int luaCompare(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const uint64_t rawVariableId = static_cast<uint64_t>(luaL_checkinteger(pLuaState, 1));
    const int32_t compareValue = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));

    const EventRuntime::VariableRef compared = EventRuntime::decodeVariable(rawVariableId);

    if (compared.kind == EventRuntime::VariableKind::ClassId)
    {
        keepHandlerGiftsPersonal(pLuaState);
    }
    else if (compared.kind == EventRuntime::VariableKind::MapPersistent && compareValue > 1)
    {
        if (EventRuntimeState::HandlerGifts *pGifts = sharedHandlerGifts(pLuaState))
        {
            pGifts->doseCounters.push_back(compared.index);
        }
    }

    lua_pushboolean(
        pLuaState,
        evaluateCompareValue(
            *readableRuntimeState(pLuaState),
            rawVariableId,
            compareValue,
            readableParty(pLuaState),
            selectedTargetMemberIndices(pLuaState),
            pExecutionContext == nullptr || pExecutionContext->selector.kind == PartySelectorKind::None,
            readonlySceneEventContext(pExecutionContext)));
    return 1;
}

int luaHasEverOwnedItem(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    lua_pushboolean(pLuaState, pParty != nullptr && pParty->hasEverOwnedItem(itemId));
    return 1;
}

int luaHasItemAnywhere(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    lua_pushboolean(pLuaState, pParty != nullptr && pParty->hasItemAnywhere(itemId));
    return 1;
}

int luaHasQuestBit(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const uint32_t qbitId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    lua_pushboolean(pLuaState, pParty != nullptr && pParty->campaign().hasQuestBit(qbitId));
    return 1;
}

int luaSetQuestBit(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t qbitId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));

    if (pParty != nullptr && pRuntimeState != nullptr)
    {
        EventRuntimeState::HandlerGifts *pGifts = sharedHandlerGifts(pLuaState);

        if (pGifts != nullptr && !pParty->campaign().hasQuestBit(qbitId))
        {
            pGifts->usedUp = true;
        }

        EventRuntime::setQuestBitValue(
            *pRuntimeState,
            *pParty,
            qbitId,
            true,
            selectedTargetMemberIndices(pLuaState));
    }

    return 0;
}

// Explicit presentation only: all party portraits and the quest sound, independent of ForPlayer and journal QBits.
int luaQuestCompleteFeedback(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pParty == nullptr || pRuntimeState == nullptr)
    {
        return 0;
    }

    std::vector<size_t> memberIndices;
    memberIndices.reserve(pParty->members().size());

    for (size_t memberIndex = 0; memberIndex < pParty->members().size(); ++memberIndex)
    {
        memberIndices.push_back(memberIndex);
    }

    queuePortraitFxRequest(*pRuntimeState, PortraitFxEventKind::QuestComplete, pParty, memberIndices);
    return 0;
}

int luaClearQuestBit(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t qbitId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));

    if (pParty != nullptr && pRuntimeState != nullptr)
    {
        EventRuntime::setQuestBitValue(*pRuntimeState, *pParty, qbitId, false);
    }

    return 0;
}

int luaGetPartyPosition(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<const IGameplayWorldRuntime *>(pSceneEventContext);

    lua_pushinteger(pLuaState, pWorldRuntime != nullptr ? std::lround(pWorldRuntime->partyX()) : 0);
    lua_pushinteger(pLuaState, pWorldRuntime != nullptr ? std::lround(pWorldRuntime->partyY()) : 0);
    lua_pushinteger(pLuaState, pWorldRuntime != nullptr ? std::lround(pWorldRuntime->partyFootZ()) : 0);
    return 3;
}

// evt.IsTurnBased(): true while turn-based combat runs on the current map.
int luaIsTurnBased(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<const IGameplayWorldRuntime *>(pSceneEventContext);
    lua_pushboolean(pLuaState,
        pWorldRuntime != nullptr && pWorldRuntime->turnBasedActorMode() != ActorTurnBasedMode::RealTime ? 1 : 0);
    return 1;
}

// evt.FloorHeight(x, y[, z]): the floor height under a point, or nil (IGameplayWorldRuntime::eventFloorHeight).
int luaFloorHeight(lua_State *pLuaState)
{
    const float x = static_cast<float>(luaL_checknumber(pLuaState, 1));
    const float y = static_cast<float>(luaL_checknumber(pLuaState, 2));
    const std::optional<float> z = lua_isnoneornil(pLuaState, 3)
        ? std::nullopt
        : std::optional<float>(static_cast<float>(luaL_checknumber(pLuaState, 3)));
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<const IGameplayWorldRuntime *>(pSceneEventContext);
    const std::optional<float> floorHeight =
        pWorldRuntime != nullptr ? pWorldRuntime->eventFloorHeight(x, y, z) : std::nullopt;

    if (floorHeight)
    {
        lua_pushnumber(pLuaState, *floorHeight);
    }
    else
    {
        lua_pushnil(pLuaState);
    }

    return 1;
}

// evt.TownPortalRefusal(): why a Town Portal would be refused here and now (the map forbids it; the ruleset refuses it
// with enemies near), or nil when one would open (PartySpellSystem::townPortalRefusal; Kore's and Hesper's way home).
int luaTownPortalRefusal(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<const IGameplayWorldRuntime *>(pSceneEventContext);
    const std::optional<std::string> refusal = pParty != nullptr && pWorldRuntime != nullptr
        ? PartySpellSystem::townPortalRefusal(*pParty, *pWorldRuntime)
        : std::nullopt;

    if (refusal)
    {
        lua_pushstring(pLuaState, refusal->c_str());
    }
    else
    {
        lua_pushnil(pLuaState);
    }

    return 1;
}

int luaGetEnemyDetectorState(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<const IGameplayWorldRuntime *>(pSceneEventContext);
    bool yellow = false;
    bool red = false;

    if (pWorldRuntime != nullptr)
    {
        for (size_t actorIndex = 0; actorIndex < pWorldRuntime->mapActorCount(); ++actorIndex)
        {
            GameplayRuntimeActorState actorState = {};

            if (!pWorldRuntime->actorRuntimeState(actorIndex, actorState)
                || actorState.isDead
                || actorState.isInvisible
                || !actorState.hostileToParty
                || !actorState.hasDetectedParty)
            {
                continue;
            }

            yellow = true;

            if (actorState.combatTargetingParty)
            {
                red = true;
                break;
            }
        }
    }

    lua_pushboolean(pLuaState, yellow);
    lua_pushboolean(pLuaState, red);
    return 2;
}

int luaSetMapActorPosition(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const size_t actorIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const float x = static_cast<float>(luaL_checknumber(pLuaState, 2));
    const float y = static_cast<float>(luaL_checknumber(pLuaState, 3));
    const float z = static_cast<float>(luaL_checknumber(pLuaState, 4));
    // A fifth argument true (Kore W-12, indoors): a walker put in the air, ungrounded, falls from there.
    const bool inAir = lua_gettop(pLuaState) >= 5 && luaEventBoolean(pLuaState, 5);
    lua_pushboolean(
        pLuaState,
        pSceneEventContext != nullptr
            && (inAir ? pSceneEventContext->setMapActorPositionInAir(actorIndex, x, y, z)
                      : pSceneEventContext->setMapActorPosition(actorIndex, x, y, z)));
    return 1;
}

// evt.MoveActorTo(actorIndex, x, y, z[, arrivalEvent[, run]]): the map actor walks (run: runs) to the point by the
// path planner, whatever it would do by itself, and stops there; its arrival runs arrivalEvent (0 or left out: none)
// at the world's next update, with the hook context's actor index (EventRuntimeState::ScriptedActorMove). A new move
// replaces the actor's last. Returns whether there is such an actor.
int luaMoveActorTo(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    EventRuntimeState::ScriptedActorMove move = {};
    move.point = {
        static_cast<float>(luaL_checknumber(pLuaState, 2)),
        static_cast<float>(luaL_checknumber(pLuaState, 3)),
        static_cast<float>(luaL_checknumber(pLuaState, 4)),
    };
    move.arrivalEventId = static_cast<uint16_t>(std::clamp<lua_Integer>(luaL_optinteger(pLuaState, 5, 0), 0, 65535));
    move.run = lua_gettop(pLuaState) >= 6 && luaEventBoolean(pLuaState, 6);
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;

    if (pRuntimeState == nullptr || pSceneEventContext == nullptr || actorIndex < 0
        || !pSceneEventContext->mapActorPosition(size_t(actorIndex), x, y, z))
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    pRuntimeState->scriptedActorMoves[uint32_t(actorIndex)] = move;
    lua_pushboolean(pLuaState, 1);
    return 1;
}

// evt.SetRestAlarm([gameMinutes]): a rest or wait that would pass that game minute stops there, interrupted (no
// healing); no argument clears it. Runtime only: a script arms it again on load.
int luaSetRestAlarm(lua_State *pLuaState)
{
    if (EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState))
    {
        pRuntimeState->restAlarmGameMinutes = lua_isnumber(pLuaState, 1)
            ? std::optional<float>(float(lua_tonumber(pLuaState, 1)))
            : std::nullopt;
    }
    return 0;
}

// evt.StopActorMove(actorIndex): ends the actor's evt.MoveActorTo where it stands, without its arrival event. Returns
// whether it was moving.
int luaStopActorMove(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    lua_pushboolean(pLuaState, pRuntimeState != nullptr && actorIndex >= 0
        && pRuntimeState->scriptedActorMoves.erase(uint32_t(actorIndex)) > 0);
    return 1;
}

// evt.IsActorMoving(actorIndex): whether an evt.MoveActorTo of the actor has not arrived yet.
int luaIsActorMoving(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    lua_pushboolean(pLuaState, pRuntimeState != nullptr && actorIndex >= 0
        && pRuntimeState->scriptedActorMoves.contains(uint32_t(actorIndex)));
    return 1;
}

// evt.SetActorTarget(actorIndex, "party" | targetActorIndex): the map actor goes for the party or the other actor at
// once (ISceneEventContext::setMapActorTarget: MM9's GetPlayer / GetMe, a caged or summoned monster let loose).
// Returns whether it took the target.
int luaSetActorTarget(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    std::optional<size_t> targetActorIndex;

    if (lua_type(pLuaState, 2) == LUA_TSTRING)
    {
        luaL_argcheck(pLuaState, std::strcmp(lua_tostring(pLuaState, 2), "party") == 0, 2,
            "\"party\" or an actor index");
    }
    else
    {
        const lua_Integer target = luaL_checkinteger(pLuaState, 2);
        luaL_argcheck(pLuaState, target >= 0, 2, "actor index must not be negative");
        targetActorIndex = size_t(target);
    }

    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && actorIndex >= 0
        && pSceneEventContext->setMapActorTarget(size_t(actorIndex), targetActorIndex));
    return 1;
}

// evt.SetActorImmobile(actorIndex, immobile): the actor's `immobile` placement (ISceneEventContext::
// setMapActorImmobile, saved with the map): false lets it walk as its AI decides (MM9's BaseInit or AddEnemy on an
// actor the map placed still). Returns whether there is such an actor.
int luaSetActorImmobile(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    const bool immobile = luaEventBoolean(pLuaState, 2);
    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && actorIndex >= 0
        && pSceneEventContext->setMapActorImmobile(size_t(actorIndex), immobile));
    return 1;
}

// evt.SetActorRoutine(actorIndex[, name]): the MM9 routine (scene mm9_ai.routines) the map actor runs while it holds
// no target, from its first step; no name (nil or ""): none, it wanders and idles by its placement. Without a call it
// runs its `default`. Runtime only: a map script sets it again on load (a ceremony from the hour).
int luaSetActorRoutine(lua_State *pLuaState)
{
    if (EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState))
    {
        const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
        pRuntimeState->actorRoutines[uint32_t(actorIndex)] = luaL_optstring(pLuaState, 2, "");
    }

    return 0;
}

// evt.AttachActorItem(actorIndex, model, node): the actor holds the item's model on its model's node (MM9's
// AttachProp), replacing what that node held; saved with the map. evt.DetachActorItem(actorIndex[, node]): it puts
// down the node's item, or all it holds (DetachProp). Both return whether there is such an actor.
int luaAttachActorItem(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    const std::string model = luaL_checkstring(pLuaState, 2);
    const std::string node = luaL_checkstring(pLuaState, 3);
    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && actorIndex >= 0
        && pSceneEventContext->attachMapActorItem(size_t(actorIndex), model, node));
    return 1;
}

int luaDetachActorItem(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    const std::string node = luaL_optstring(pLuaState, 2, "");
    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && actorIndex >= 0
        && pSceneEventContext->detachMapActorItem(size_t(actorIndex), node));
    return 1;
}

// evt.KillMapActor(actorIndex): the living actor dies (ISceneEventContext::killMapActor). Returns whether it did.
int luaKillMapActor(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const size_t actorIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && pSceneEventContext->killMapActor(actorIndex));
    return 1;
}

// evt.AddMonsterLoot(actorIndex, itemId[, {identified = true}]): the item joins a dead or dying actor's loot beside
// what it already holds, to be looted with it (ISceneEventContext::addMapActorLootItem), where evt.SetMonsterItem's
// items take the place of its rolled item. A kill hook's drop: nothing reaches the party or the cursor until it loots
// the corpse. Returns whether the item went in (false for a living actor or none).
int luaAddMonsterLoot(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr && !pExecutionContext->readonly
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    const uint32_t itemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 2)));
    std::optional<bool> identified;

    if (lua_istable(pLuaState, 3))
    {
        lua_getfield(pLuaState, 3, "identified");

        if (!lua_isnil(pLuaState, -1))
        {
            identified = luaEventBoolean(pLuaState, -1);
        }

        lua_pop(pLuaState, 1);
    }

    const Party *pParty = readableParty(pLuaState);
    const ItemTable *pItemTable = pParty != nullptr ? pParty->itemTable() : nullptr;

    if (pSceneEventContext == nullptr || actorIndex < 0 || itemId == 0 || pItemTable == nullptr
        || pItemTable->get(itemId) == nullptr)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    InventoryItem item = ItemGenerator::makeInventoryItem(itemId, *pItemTable, ItemGenerationMode::MonsterLoot);

    if (identified)
    {
        item.identified = *identified;
    }

    lua_pushboolean(pLuaState, pSceneEventContext->addMapActorLootItem(size_t(actorIndex), item) ? 1 : 0);
    return 1;
}

// evt.ReviveMapActor(actorIndex): the dead actor stands again at its home (ISceneEventContext::reviveMapActor).
// Returns whether it did.
int luaReviveMapActor(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && actorIndex >= 0
        && pSceneEventContext->reviveMapActor(size_t(actorIndex)));
    return 1;
}

// evt.CallMapHook(name): the active map's event titled "hook:<name>" runs after this event (EventRuntimeState::
// mapHookRequests). A map defines a hook as an ordinary event with that title; nothing runs on a map without one.
int luaCallMapHook(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const std::string name = sanitizeEventString(luaL_checkstring(pLuaState, 1));

    if (pRuntimeState != nullptr && !name.empty())
    {
        pRuntimeState->mapHookRequests.push_back(name);
    }

    return 0;
}

// evt.GetMapActorHp(actorIndex) -> hp, maxHp (ISceneEventContext::mapActorHp); nil for no such actor.
int luaGetMapActorHp(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    int hp = 0;
    int maxHp = 0;

    if (pSceneEventContext == nullptr || actorIndex < 0
        || !pSceneEventContext->mapActorHp(size_t(actorIndex), hp, maxHp))
    {
        lua_pushnil(pLuaState);
        return 1;
    }

    lua_pushinteger(pLuaState, hp);
    lua_pushinteger(pLuaState, maxHp);
    return 2;
}

// evt.SetMapActorHp(actorIndex, hp): the living actor's hit points become hp, within 1 and its maximum
// (ISceneEventContext::setMapActorHp). Returns whether there was such a living actor.
int luaSetMapActorHp(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    const lua_Integer hp = luaL_checkinteger(pLuaState, 2);
    // Both scene runtimes hold full-width HP and clamp to the actor's current maximum. A legacy 16-bit
    // ceiling here could turn a scripted heal into damage on a high-level MAW monster.
    const int value = int(std::clamp<lua_Integer>(hp, 1, std::numeric_limits<int>::max()));
    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && actorIndex >= 0
        && pSceneEventContext->setMapActorHp(size_t(actorIndex), value));
    return 1;
}

// evt.SetMm9ActorCanReceiveDamage(actorIndex, on): MM9's SetPropNumber CanDamage on a map actor
// (ISceneEventContext::setMm9ActorCanReceiveDamage). Returns whether there was such an actor.
int luaSetMm9ActorCanReceiveDamage(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    const bool canReceiveDamage = luaEventBoolean(pLuaState, 2);
    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && actorIndex >= 0
        && pSceneEventContext->setMm9ActorCanReceiveDamage(size_t(actorIndex), canReceiveDamage));
    return 1;
}

// evt.TurnActor(actorIndex[, seconds]) / evt.TurnGroup(group[, seconds]): the actor or group fights for the party,
// its own faction included, for the seconds (none: for good). Returns whether any was turned.
int turnMapActorsFromLua(lua_State *pLuaState, bool byGroup)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer id = luaL_checkinteger(pLuaState, 1);
    const float seconds = static_cast<float>(luaL_optnumber(pLuaState, 2, 0.0));
    const bool turned = pSceneEventContext != nullptr && id >= 0
        && pSceneEventContext->turnMapActors(byGroup ? std::nullopt : std::optional<size_t>(size_t(id)),
            byGroup ? uint32_t(id) : 0u, seconds);
    lua_pushboolean(pLuaState, turned ? 1 : 0);
    return 1;
}

// evt.WakeActor(actorIndex) / evt.WakeGroup(group): resting (dormant) actors wake. Returns whether any woke.
int wakeMapActorsFromLua(lua_State *pLuaState, bool byGroup)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const lua_Integer id = luaL_checkinteger(pLuaState, 1);
    const bool woke = pSceneEventContext != nullptr && id >= 0
        && pSceneEventContext->wakeMapActors(byGroup ? std::nullopt : std::optional<size_t>(size_t(id)),
            byGroup ? uint32_t(id) : 0u);
    lua_pushboolean(pLuaState, woke ? 1 : 0);
    return 1;
}

// evt.LineOfSight(x1, y1, z1, x2, y2, z2): nothing of the map's geometry between the points.
int luaLineOfSight(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pScene = pExecutionContext != nullptr ? pExecutionContext->pSceneEventContext : nullptr;
    float values[6] = {};

    for (int index = 0; index < 6; ++index)
    {
        values[index] = static_cast<float>(luaL_checknumber(pLuaState, index + 1));
    }

    lua_pushboolean(pLuaState, pScene != nullptr
        && pScene->hasLineOfSight(values[0], values[1], values[2], values[3], values[4], values[5]) ? 1 : 0);
    return 1;
}

// evt.ActorSeesParty(actorIndex[, range]): the living actor is within range of the party (default 5120) and sees it,
// from its eyes to the party's chest. A map counts the seconds for "seen for 3 s".
int luaActorSeesParty(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pScene = readonlySceneEventContext(pExecutionContext);
    const IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<const IGameplayWorldRuntime *>(pScene);
    const size_t actorIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const float range = static_cast<float>(luaL_optnumber(pLuaState, 2, 5120.0));
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    bool sees = false;

    GameplayRuntimeActorState state = {};

    // Only a living, shown actor sees anything.
    if (pWorldRuntime != nullptr && pWorldRuntime->actorRuntimeState(actorIndex, state) && !state.isDead
        && !state.isInvisible && pScene->mapActorPosition(actorIndex, x, y, z))
    {
        const float partyX = pWorldRuntime->partyX();
        const float partyY = pWorldRuntime->partyY();
        const float partyZ = pWorldRuntime->partyFootZ();
        const float dx = partyX - x;
        const float dy = partyY - y;
        const float dz = partyZ - z;
        sees = dx * dx + dy * dy + dz * dz <= range * range
            && pScene->hasLineOfSight(x, y, z + 120.0f, partyX, partyY, partyZ + 96.0f);
    }

    lua_pushboolean(pLuaState, sees ? 1 : 0);
    return 1;
}

int luaWakeActor(lua_State *pLuaState)
{
    return wakeMapActorsFromLua(pLuaState, false);
}

int luaWakeGroup(lua_State *pLuaState)
{
    return wakeMapActorsFromLua(pLuaState, true);
}

// One trap impact. Sample feet at impact time and leave any new spawns from death events out of this hit.
int luaDamageMonstersInBox(lua_State *pLuaState)
{
    const lua_Integer group = luaL_checkinteger(pLuaState, 1);
    luaL_argcheck(pLuaState, group >= 0 && group <= std::numeric_limits<uint32_t>::max(), 1, "invalid group");
    const lua_Integer minX = luaL_checkinteger(pLuaState, 2);
    const lua_Integer minY = luaL_checkinteger(pLuaState, 3);
    const lua_Integer minZ = luaL_checkinteger(pLuaState, 4);
    const lua_Integer maxX = luaL_checkinteger(pLuaState, 5);
    const lua_Integer maxY = luaL_checkinteger(pLuaState, 6);
    const lua_Integer maxZ = luaL_checkinteger(pLuaState, 7);
    luaL_argcheck(pLuaState, maxX >= minX, 5, "maxX below minX");
    luaL_argcheck(pLuaState, maxY >= minY, 6, "maxY below minY");
    luaL_argcheck(pLuaState, maxZ >= minZ, 7, "maxZ below minZ");
    const lua_Integer damage = luaL_checkinteger(pLuaState, 8);
    luaL_argcheck(pLuaState, damage > 0 && damage <= 65535, 8, "damage must be 1 to 65535");

    const LuaExecutionContext *pContext = executionContextFromLua(pLuaState);
    // A hit can run damage and death hooks itself. Never replace a hook's live context or recurse through it.
    if (pContext != nullptr && pContext->pRuntimeState != nullptr && pContext->pRuntimeState->activeHookContext)
    {
        return luaL_error(pLuaState, "DamageMonstersInBox cannot run inside a hook");
    }

    IGameplayWorldRuntime *pWorld = pContext != nullptr
        ? dynamic_cast<IGameplayWorldRuntime *>(pContext->pSceneEventContext) : nullptr;
    const size_t count = pWorld != nullptr ? pWorld->mapActorCount() : 0;
    lua_Integer hits = 0;
    for (size_t index = 0; index < count; ++index)
    {
        GameplayRuntimeActorState state = {};
        if (pWorld->actorRuntimeState(index, state) && state.group == group && !state.isDead && !state.isInvisible
            && state.preciseX >= minX && state.preciseX <= maxX
            && state.preciseY >= minY && state.preciseY <= maxY
            && state.preciseZ >= minZ && state.preciseZ <= maxZ
            && pWorld->applyUnattributedPhysicalDamage(index, int(damage)))
        {
            ++hits;
        }
    }

    lua_pushinteger(pLuaState, hits);
    return 1;
}

int luaTurnActor(lua_State *pLuaState)
{
    return turnMapActorsFromLua(pLuaState, false);
}

int luaTurnGroup(lua_State *pLuaState)
{
    return turnMapActorsFromLua(pLuaState, true);
}

// evt.GetMapActorMonsterId(actorIndex): the resolved monster table row, including for a corpse.
// Living, peaceful villagers. Exclude named and quest actors from population-based encounters.
int luaGetMapPeasants(lua_State *pLuaState)
{
    const auto *pWorld = dynamic_cast<const IGameplayWorldRuntime *>(
        readonlySceneEventContext(executionContextFromLua(pLuaState)));
    const MonsterTable *pTable = pWorld != nullptr ? pWorld->monsterTable() : nullptr;
    lua_newtable(pLuaState);
    if (pTable == nullptr)
    {
        return 1;
    }

    lua_Integer count = 0;
    for (size_t index = 0; index < pWorld->mapActorCount(); ++index)
    {
        GameplayActorRulesView actor;
        if (!pWorld->actorRulesView(index, actor) || actor.isDead || actor.isInvisible || actor.currentHp <= 0
            || actor.hostileToParty || actor.partyAlly)
        {
            continue;
        }

        const MonsterTable::MonsterStatsEntry *pStats = pTable->findStatsById(actor.monsterId);
        if (pStats != nullptr && pStats->hasKind(MonsterKind::Peasant))
        {
            const auto facts = pWorld->partyAttackActorFacts(index, false);
            if (facts && !facts->protectedFromExecution)
            {
                lua_pushinteger(pLuaState, lua_Integer(index));
                lua_rawseti(pLuaState, -2, ++count);
            }
        }
    }
    return 1;
}

int luaGetMapActorMonsterId(lua_State *pLuaState)
{
    const auto *pWorld = dynamic_cast<const IGameplayWorldRuntime *>(
        readonlySceneEventContext(executionContextFromLua(pLuaState)));
    const lua_Integer index = luaL_checkinteger(pLuaState, 1);
    GameplayRuntimeActorState actor = {};

    if (index < 0 || pWorld == nullptr || !pWorld->actorRuntimeState(static_cast<size_t>(index), actor))
    {
        lua_pushnil(pLuaState);
        return 1;
    }

    lua_pushinteger(pLuaState, actor.monsterId);
    return 1;
}

// evt.GetMapActorPosition(actorIndex): x, y, z of the actor's feet, or nil for no such actor.
int luaGetMapActorPosition(lua_State *pLuaState)
{
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(executionContextFromLua(pLuaState));
    const size_t actorIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;

    if (pSceneEventContext == nullptr || !pSceneEventContext->mapActorPosition(actorIndex, x, y, z))
    {
        lua_pushnil(pLuaState);
        return 1;
    }

    lua_pushnumber(pLuaState, x);
    lua_pushnumber(pLuaState, y);
    lua_pushnumber(pLuaState, z);
    return 3;
}

// evt.SetActorBehavior(actorIndex, behaviorId): attaches an actor behaviour script (engine/behaviors) to a placed
// actor; safe to call from on-load events, which re-run on every load.
int luaSetActorBehavior(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const size_t actorIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const std::string behaviorId = luaL_checkstring(pLuaState, 2);
    lua_pushboolean(
        pLuaState,
        pSceneEventContext != nullptr && pSceneEventContext->setMapActorBehavior(actorIndex, behaviorId));
    return 1;
}

// evt.TriggerActor(actorIndex, message): MM9's Trigger <object>, <message> to an actor's behaviour script (its
// onTrigger at the next step); false without a script.
int luaTriggerActor(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pSceneEventContext = pExecutionContext != nullptr
        ? pExecutionContext->pSceneEventContext
        : nullptr;
    const size_t actorIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const std::string message = luaL_checkstring(pLuaState, 2);
    lua_pushboolean(
        pLuaState,
        pSceneEventContext != nullptr && pSceneEventContext->triggerMapActor(actorIndex, message));
    return 1;
}

int luaIsMapActorHostile(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const size_t actorIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    lua_pushboolean(
        pLuaState,
        pSceneEventContext != nullptr && pSceneEventContext->isMapActorHostile(actorIndex));
    return 1;
}

// evt.IsMapActorDead(actorIndex): the actor is dead or dying (ISceneEventContext::isMapActorDead); MM9's dead AI
// takes no script message (docs/mm9_rework/scr_audit/README.md "Implicit engine semantics").
int luaIsMapActorDead(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const size_t actorIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    lua_pushboolean(
        pLuaState,
        pSceneEventContext != nullptr && pSceneEventContext->isMapActorDead(actorIndex));
    return 1;
}

int luaIsMapActorWithinPartyDistance(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const size_t actorIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const float distance = static_cast<float>(luaL_checknumber(pLuaState, 2));
    lua_pushboolean(
        pLuaState,
        pSceneEventContext != nullptr
            && pSceneEventContext->isMapActorWithinPartyDistance(actorIndex, distance));
    return 1;
}

int luaGetCurrentScreen(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    lua_pushinteger(
        pLuaState,
        pRuntimeState != nullptr && pRuntimeState->activeHookContext
            ? pRuntimeState->activeHookContext->menuId
            : 0);
    return 1;
}

int luaGetCurrentMapName(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<const IGameplayWorldRuntime *>(pSceneEventContext);
    lua_pushstring(pLuaState, pWorldRuntime != nullptr ? pWorldRuntime->mapName().c_str() : "");
    return 1;
}

// evt.GetCurrentMapFile() -> the map's file name (out09.odm): what a content mod's evt.GetCurrentMapName gives, whose
// game function gives the name map_stats shows.
int luaGetCurrentMapFile(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    lua_pushstring(pLuaState, pRuntimeState != nullptr ? toLowerCopy(pRuntimeState->mapFileName).c_str() : "");
    return 1;
}

int luaGetCurrentContinent(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    lua_pushinteger(pLuaState, pRuntimeState != nullptr ? pRuntimeState->activeHistoryContinentId : 0);
    return 1;
}

int32_t luaIntegerField(lua_State *pLuaState, int tableIndex, const char *pFieldName, int32_t defaultValue)
{
    const int absoluteIndex = lua_absindex(pLuaState, tableIndex);
    lua_getfield(pLuaState, absoluteIndex, pFieldName);
    const int32_t value = lua_isnil(pLuaState, -1)
        ? defaultValue
        : static_cast<int32_t>(luaL_checkinteger(pLuaState, -1));
    lua_pop(pLuaState, 1);
    return value;
}

// A number field, whole or not (a position from evt.GetMapActorPosition, which is not rounded).
float luaNumberField(lua_State *pLuaState, int tableIndex, const char *pFieldName, float defaultValue)
{
    const int absoluteIndex = lua_absindex(pLuaState, tableIndex);
    lua_getfield(pLuaState, absoluteIndex, pFieldName);
    const float value = lua_isnil(pLuaState, -1) ? defaultValue : float(luaL_checknumber(pLuaState, -1));
    lua_pop(pLuaState, 1);
    return value;
}

uint32_t luaUnsignedField(lua_State *pLuaState, int tableIndex, const char *pFieldName, uint32_t defaultValue)
{
    return static_cast<uint32_t>(std::max<int32_t>(0, luaIntegerField(pLuaState, tableIndex, pFieldName, defaultValue)));
}

std::string luaStringField(lua_State *pLuaState, int tableIndex, const char *pFieldName, const std::string &defaultValue)
{
    const int absoluteIndex = lua_absindex(pLuaState, tableIndex);
    lua_getfield(pLuaState, absoluteIndex, pFieldName);
    const std::string value = lua_isnil(pLuaState, -1) ? defaultValue : luaL_checkstring(pLuaState, -1);
    lua_pop(pLuaState, 1);
    return value;
}

bool luaBooleanField(lua_State *pLuaState, int tableIndex, const char *pFieldName, bool defaultValue)
{
    const int absoluteIndex = lua_absindex(pLuaState, tableIndex);
    lua_getfield(pLuaState, absoluteIndex, pFieldName);
    const bool value = lua_isnil(pLuaState, -1) ? defaultValue : luaEventBoolean(pLuaState, -1);
    lua_pop(pLuaState, 1);
    return value;
}

std::array<bool, 7> luaWeekdayField(lua_State *pLuaState, int tableIndex, const std::array<bool, 7> &defaultValue)
{
    const int absoluteIndex = lua_absindex(pLuaState, tableIndex);
    lua_getfield(pLuaState, absoluteIndex, "daysAvailable");

    if (lua_isnil(pLuaState, -1))
    {
        lua_pop(pLuaState, 1);
        lua_getfield(pLuaState, absoluteIndex, "days");
    }

    if (!lua_istable(pLuaState, -1))
    {
        lua_pop(pLuaState, 1);
        return defaultValue;
    }

    std::array<bool, 7> days = defaultValue;

    for (size_t index = 0; index < days.size(); ++index)
    {
        lua_rawgeti(pLuaState, -1, static_cast<lua_Integer>(index + 1));

        if (!lua_isnil(pLuaState, -1))
        {
            days[index] = luaEventBoolean(pLuaState, -1);
        }

        lua_pop(pLuaState, 1);
    }

    lua_pop(pLuaState, 1);
    return days;
}

int luaSaveCurrentLocation(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const std::string name = luaL_checkstring(pLuaState, 1);
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<const IGameplayWorldRuntime *>(pSceneEventContext);

    if (pRuntimeState != nullptr && pWorldRuntime != nullptr)
    {
        EventRuntimeState::SavedLocation location = {};
        location.x = static_cast<int32_t>(std::lround(pWorldRuntime->partyX()));
        location.y = static_cast<int32_t>(std::lround(pWorldRuntime->partyY()));
        location.z = static_cast<int32_t>(std::lround(pWorldRuntime->partyFootZ()));
        location.continentId = pRuntimeState->activeHistoryContinentId;
        location.mapName = pWorldRuntime->mapName();
        pRuntimeState->savedLocations[name] = std::move(location);
    }

    return 0;
}

int luaHasSavedLocation(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const std::string name = luaL_checkstring(pLuaState, 1);
    lua_pushboolean(
        pLuaState,
        pRuntimeState != nullptr && pRuntimeState->savedLocations.find(name) != pRuntimeState->savedLocations.end());
    return 1;
}

int luaMoveToSavedLocation(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const std::string name = luaL_checkstring(pLuaState, 1);
    const bool clearAfterUse = lua_gettop(pLuaState) >= 2 && luaEventBoolean(pLuaState, 2);

    if (pRuntimeState == nullptr)
    {
        lua_pushboolean(pLuaState, false);
        return 1;
    }

    const auto iterator = pRuntimeState->savedLocations.find(name);

    if (iterator == pRuntimeState->savedLocations.end() || iterator->second.mapName.empty())
    {
        lua_pushboolean(pLuaState, false);
        return 1;
    }

    const EventRuntimeState::SavedLocation location = iterator->second;
    EventRuntimeState::PendingMapMove pendingMapMove = {};
    pendingMapMove.mapName = location.mapName;
    pendingMapMove.x = location.x;
    pendingMapMove.y = location.y;
    pendingMapMove.z = location.z;
    pRuntimeState->pendingMapMove = std::move(pendingMapMove);

    if (location.continentId != 0)
    {
        setActiveHistoryContinent(*pRuntimeState, location.continentId);
    }

    if (clearAfterUse)
    {
        pRuntimeState->savedLocations.erase(name);
    }

    lua_pushboolean(pLuaState, true);
    return 1;
}

int luaClearSavedLocation(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const std::string name = luaL_checkstring(pLuaState, 1);

    if (pRuntimeState != nullptr)
    {
        pRuntimeState->savedLocations.erase(name);
    }

    return 0;
}

int luaSetTransportRouteOverride(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t houseId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t routeIndex = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const uint64_t key = EventRuntime::transportRouteOverrideKey(houseId, routeIndex);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    if (lua_isnoneornil(pLuaState, 3))
    {
        pRuntimeState->transportRouteOverrides.erase(key);
        return 0;
    }

    luaL_checktype(pLuaState, 3, LUA_TTABLE);

    EventRuntimeState::TransportRouteOverride route = {};
    route.houseId = houseId;
    route.routeIndex = routeIndex;
    route.destinationName = luaStringField(pLuaState, 3, "destinationName", "");
    route.mapFileName = luaStringField(pLuaState, 3, "mapFileName", luaStringField(pLuaState, 3, "mapName", ""));
    route.daysAvailable = luaWeekdayField(pLuaState, 3, route.daysAvailable);
    route.travelDays = luaUnsignedField(pLuaState, 3, "travelDays", 0);
    route.x = luaIntegerField(pLuaState, 3, "x", 0);
    route.y = luaIntegerField(pLuaState, 3, "y", 0);
    route.z = luaIntegerField(pLuaState, 3, "z", 0);
    route.directionDegrees = luaIntegerField(pLuaState, 3, "directionDegrees", 0);
    route.requiredQBit = luaUnsignedField(pLuaState, 3, "requiredQBit", 0);
    route.useMapStartPosition = luaBooleanField(pLuaState, 3, "useMapStartPosition", false);

    pRuntimeState->transportRouteOverrides[key] = std::move(route);
    return 0;
}

int luaClearTransportRouteOverride(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t houseId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t routeIndex = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));

    if (pRuntimeState != nullptr)
    {
        pRuntimeState->transportRouteOverrides.erase(EventRuntime::transportRouteOverrideKey(houseId, routeIndex));
    }

    return 0;
}

int luaGetMapVar(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const std::string name = luaL_checkstring(pLuaState, 1);
    const int32_t defaultValue = lua_gettop(pLuaState) >= 2
        ? static_cast<int32_t>(luaL_checkinteger(pLuaState, 2))
        : 0;
    int32_t value = defaultValue;

    if (pRuntimeState != nullptr)
    {
        const auto iterator = pRuntimeState->namedMapVars.find(name);

        if (iterator != pRuntimeState->namedMapVars.end())
        {
            value = iterator->second;
        }
    }

    lua_pushinteger(pLuaState, value);
    return 1;
}

int luaSetMapVar(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const std::string name = luaL_checkstring(pLuaState, 1);
    const int32_t value = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));

    if (pRuntimeState != nullptr)
    {
        const auto previousIterator = pRuntimeState->namedMapVars.find(name);
        const int32_t previousValue =
            previousIterator != pRuntimeState->namedMapVars.end() ? previousIterator->second : 0;
        pRuntimeState->namedMapVars[name] = value;
        traceNamedRuntimeValueChange(
            *pRuntimeState,
            "named_map_var_changed",
            name,
            previousValue,
            value,
            "set");
    }

    return 0;
}

int luaGetGlobalVar(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const std::string name = luaL_checkstring(pLuaState, 1);
    const int32_t defaultValue = lua_gettop(pLuaState) >= 2
        ? static_cast<int32_t>(luaL_checkinteger(pLuaState, 2))
        : 0;
    int32_t value = defaultValue;

    if (pRuntimeState != nullptr)
    {
        const auto iterator = pRuntimeState->namedGlobalVars.find(name);

        if (iterator != pRuntimeState->namedGlobalVars.end())
        {
            value = iterator->second;
        }
    }

    lua_pushinteger(pLuaState, value);
    return 1;
}

int luaSetGlobalVar(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const std::string name = luaL_checkstring(pLuaState, 1);
    const int32_t value = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));

    if (pRuntimeState != nullptr)
    {
        const auto previousIterator = pRuntimeState->namedGlobalVars.find(name);
        const int32_t previousValue =
            previousIterator != pRuntimeState->namedGlobalVars.end() ? previousIterator->second : 0;
        pRuntimeState->namedGlobalVars[name] = value;
        if (name.starts_with("mod_ending:"))
        {
            pRuntimeState->checkModEndings = true;
        }
        traceNamedRuntimeValueChange(
            *pRuntimeState,
            "named_global_var_changed",
            name,
            previousValue,
            value,
            "set");
    }

    return 0;
}

int luaGetHeldItemId(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const Party *pParty = readableParty(pLuaState);

    if (pRuntimeState != nullptr && pRuntimeState->activeHookContext && pRuntimeState->activeHookContext->heldItemId != 0)
    {
        lua_pushinteger(pLuaState, pRuntimeState->activeHookContext->heldItemId);
    }
    else
    {
        lua_pushinteger(pLuaState, pParty != nullptr ? pParty->heldItemIdForQueries() : 0);
    }

    return 1;
}

int luaSetHeldItem(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    Party *pParty = writableParty(pLuaState);
    const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));

    if (pRuntimeState == nullptr || itemId == 0)
    {
        return 0;
    }

    std::optional<InventoryItem> item = createGrantedEventItem(*pRuntimeState, pParty, 1, 0, itemId);

    if (!item)
    {
        return 0;
    }

    if (lua_istable(pLuaState, 2))
    {
        lua_getfield(pLuaState, 2, "identified");
        if (!lua_isnil(pLuaState, -1))
        {
            item->identified = luaEventBoolean(pLuaState, -1);
        }
        lua_pop(pLuaState, 1);

        lua_getfield(pLuaState, 2, "charges");
        if (lua_isinteger(pLuaState, -1))
        {
            item->currentCharges = static_cast<uint16_t>(std::max<lua_Integer>(0, lua_tointeger(pLuaState, -1)));
        }
        lua_pop(pLuaState, 1);

        lua_getfield(pLuaState, 2, "maxCharges");
        if (lua_isinteger(pLuaState, -1))
        {
            item->maxCharges = static_cast<uint16_t>(std::max<lua_Integer>(0, lua_tointeger(pLuaState, -1)));
        }
        lua_pop(pLuaState, 1);

        lua_getfield(pLuaState, 2, "bonus");
        if (lua_isinteger(pLuaState, -1))
        {
            item->standardEnchantPower = static_cast<uint16_t>(std::max<lua_Integer>(0, lua_tointeger(pLuaState, -1)));
        }
        lua_pop(pLuaState, 1);

        lua_getfield(pLuaState, 2, "enchantment");
        if (lua_isinteger(pLuaState, -1))
        {
            item->standardEnchantId = static_cast<uint16_t>(std::max<lua_Integer>(0, lua_tointeger(pLuaState, -1)));
        }
        lua_pop(pLuaState, 1);

        lua_getfield(pLuaState, 2, "artifact");
        if (lua_isinteger(pLuaState, -1))
        {
            item->artifactId = static_cast<uint16_t>(std::max<lua_Integer>(0, lua_tointeger(pLuaState, -1)));
        }
        lua_pop(pLuaState, 1);
    }

    pRuntimeState->grantedItems.push_back(*item);
    pRuntimeState->clearHeldItemRequest = false;
    return 0;
}

int luaClearHeldItem(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    Party *pParty = writableParty(pLuaState);

    if (pRuntimeState != nullptr)
    {
        pRuntimeState->clearHeldItemRequest = true;
    }

    if (pParty != nullptr)
    {
        pParty->clearHeldItemForQueries();
    }

    return 0;
}

int luaGetGold(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    lua_pushinteger(pLuaState, pParty != nullptr ? pParty->gold() : 0);
    return 1;
}

int luaGetPlayerStat(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const lua_Integer slot = luaL_checkinteger(pLuaState, 1);
    const std::string_view stat = luaL_checkstring(pLuaState, 2);
    const std::string_view mode = luaL_checkstring(pLuaState, 3);
    constexpr std::array<std::string_view, 7> Names = {
        "might", "intellect", "personality", "endurance", "speed", "accuracy", "luck"};
    const auto found = std::find(Names.begin(), Names.end(), stat);
    if (pParty == nullptr || slot < 0 || size_t(slot) >= pParty->members().size() || found == Names.end()
        || (mode != "base" && mode != "actual"))
    {
        return luaL_error(pLuaState, "GetPlayerStat requires a member slot, primary stat and base or actual");
    }
    const Character &member = pParty->members()[slot];
    const uint32_t raw = uint32_t(EvtVariable::ActualMight) + uint32_t(found - Names.begin());
    const int value = mode == "actual" ? readCharacterActualStatValue(member, raw, pParty)
        : GameMechanics::resolveCharacterDisplayedBasePrimaryStat(member, raw, pParty->itemTable(),
            pParty->standardItemEnchantTable(), pParty->specialItemEnchantTable());
    lua_pushinteger(pLuaState, value);
    return 1;
}

int luaEquippedSetCount(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const char *pOwner = luaL_checkstring(pLuaState, 1);
    const lua_Integer slot = luaL_checkinteger(pLuaState, 2);
    const std::string_view set = luaL_checkstring(pLuaState, 3);
    if (pParty == nullptr || slot < 0 || size_t(slot) >= pParty->members().size() || set.empty()
        || set.find_first_not_of("abcdefghijklmnopqrstuvwxyz_0123456789") != std::string_view::npos)
    {
        return luaL_error(pLuaState, "equippedSetCount requires a member slot and a local set_id");
    }
    const std::string id = std::string(pOwner) + ":set/" + std::string(set);
    lua_pushinteger(pLuaState, pParty->equippedItemSetPieceCount(slot, id));
    return 1;
}

int luaGetPartyMemberCount(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    lua_pushinteger(pLuaState, pParty != nullptr ? pParty->members().size() : 0);
    return 1;
}

int luaGetCurrentPlayerIndex(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    lua_pushinteger(pLuaState, pParty != nullptr ? static_cast<lua_Integer>(pParty->activeMemberIndex()) : -1);
    return 1;
}

std::string partyPortraitTextureName(uint32_t pictureId)
{
    char buffer[16] = {};
    std::snprintf(buffer, sizeof(buffer), "PC%02u-01", static_cast<unsigned>(pictureId + 1u));
    return buffer;
}

int luaGetPartyMemberPortraitId(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const Character *pMember = pParty != nullptr ? pParty->member(memberIndex) : nullptr;
    lua_pushinteger(pLuaState, pMember != nullptr ? pMember->portraitPictureId : 0);
    return 1;
}

// evt.GetPartyMemberName(index): the name of the party member at that index (from 0), or nil when there is none
// (Kore S-1: the eating box names who eats).
int luaGetPartyMemberName(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const lua_Integer memberIndex = luaL_checkinteger(pLuaState, 1);
    const Character *pMember =
        pParty != nullptr && memberIndex >= 0 ? pParty->member(static_cast<size_t>(memberIndex)) : nullptr;

    if (pMember != nullptr)
    {
        lua_pushstring(pLuaState, pMember->displayName().c_str());
    }
    else
    {
        lua_pushnil(pLuaState);
    }

    return 1;
}

// evt.SetMapNote(id, x, y, text[, mapFile]) / evt.RemoveMapNote(id[, mapFile]): a pin of the event's own on the journal
// map of the current map (or of mapFile), at (x, y) with its text; set again it moves. Ids are the script's, below the
// player's own notes (PersonalJournalMapNoteIdBase): Kore's ripe Cradles use 121100 + N (S-2). Returns whether it was
// set or removed.
int luaSetMapNote(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const lua_Integer noteId = luaL_checkinteger(pLuaState, 1);
    JournalMapNote note;
    note.x = static_cast<int32_t>(std::lround(luaL_checknumber(pLuaState, 2)));
    note.y = static_cast<int32_t>(std::lround(luaL_checknumber(pLuaState, 3)));
    note.text = luaL_checkstring(pLuaState, 4);
    note.mapFileName = toLowerCopy(lua_gettop(pLuaState) >= 5 && lua_isstring(pLuaState, 5)
            ? std::string(lua_tostring(pLuaState, 5))
            : pRuntimeState != nullptr ? pRuntimeState->mapFileName : std::string());

    if (pParty == nullptr || noteId <= 0 || noteId >= static_cast<lua_Integer>(PersonalJournalMapNoteIdBase)
        || note.mapFileName.empty())
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    note.id = static_cast<uint32_t>(noteId);
    pParty->campaign().setJournalMapNote(note);
    lua_pushboolean(pLuaState, 1);
    return 1;
}

int luaRemoveMapNote(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const lua_Integer noteId = luaL_checkinteger(pLuaState, 1);
    const std::string mapFileName = toLowerCopy(lua_gettop(pLuaState) >= 2 && lua_isstring(pLuaState, 2)
            ? std::string(lua_tostring(pLuaState, 2))
            : pRuntimeState != nullptr ? pRuntimeState->mapFileName : std::string());
    const bool removed = pParty != nullptr && noteId > 0
        && noteId < static_cast<lua_Integer>(PersonalJournalMapNoteIdBase)
        && pParty->campaign().removeJournalMapNote(mapFileName, static_cast<uint32_t>(noteId));
    lua_pushboolean(pLuaState, removed ? 1 : 0);
    return 1;
}

int luaSetPartyMemberPortraitId(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint32_t pictureId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 2)));
    Character *pMember = pParty != nullptr ? pParty->member(memberIndex) : nullptr;

    if (pMember != nullptr)
    {
        pMember->portraitPictureId = pictureId;
        pMember->portraitTextureName = partyPortraitTextureName(pictureId);
        pMember->portraitState = PortraitId::Normal;
        pMember->portraitElapsedTicks = 0;
        pMember->portraitDurationTicks = 0;
        pMember->portraitImageIndex = 0;
    }

    return 0;
}

int luaPartyMemberHasItem(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const Character *pMember = pParty != nullptr ? pParty->member(memberIndex) : nullptr;
    bool hasItem = false;

    if (pMember != nullptr)
    {
        // Every bag the member carries, and the party's pouches (any member's as much as another's).
        for (const uint8_t bag : InventoryBags::carriedBags(*pParty, pParty->rules().items.bagCount(*pParty), true))
        {
            const std::vector<InventoryItem> &items = InventoryBags::itemsInBag(*pParty, memberIndex, bag);
            hasItem = hasItem
                || std::any_of(items.begin(), items.end(),
                    [itemId](const InventoryItem &item) { return item.objectDescriptionId == itemId; });
        }
    }

    lua_pushboolean(pLuaState, hasItem);
    return 1;
}

int luaPartyMemberItemCount(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const int count = pParty != nullptr ? pParty->inventoryItemCount(itemId, memberIndex) : 0;
    lua_pushinteger(pLuaState, count);
    return 1;
}

int luaGivePartyMemberItem(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    Party *pParty = writableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint32_t itemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 2)));
    const uint32_t quantity = lua_isnoneornil(pLuaState, 3)
        ? 1u
        : static_cast<uint32_t>(std::max<lua_Integer>(1, luaL_checkinteger(pLuaState, 3)));

    if (pRuntimeState == nullptr || pParty == nullptr || itemId == 0)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    std::optional<InventoryItem> item = createGrantedEventItem(*pRuntimeState, pParty, 1, 0, itemId);

    if (!item)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    item->quantity = quantity;
    size_t recipientMemberIndex = 0;
    const bool granted = pParty->tryGrantInventoryItemStartingAt(memberIndex, *item, &recipientMemberIndex);
    lua_pushboolean(pLuaState, granted);
    return 1;
}

int luaReplacePartyInventoryItems(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const uint32_t fromItemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint32_t toItemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 2)));
    int32_t replacedCount = 0;

    if (pParty != nullptr && fromItemId != 0 && toItemId != 0)
    {
        for (size_t memberIndex = 0; memberIndex < pParty->memberCount(); ++memberIndex)
        {
            Character *pMember = pParty->member(memberIndex);

            if (pMember == nullptr)
            {
                continue;
            }

            const auto replace = [fromItemId, toItemId, &replacedCount](std::vector<InventoryItem> &items)
            {
                for (InventoryItem &item : items)
                {
                    if (item.objectDescriptionId == fromItemId)
                    {
                        item.objectDescriptionId = toItemId;
                        ++replacedCount;
                    }
                }
            };

            replace(pMember->inventory);

            for (auto &[bag, items] : pMember->rulesetState.storedBags)
            {
                replace(items);
            }
        }

        // The party's pouches too, unless one is a member's inventory for an operation and so done above.
        for (const ItemPouch pouch : {ItemPouch::Crafting, ItemPouch::Alchemy, ItemPouch::Quest, ItemPouch::Loot})
        {
            const bool open = std::any_of(pParty->members().begin(), pParty->members().end(),
                [pouch](const Character &member)
                {
                    return member.rulesetState.currentBag == InventoryBags::pouchBag(pouch);
                });

            if (!open)
            {
                const auto replaceIn = [fromItemId, toItemId, &replacedCount](std::vector<InventoryItem> &items)
                {
                    for (InventoryItem &item : items)
                    {
                        if (item.objectDescriptionId == fromItemId)
                        {
                            item.objectDescriptionId = toItemId;
                            ++replacedCount;
                        }
                    }
                };
                replaceIn(pParty->pouchItemsMutable(pouch));
            }
        }
    }

    lua_pushinteger(pLuaState, replacedCount);
    return 1;
}

int luaPartyMemberKnowsSpell(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    const uint32_t spellId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;
    lua_pushboolean(pLuaState, pMember != nullptr && pMember->knowsSpell(spellId));
    return 1;
}

// evt.LearnSpell(slot, spell): writes a spell of a magic school in a member's book, whatever their skill; true when it
// is new to them. Not a spell that comes with its skill's mastery (Summoning, Fury, Runes), one of the Kreegan schools,
// which spells.txt has no rows for, or any to a class that learns from no book (MAW's Death Knight).
int luaLearnSpell(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    const lua_Integer spell = luaL_checkinteger(pLuaState, 2);
    Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;
    const bool kreegan = spell >= lua_Integer(spellIdValue(SpellId::KreeganEmberLight))
        && spell <= lua_Integer(spellIdValue(SpellId::KreeganQueensMercy));
    const bool inBooks = spell > 0 && spell <= UINT16_MAX && !kreegan
        && resolveMagicSkillName(uint32_t(spell)).has_value() && !masteryKnownSpell(uint32_t(spell));
    lua_pushboolean(pLuaState, pMember != nullptr && inBooks
        && boundGameRules().classes.learnsSpellsFromBooks(*pMember) && pMember->learnSpell(uint32_t(spell)));
    return 1;
}

int luaForgetPartyMemberSpell(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    const uint32_t spellId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;
    lua_pushboolean(pLuaState, pMember != nullptr && pMember->forgetSpell(spellId));
    return 1;
}

int luaRemovePartyMemberItem(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const uint32_t quantity = lua_isnoneornil(pLuaState, 3)
        ? 1u
        : static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 3)));
    const bool removed = pParty != nullptr && pParty->removeItemFromMember(memberIndex, itemId, quantity);
    lua_pushboolean(pLuaState, removed);
    return 1;
}

int luaApplyLichTransformation(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const bool transformed = pParty != nullptr && pParty->applyLichTransformation(memberIndex);
    lua_pushboolean(pLuaState, transformed);
    return 1;
}

// The active member's skill reset price under the rules, 0 when they have no reset.
int luaSkillResetCost(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const std::optional<int> cost = pParty != nullptr ? pParty->activeMemberSkillResetCost() : std::nullopt;
    lua_pushinteger(pLuaState, cost.value_or(0));
    return 1;
}

// Pays for and resets the active member's skills; returns whether it happened and the status text.
int luaResetSkills(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const bool reset = pParty != nullptr && pParty->resetActiveMemberSkills();
    lua_pushboolean(pLuaState, reset);
    lua_pushstring(pLuaState, pParty != nullptr ? pParty->lastStatus().c_str() : "");
    return 2;
}

std::optional<EquipmentSlot> equipmentSlotFromLua(lua_State *pLuaState, int index)
{
    if (lua_isnoneornil(pLuaState, index))
    {
        return std::nullopt;
    }

    const int slot = static_cast<int>(luaL_checkinteger(pLuaState, index));

    if (slot < static_cast<int>(EquipmentSlot::OffHand) || slot > static_cast<int>(EquipmentSlot::Ring6))
    {
        return std::nullopt;
    }

    return static_cast<EquipmentSlot>(slot);
}

// evt.CanFitWorkshopMod(player, modId) / evt.FitWorkshopMod(player, modId): the item the Workshop mod would go on (the
// first the character wears that it fits), or 0; Fit also fits it there. The Workshop's dialogue takes the gold and
// salvage itself.
int luaCanFitWorkshopMod(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint16_t modId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 2));
    lua_pushinteger(pLuaState, pParty != nullptr ? lua_Integer(pParty->workshopModTarget(memberIndex, modId)) : 0);
    return 1;
}

int luaFitWorkshopMod(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint16_t modId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 2));
    lua_pushinteger(pLuaState, pParty != nullptr ? lua_Integer(pParty->fitWorkshopMod(memberIndex, modId)) : 0);
    return 1;
}

int luaPartyMemberHasEquippedItem(lua_State *pLuaState)
{
    static constexpr EquipmentSlot EquipmentSlots[] = {
        EquipmentSlot::OffHand,
        EquipmentSlot::MainHand,
        EquipmentSlot::Bow,
        EquipmentSlot::Armor,
        EquipmentSlot::Helm,
        EquipmentSlot::Belt,
        EquipmentSlot::Cloak,
        EquipmentSlot::Gauntlets,
        EquipmentSlot::Boots,
        EquipmentSlot::Amulet,
        EquipmentSlot::Ring1,
        EquipmentSlot::Ring2,
        EquipmentSlot::Ring3,
        EquipmentSlot::Ring4,
        EquipmentSlot::Ring5,
        EquipmentSlot::Ring6,
    };
    const Party *pParty = readableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const std::optional<EquipmentSlot> slot = equipmentSlotFromLua(pLuaState, 3);
    bool hasItem = false;

    if (pParty != nullptr)
    {
        if (slot)
        {
            hasItem = pParty->equippedItemId(memberIndex, *slot) == itemId;
        }
        else
        {
            for (EquipmentSlot candidateSlot : EquipmentSlots)
            {
                if (pParty->equippedItemId(memberIndex, candidateSlot) == itemId)
                {
                    hasItem = true;
                    break;
                }
            }
        }
    }

    lua_pushboolean(pLuaState, hasItem);
    return 1;
}

// evt.PartyMemberCanWearArmor(player): false for a member whose paperdoll cannot wear body armour (dragons).
int luaPartyMemberCanWearArmor(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const size_t memberIndex = static_cast<size_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    lua_pushboolean(pLuaState, pParty == nullptr || pParty->memberCanWearArmor(memberIndex));
    return 1;
}

int luaGetHookContext(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const EventRuntimeState::ActiveHookContext *pContext =
        pRuntimeState != nullptr && pRuntimeState->activeHookContext
            ? &*pRuntimeState->activeHookContext
            : nullptr;

    if (pContext == nullptr)
    {
        lua_newtable(pLuaState);
        return 1;
    }

    if (pContext->kind == EventRuntimeHookKind::ModGameplay)
    {
        const ModGameplayEvent &hit = pContext->gameplay;
        const bool damage = hit.hook == ModHook::Damage || hit.hook == ModHook::DamageApplied;
        lua_createtable(pLuaState, 0, damage ? 19 : 5);
        const auto number = [pLuaState](const char *pName, int64_t value)
        {
            lua_pushinteger(pLuaState, value);
            lua_setfield(pLuaState, -2, pName);
        };
        const auto text = [pLuaState](const char *pName, const char *pValue)
        {
            lua_pushstring(pLuaState, pValue);
            lua_setfield(pLuaState, -2, pName);
        };
        const auto boolean = [pLuaState](const char *pName, bool value)
        {
            lua_pushboolean(pLuaState, value);
            lua_setfield(pLuaState, -2, pName);
        };
        gameplayFields(hit, pRuntimeState->mapFileName, pContext->damageOverride.value_or(hit.amount),
            number, text, boolean);
        return 1;
    }

    lua_newtable(pLuaState);
    lua_pushinteger(pLuaState, static_cast<int>(pContext->kind));
    lua_setfield(pLuaState, -2, "kind");
    lua_pushinteger(pLuaState, pContext->npcId);
    lua_setfield(pLuaState, -2, "npcId");
    lua_pushinteger(pLuaState, pContext->actorIndex.value_or(0));
    lua_setfield(pLuaState, -2, "actorIndex");
    lua_pushinteger(pLuaState, pContext->monsterId);
    lua_setfield(pLuaState, -2, "monsterId");
    lua_pushinteger(pLuaState, pContext->group);
    lua_setfield(pLuaState, -2, "group");
    lua_pushinteger(pLuaState, pContext->damage);
    lua_setfield(pLuaState, -2, "damage");
    lua_pushinteger(pLuaState, pContext->damageType);
    lua_setfield(pLuaState, -2, "damageType");
    lua_pushboolean(pLuaState, pContext->byParty);
    lua_setfield(pLuaState, -2, "byParty");
    lua_pushstring(pLuaState, pContext->attackKind.c_str());
    lua_setfield(pLuaState, -2, "attack");
    lua_pushinteger(pLuaState, pContext->weaponItemId);
    lua_setfield(pLuaState, -2, "weaponItemId");
    lua_pushinteger(pLuaState, pContext->houseId);
    lua_setfield(pLuaState, -2, "houseId");
    lua_pushinteger(pLuaState, pContext->houseServiceType);
    lua_setfield(pLuaState, -2, "houseServiceType");
    lua_pushinteger(pLuaState, pContext->menuId);
    lua_setfield(pLuaState, -2, "menuId");
    lua_pushinteger(pLuaState, pContext->houseActionId);
    lua_setfield(pLuaState, -2, "houseActionId");
    lua_pushinteger(pLuaState, pContext->gameplayActionId);
    lua_setfield(pLuaState, -2, "actionId");
    lua_pushinteger(pLuaState, pContext->boundaryEdge);
    lua_setfield(pLuaState, -2, "boundaryEdge");
    lua_pushinteger(pLuaState, pContext->chestId);
    lua_setfield(pLuaState, -2, "chestId");
    lua_pushinteger(pLuaState, pContext->topicId);
    lua_setfield(pLuaState, -2, "topicId");
    lua_pushinteger(pLuaState, pContext->heldItemId);
    lua_setfield(pLuaState, -2, "heldItemId");
    lua_pushinteger(pLuaState, pContext->inventorySource);
    lua_setfield(pLuaState, -2, "inventorySource");
    lua_pushinteger(pLuaState, pContext->inventorySourceIndex);
    lua_setfield(pLuaState, -2, "inventorySourceIndex");
    lua_pushinteger(pLuaState, pContext->inventoryPage);
    lua_setfield(pLuaState, -2, "inventoryPage");
    lua_pushstring(pLuaState, pContext->destinationMapName.c_str());
    lua_setfield(pLuaState, -2, "destinationMapName");
    lua_pushstring(pLuaState, pContext->mm9Promotion.c_str());
    lua_setfield(pLuaState, -2, "promotion");
    lua_pushinteger(pLuaState, pContext->baseRestFoodCost);
    lua_setfield(pLuaState, -2, "baseRestFoodCost");
    return 1;
}

// Why the party is on the map while its load events run: "new_game", "travel" or "load" (the mod API's map_enter
// payload `cause`).
int luaGetMapEnterCause(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    lua_pushstring(pLuaState, pRuntimeState != nullptr ? pRuntimeState->mapEnterCause.c_str() : "travel");
    return 1;
}

int luaSetHookDamage(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState != nullptr && pRuntimeState->activeHookContext)
    {
        const int32_t damage = static_cast<int32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
        pRuntimeState->activeHookContext->damageOverride = damage;
    }

    return 0;
}

int luaSetHookBlocked(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState != nullptr && pRuntimeState->activeHookContext)
    {
        pRuntimeState->activeHookContext->blocked = luaEventBoolean(pLuaState, 1);

        if (lua_gettop(pLuaState) >= 2 && !lua_isnil(pLuaState, 2))
        {
            pRuntimeState->activeHookContext->statusText = luaL_checkstring(pLuaState, 2);
        }
    }

    return 0;
}

int luaSetHookRestFoodCost(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState != nullptr && pRuntimeState->activeHookContext)
    {
        pRuntimeState->activeHookContext->restFoodCostOverride =
            static_cast<int32_t>(luaL_checkinteger(pLuaState, 1));
    }

    return 0;
}

int luaSetHookHouseTopics(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr || !pRuntimeState->activeHookContext || !lua_istable(pLuaState, 1))
    {
        return 0;
    }

    std::vector<uint32_t> actionIds;
    const lua_Integer count = luaL_len(pLuaState, 1);

    for (lua_Integer index = 1; index <= count; ++index)
    {
        lua_geti(pLuaState, 1, index);

        if (lua_isinteger(pLuaState, -1))
        {
            const lua_Integer rawActionId = lua_tointeger(pLuaState, -1);

            if (rawActionId > 0)
            {
                actionIds.push_back(static_cast<uint32_t>(rawActionId));
            }
        }

        lua_pop(pLuaState, 1);
    }

    pRuntimeState->activeHookContext->houseTopicActionIds = std::move(actionIds);
    return 0;
}

int luaPlaySound(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t soundId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const int32_t x = static_cast<int32_t>(luaL_optinteger(pLuaState, 2, 0));
    const int32_t y = static_cast<int32_t>(luaL_optinteger(pLuaState, 3, 0));
    queuePendingSound(*pRuntimeState, soundId, x, y, x != 0 || y != 0);
    return 0;
}

int luaPlaySoundOnce(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t soundId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const int32_t x = static_cast<int32_t>(luaL_optinteger(pLuaState, 2, 0));
    const int32_t y = static_cast<int32_t>(luaL_optinteger(pLuaState, 3, 0));
    queuePendingSoundOnce(*pRuntimeState, soundId, x, y, x != 0 || y != 0);
    return 0;
}

int luaPlaySoundName(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    const std::string soundName = sanitizeEventString(luaL_checkstring(pLuaState, 1));
    const int32_t x = static_cast<int32_t>(luaL_optinteger(pLuaState, 2, 0));
    const int32_t y = static_cast<int32_t>(luaL_optinteger(pLuaState, 3, 0));
    const int32_t z = static_cast<int32_t>(luaL_optinteger(pLuaState, 4, 0));
    queuePendingSoundByName(*pRuntimeState, soundName, x, y, z, x != 0 || y != 0 || z != 0);
    return 0;
}

// evt.PlayVoiceLine(text, sound[, seconds[, delaySeconds[, follows]]]): a spoken line on the voice volume with its
// subtitle, queued so that lines never overlap (EventRuntimeState::PendingVoiceLine). seconds is how long the line
// holds the queue (its clip's length; 0: the text's reading time); delaySeconds its earliest start (a delayed line is
// dropped if the party leaves the map first); follows: it starts right after the line queued before it. sound may be
// "" (a line of text that waits its turn).
int luaPlayVoiceLine(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    EventRuntimeState::PendingVoiceLine line;
    // Translated text, UTF-8: sanitizeEventString keeps ASCII only and would drop its accented letters (OY-940).
    line.text = luaL_optstring(pLuaState, 1, "");
    line.soundName = sanitizeEventString(luaL_optstring(pLuaState, 2, ""));
    line.seconds = static_cast<float>(luaL_optnumber(pLuaState, 3, 0.0));
    line.delaySeconds = static_cast<float>(luaL_optnumber(pLuaState, 4, 0.0));
    line.follows = lua_toboolean(pLuaState, 5) != 0;
    // A sixth argument true: a passing remark, dropped while another line plays or waits (Kore, plan 10.6).
    line.dropWhenBusy = lua_toboolean(pLuaState, 6) != 0;
    pRuntimeState->pendingVoiceLines.push_back(std::move(line));
    return 0;
}

// evt.VoiceQueueBusy(): whether a spoken line plays or waits now, or one was asked for since the queue last took the
// lines (earlier in this event or this frame). A script that would say a passing remark asks first (Kore's
// reactions); evt.PlayVoiceLine's sixth argument drops such a remark in the queue itself.
int luaVoiceQueueBusy(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    lua_pushboolean(pLuaState,
        pRuntimeState != nullptr && (pRuntimeState->voiceQueueBusy || !pRuntimeState->pendingVoiceLines.empty()));
    return 1;
}

// evt.VoiceLinesStarted(): the voice lines started on this map so far, in order: {text, sound, start, seconds,
// speech} (start on the queue's clock, in seconds).
int luaVoiceLinesStarted(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    lua_newtable(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 1;
    }

    lua_Integer index = 1;

    for (const EventRuntimeState::StartedVoiceLine &line : pRuntimeState->startedVoiceLines)
    {
        lua_newtable(pLuaState);
        lua_pushstring(pLuaState, line.text.c_str());
        lua_setfield(pLuaState, -2, "text");
        lua_pushstring(pLuaState, line.soundName.c_str());
        lua_setfield(pLuaState, -2, "sound");
        lua_pushnumber(pLuaState, line.startSeconds);
        lua_setfield(pLuaState, -2, "start");
        lua_pushnumber(pLuaState, line.seconds);
        lua_setfield(pLuaState, -2, "seconds");
        lua_pushboolean(pLuaState, line.speech);
        lua_setfield(pLuaState, -2, "speech");
        lua_rawseti(pLuaState, -2, index++);
    }

    return 1;
}

int luaSpawnWorldEffect(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    EventRuntimeState::WorldEffectRequest request;
    request.id = sanitizeEventString(luaL_checkstring(pLuaState, 1));
    request.position = {
        static_cast<float>(luaL_checknumber(pLuaState, 2)),
        static_cast<float>(luaL_checknumber(pLuaState, 3)),
        static_cast<float>(luaL_checknumber(pLuaState, 4)),
    };
    request.scale = static_cast<float>(luaL_optnumber(pLuaState, 5, 1.0));
    request.yawRadians = static_cast<float>(luaL_optnumber(pLuaState, 6, 0.0));
    pRuntimeState->worldEffectRequests.push_back(std::move(request));
    return 0;
}

// evt.Beam(name, effect, fromX, fromY, fromZ, toX, toY, toZ[, seconds]) and evt.BeamToParty(name, effect, fromX,
// fromY, fromZ[, seconds]): the effect's beam ribbons from the point to the point or the party (EventRuntimeState::
// BeamRequest); seconds 0 or left out lasts until evt.StopBeam(name).
int queueBeam(lua_State *pLuaState, bool toParty)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    EventRuntimeState::BeamRequest request;
    request.name = sanitizeEventString(luaL_checkstring(pLuaState, 1));
    request.effectId = sanitizeEventString(luaL_checkstring(pLuaState, 2));
    request.from = {float(luaL_checknumber(pLuaState, 3)), float(luaL_checknumber(pLuaState, 4)),
        float(luaL_checknumber(pLuaState, 5))};
    request.toParty = toParty;
    int secondsIndex = 6;
    if (!toParty)
    {
        request.to = {float(luaL_checknumber(pLuaState, 6)), float(luaL_checknumber(pLuaState, 7)),
            float(luaL_checknumber(pLuaState, 8))};
        secondsIndex = 9;
    }
    request.seconds = float(luaL_optnumber(pLuaState, secondsIndex, 0.0));
    if (request.name.empty() || request.effectId.empty() || !std::isfinite(request.seconds) || request.seconds < 0.0f)
    {
        return luaL_error(pLuaState, "Beam: a name, an effect and seconds of 0 or more");
    }
    pRuntimeState->beamRequests.push_back(std::move(request));
    return 0;
}

int luaBeam(lua_State *pLuaState)
{
    return queueBeam(pLuaState, false);
}

int luaBeamToParty(lua_State *pLuaState)
{
    return queueBeam(pLuaState, true);
}

int luaStopBeam(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState != nullptr)
    {
        pRuntimeState->beamStops.push_back(sanitizeEventString(luaL_checkstring(pLuaState, 1)));
    }
    return 0;
}

// evt.SpawnActorEffect(actorIndex, effect[, socket[, seconds[, scale]]]) and evt.StopActorEffect(actorIndex[, effect])
// (EventRuntimeState::ActorEffectRequest): a named effect carried on a map actor's socket.
int luaSpawnActorEffect(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    EventRuntimeState::ActorEffectRequest request;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    request.effectId = sanitizeEventString(luaL_checkstring(pLuaState, 2));
    request.socket = sanitizeEventString(luaL_optstring(pLuaState, 3, ""));
    request.seconds = float(luaL_optnumber(pLuaState, 4, 0.0));
    request.scale = float(luaL_optnumber(pLuaState, 5, 1.0));
    if (actorIndex < 0 || request.effectId.empty() || !std::isfinite(request.seconds) || request.seconds < 0.0f
        || !std::isfinite(request.scale) || request.scale <= 0.0f)
    {
        return luaL_error(pLuaState,
            "SpawnActorEffect: an actor, an effect, seconds of 0 or more and a positive scale");
    }
    request.actorIndex = size_t(actorIndex);
    pRuntimeState->actorEffectRequests.push_back(std::move(request));
    return 0;
}

int luaStopActorEffect(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    EventRuntimeState::ActorEffectRequest request;
    const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 1);
    if (actorIndex < 0)
    {
        return luaL_error(pLuaState, "StopActorEffect: an actor index");
    }
    request.actorIndex = size_t(actorIndex);
    request.effectId = sanitizeEventString(luaL_optstring(pLuaState, 2, ""));
    request.stop = true;
    pRuntimeState->actorEffectRequests.push_back(std::move(request));
    return 0;
}

int luaSpawnWorldModel(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    EventRuntimeState::WorldModelRequest request;
    request.assetPath = sanitizeEventString(luaL_checkstring(pLuaState, 1));
    request.position = {
        static_cast<float>(luaL_checknumber(pLuaState, 2)),
        static_cast<float>(luaL_checknumber(pLuaState, 3)),
        static_cast<float>(luaL_checknumber(pLuaState, 4)),
    };
    request.scale = static_cast<float>(luaL_optnumber(pLuaState, 5, 1.0));
    request.yawRadians = static_cast<float>(luaL_optnumber(pLuaState, 6, 0.0));
    request.clipName = sanitizeEventString(luaL_optstring(pLuaState, 7, ""));
    pRuntimeState->worldModelRequests.push_back(std::move(request));
    return 0;
}

int luaMoveNpc(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t houseId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    pRuntimeState->npcHouseOverrides[npcId] = houseId;

    if (pExecutionContext->pParty != nullptr)
    {
        pExecutionContext->pParty->campaign().setNpcHouseOverride(npcId, houseId);
    }

    return 0;
}

int luaRandomJump(lua_State *pLuaState)
{
    // Arguments 1 and 2 (the event and step of the EVT original) are checked only: every roll draws the next value.
    luaL_checkinteger(pLuaState, 1);
    luaL_checkinteger(pLuaState, 2);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    luaL_checktype(pLuaState, 3, LUA_TTABLE);

    const size_t count = lua_rawlen(pLuaState, 3);
    std::vector<uint32_t> validTargets;
    validTargets.reserve(count);

    for (size_t index = 1; index <= count; ++index)
    {
        lua_rawgeti(pLuaState, 3, index);
        const uint32_t target = static_cast<uint32_t>(lua_tointeger(pLuaState, -1));

        if (target != 0)
        {
            validTargets.push_back(target);
        }

        lua_pop(pLuaState, 1);
    }

    if (validTargets.empty())
    {
        lua_pushinteger(pLuaState, 0);
        return 1;
    }

    const uint32_t randomValue = nextEventRandom(*pRuntimeState);
    lua_pushinteger(pLuaState, validTargets[randomValue % validTargets.size()]);
    return 1;
}

int luaRandomBetween(lua_State *pLuaState)
{
    const int32_t minimum = static_cast<int32_t>(luaL_checkinteger(pLuaState, 1));
    const int32_t maximum = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr || maximum < minimum)
    {
        lua_pushinteger(pLuaState, minimum);
        return 1;
    }

    const uint32_t range = static_cast<uint32_t>(static_cast<int64_t>(maximum) - minimum + 1);
    const uint32_t randomValue = nextEventRandom(*pRuntimeState);
    lua_pushinteger(pLuaState, minimum + static_cast<int32_t>(randomValue % range));
    return 1;
}

// The engine's damage kinds as evt.DamagePlayer names them (MM8 const.Damage).
CombatDamageType evtDamageType(uint32_t kind)
{
    switch (kind)
    {
        case 0:
            return CombatDamageType::Fire;
        case 1:
            return CombatDamageType::Air;
        case 2:
            return CombatDamageType::Water;
        case 3:
            return CombatDamageType::Earth;
        case 4:
            return CombatDamageType::Physical;
        case 6:
            return CombatDamageType::Spirit;
        case 7:
            return CombatDamageType::Mind;
        case 8:
            return CombatDamageType::Body;
        case 9:
            return CombatDamageType::Light;
        case 10:
            return CombatDamageType::Dark;
        case 12:
            return CombatDamageType::Energy;
        default:
            return CombatDamageType::Irresistible;
    }
}

int luaDamagePlayer(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);

    // A map's timed hazards (vents, spikes, clouds) spare a party whose player watches a cinematic. The cinematic's own
    // events still hurt it: GameSession lifts the mark while one runs.
    if (pParty == nullptr || pParty->watchingCinematic())
    {
        return 0;
    }

    keepHandlerGiftsPersonal(pLuaState);
    const PartySelector selector = decodePartySelector(static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)));
    const int damage = static_cast<int>(luaL_checkinteger(pLuaState, 3));
    std::vector<size_t> targets = resolveTargetMemberIndices(selector, pParty);

    if (targets.empty())
    {
        targets = selectedTargetMemberIndices(pLuaState);
    }

    const std::string status = damageStatusForEvtVariable(targets);
    const bool allowUnconscious = selector.kind == PartySelectorKind::All;
    const CombatDamageType type = evtDamageType(static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2)));
    const EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const bool indoor = pRuntimeState != nullptr && pRuntimeState->mapFileName.ends_with(".blv");

    for (size_t memberIndex : targets)
    {
        const int memberDamage = pParty->rules().combat.environmentDamage(
            *pParty, memberIndex, damage, type, indoor, selector.kind == PartySelectorKind::All);
        pParty->applyDamageToMember(memberIndex, memberDamage, status, allowUnconscious);
    }

    return 0;
}

int luaSetSnow(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)) == 0)
    {
        pRuntimeState->snowEnabled = luaEventBoolean(pLuaState, 2);
    }

    return 0;
}

int luaSetRain(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)) == 0)
    {
        pRuntimeState->rainEnabled = luaEventBoolean(pLuaState, 2);
    }

    return 0;
}

int luaSetOutdoorSky(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (lua_gettop(pLuaState) >= 1 && lua_type(pLuaState, 1) == LUA_TSTRING)
    {
        pRuntimeState->outdoorSkyTextureOverride = sanitizeEventString(lua_tostring(pLuaState, 1));
    }
    else
    {
        pRuntimeState->outdoorSkyTextureOverride.reset();
    }

    return 0;
}

int luaSetOutdoorFog(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (lua_gettop(pLuaState) >= 2)
    {
        pRuntimeState->outdoorFogWeakDistanceOverride =
            static_cast<int32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
        pRuntimeState->outdoorFogStrongDistanceOverride =
            static_cast<int32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 2)));
    }
    else
    {
        pRuntimeState->outdoorFogWeakDistanceOverride.reset();
        pRuntimeState->outdoorFogStrongDistanceOverride.reset();
    }

    return 0;
}

// evt.SetFog(r, g, b, near, far [, seconds [, sky]]): an indoor map's fog from its script (MM9's WeatherMan switching
// its Fog states, docs/INDOOR_FOG.md "Fog from Lua"): colour 0..255, distances in native units from the eye, `sky`
// 0..1 of an open sky drawn in the fog colour; it fades in from the fog shown over `seconds` (real time).
// evt.ClearFog([seconds]): back to the scene's fog. Neither is saved: the map's Lua sets it again on load.
int luaSetFog(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    EventRuntimeState::ScriptedFog fog = {};
    fog.active = true;

    for (int channel = 0; channel < 3; ++channel)
    {
        fog.color[size_t(channel)] =
            static_cast<float>(std::clamp<lua_Number>(luaL_checknumber(pLuaState, channel + 1), 0.0, 255.0)) / 255.0f;
    }

    fog.nearDistance = static_cast<float>(luaL_checknumber(pLuaState, 4));
    fog.farDistance = static_cast<float>(luaL_checknumber(pLuaState, 5));
    fog.seconds = static_cast<float>(std::max<lua_Number>(0.0, luaL_optnumber(pLuaState, 6, 0.0)));
    fog.sky = static_cast<float>(std::clamp<lua_Number>(luaL_optnumber(pLuaState, 7, 0.0), 0.0, 1.0));

    if (!(fog.nearDistance >= 0.0f && fog.farDistance > fog.nearDistance))
    {
        return luaL_error(pLuaState, "evt.SetFog: distances need 0 <= near < far");
    }

    fog.revision = pRuntimeState->scriptedFog.revision + 1;
    pRuntimeState->scriptedFog = fog;
    return 0;
}

int luaClearFog(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    EventRuntimeState::ScriptedFog fog = {};
    fog.seconds = static_cast<float>(std::max<lua_Number>(0.0, luaL_optnumber(pLuaState, 1, 0.0)));
    fog.revision = pRuntimeState->scriptedFog.revision + 1;
    pRuntimeState->scriptedFog = fog;
    return 0;
}

// evt.SetMist(amount [, seconds]): the share of the map's scene mist drawn, 0 (lifted) to 1 (as authored), faded
// from the share shown over `seconds` (real time). Not saved: the map's Lua sets it again on load.
int luaSetMist(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    EventRuntimeState::ScriptedMist mist = {};
    mist.amount = static_cast<float>(std::clamp<lua_Number>(luaL_checknumber(pLuaState, 1), 0.0, 1.0));
    mist.seconds = static_cast<float>(std::max<lua_Number>(0.0, luaL_optnumber(pLuaState, 2, 0.0)));
    mist.revision = pRuntimeState->scriptedMist.revision + 1;
    pRuntimeState->scriptedMist = mist;
    return 0;
}

// evt.OpenDimensionDoor(): opens the four continents' portals (the towns' dimensional travel pedestals).
int luaOpenDimensionDoor(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    pRuntimeState->pendingDimensionDoorOverlay = true;
    pRuntimeState->lastActivationResult = "You feel high magic presence here.";
    return 0;
}

// evt.OpenTownPortal(): opens the Town Portal window as a Gate Master casts it (free, Grandmaster, the map's
// continent first): the town_portal_switch.txt pages the game has (Mandate of the Hive's gate stone, its own page).
int luaOpenTownPortal(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    pRuntimeState->pendingTownPortalOverlay = true;
    return 0;
}

void ensureMapEventDialogueContext(lua_State *pLuaState, EventRuntimeState &runtimeState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext != nullptr && !pExecutionContext->allowStandaloneMapEventDialogueContext)
    {
        return;
    }

    if (runtimeState.pendingDialogueContext
        && runtimeState.pendingDialogueContext->kind != DialogueContextKind::None)
    {
        return;
    }

    runtimeState.messages.clear();

    EventRuntimeState::PendingDialogueContext context = {};
    context.kind = DialogueContextKind::MapEvent;
    runtimeState.pendingDialogueContext = std::move(context);
}

int luaShowMovie(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    EventRuntimeState::PendingMovie movie = {};
    movie.movieName = sanitizeEventString(luaL_checkstring(pLuaState, 1));
    movie.restoreAfterPlayback = luaEventBoolean(pLuaState, 2);
    pRuntimeState->pendingMovie = std::move(movie);
    return 0;
}

// evt.PlayCinematic(id[, doneEventId]): plays a cinematic of the map's <stem>.cinematics.yml from the next frame
// (docs/mm9_rework/MM9_CUTSCENES.md); doneEventId runs when it ends, played out or skipped. evt.SkipCinematic()
// ends the playing one as a skip does.
int luaPlayCinematic(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    EventRuntimeState::PendingCinematic cinematic = {};
    cinematic.id = sanitizeEventString(luaL_checkstring(pLuaState, 1));
    const lua_Integer doneEventId = luaL_optinteger(pLuaState, 2, 0);
    luaL_argcheck(pLuaState, doneEventId >= 0 && doneEventId <= 65535, 2, "invalid event id");
    cinematic.doneEventId = uint16_t(doneEventId);

    if (pRuntimeState != nullptr)
    {
        pRuntimeState->pendingCinematic = std::move(cinematic);
    }

    return 0;
}

int luaSkipCinematic(lua_State *pLuaState)
{
    if (EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState))
    {
        pRuntimeState->pendingCinematicSkip = true;
    }

    return 0;
}

// evt.MoveDecoration(id, dx, dy, dz[, seconds]): a decoration model (by its cog, as evt.SetSprite) glides to that
// offset from its map position over the seconds (0: at once); (0, 0, 0) brings it home. Runtime only: a map that
// moved one sets it again on load from its own state.
int luaMoveDecoration(lua_State *pLuaState)
{
    if (EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState))
    {
        const std::array<float, 3> offset = {float(luaL_checknumber(pLuaState, 2)),
            float(luaL_checknumber(pLuaState, 3)), float(luaL_checknumber(pLuaState, 4))};
        moveDecoration(*pRuntimeState, eventReferenceId(luaL_checkinteger(pLuaState, 1)), offset,
            float(luaL_optnumber(pLuaState, 5, 0.0)));
    }

    return 0;
}

// evt.PlayActorClip(actor, clip[, loop]): the actor's model plays the clip (an actors.yml script_clips role, or the
// model's own clip name) once and returns to its own animation, or loops; an empty clip stops it. A list of clips
// ({"ercc01a", "ercc01b", "ercc02"}) plays them one after another and `loop` applies to the last one: a scripted
// moment that ends in a held pose (MM9's PlayAnim chains ending in a LoopAnim). `loop` "hold": the last clip plays once
// and holds its last frame (MM9's PlayAnim that ends in DoNothing: Ercc passed out). `overMotion` true (the fourth
// argument, Kore): the clip shows while the actor's AI moves it too, until it ends (once) or is released (an empty clip,
// evt.ClearActorPresentation); without it a moving body shows its gait (a flier's wings, a walk) over the clip.
// evt.FaceActorTo(actor, x, y[, seconds]): the actor's model turns to face the point over the seconds (0: at once).
// evt.ClearActorPresentation(actor): both end. Presentation only, runtime only.
int luaPlayActorClip(lua_State *pLuaState)
{
    if (EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState))
    {
        EventRuntimeState::ActorPresentation &presentation =
            pRuntimeState->actorPresentations[uint32_t(luaL_checkinteger(pLuaState, 1))];
        presentation.then.clear();
        if (lua_istable(pLuaState, 2))
        {
            const lua_Integer count = luaL_len(pLuaState, 2);
            presentation.clip.clear();
            for (lua_Integer item = 1; item <= count; ++item)
            {
                lua_geti(pLuaState, 2, item);
                std::string name = luaL_checkstring(pLuaState, -1);
                lua_pop(pLuaState, 1);
                if (item == 1)
                {
                    presentation.clip = std::move(name);
                }
                else
                {
                    presentation.then.push_back(std::move(name));
                }
            }
        }
        else
        {
            presentation.clip = luaL_checkstring(pLuaState, 2);
        }
        const bool hold = lua_type(pLuaState, 3) == LUA_TSTRING && std::string(lua_tostring(pLuaState, 3)) == "hold";
        presentation.hold = hold;
        presentation.loop = !hold && lua_toboolean(pLuaState, 3) != 0;
        presentation.overMotion = lua_toboolean(pLuaState, 4) != 0;
        presentation.clipSeconds = 0.0f;
    }

    return 0;
}

int luaFaceActorTo(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    ISceneEventContext *pContext = pExecutionContext != nullptr ? pExecutionContext->pSceneEventContext : nullptr;
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const lua_Integer actor = luaL_checkinteger(pLuaState, 1);
    const float x = float(luaL_checknumber(pLuaState, 2));
    const float y = float(luaL_checknumber(pLuaState, 3));
    const float seconds = float(luaL_optnumber(pLuaState, 4, 0.0));
    float actorX = 0.0f;
    float actorY = 0.0f;
    float actorZ = 0.0f;

    if (pRuntimeState == nullptr || pContext == nullptr || actor < 0
        || !pContext->mapActorPosition(size_t(actor), actorX, actorY, actorZ))
    {
        return 0;
    }

    EventRuntimeState::ActorPresentation &presentation = pRuntimeState->actorPresentations[uint32_t(actor)];
    const float yaw = std::atan2(y - actorY, x - actorX);
    presentation.yawFromRadians = presentation.yawRadians.value_or(yaw);
    presentation.yawToRadians = yaw;
    presentation.turnSeconds = std::max(seconds, 0.0f);
    presentation.turnElapsedSeconds = 0.0f;
    presentation.yawRadians = presentation.turnSeconds > 0.0f ? presentation.yawFromRadians : yaw;
    return 0;
}

int luaClearActorPresentation(lua_State *pLuaState)
{
    if (EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState))
    {
        pRuntimeState->actorPresentations.erase(uint32_t(luaL_checkinteger(pLuaState, 1)));
    }

    return 0;
}

// evt.CameraShake(intensity, seconds[, x, y, z, innerRadius, outerRadius]): shakes the view, intensity 1 a strong
// quake, fading out over the seconds. With a point the party feels it fully within innerRadius, not past outerRadius.
int luaCameraShake(lua_State *pLuaState)
{
    EventRuntimeState::CameraShakeRequest request = {};
    request.intensity = float(luaL_checknumber(pLuaState, 1));
    request.seconds = float(luaL_checknumber(pLuaState, 2));
    luaL_argcheck(pLuaState, std::isfinite(request.intensity) && request.intensity >= 0.0f, 1, "invalid intensity");
    luaL_argcheck(pLuaState, std::isfinite(request.seconds) && request.seconds >= 0.0f, 2, "invalid seconds");

    if (!lua_isnoneornil(pLuaState, 3))
    {
        request.positional = true;
        request.x = float(luaL_checknumber(pLuaState, 3));
        request.y = float(luaL_checknumber(pLuaState, 4));
        request.z = float(luaL_checknumber(pLuaState, 5));
        request.innerRadius = float(luaL_checknumber(pLuaState, 6));
        request.outerRadius = float(luaL_checknumber(pLuaState, 7));
        luaL_argcheck(pLuaState, request.innerRadius >= 0.0f, 6, "invalid inner radius");
        luaL_argcheck(pLuaState, request.outerRadius >= request.innerRadius, 7, "outer radius below inner radius");
    }

    if (EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState))
    {
        pRuntimeState->cameraShakeRequests.push_back(request);
    }

    return 0;
}

int luaLightningFlash(lua_State *pLuaState)
{
    EventRuntimeState::LightningFlashRequest request = {};
    request.x = float(luaL_checknumber(pLuaState, 1));
    request.y = float(luaL_checknumber(pLuaState, 2));
    request.z = float(luaL_checknumber(pLuaState, 3));
    luaL_argcheck(pLuaState, std::isfinite(request.x) && std::isfinite(request.y) && std::isfinite(request.z), 1,
        "invalid point");

    if (EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState))
    {
        pRuntimeState->lightningFlashRequests.push_back(request);
    }

    return 0;
}

int luaReturnToMainMenu(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState != nullptr)
    {
        pRuntimeState->pendingReturnToMainMenu = true;
    }

    return 0;
}

// evt.DamageDestructible(id, amount), evt.DestroyDestructible(id), evt.SetDestructibleDamage(id, on) and
// evt.IsDestructibleDestroyed(id): a scene destructible by its id (docs/INDOOR_DESTRUCTIBLES.md). The first three
// return whether anything changed; a destroyed destructible stays destroyed with the map's state.
ISceneEventContext *writableSceneEventContext(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    return pExecutionContext != nullptr && !pExecutionContext->readonly ? pExecutionContext->pSceneEventContext
                                                                        : nullptr;
}

int luaDamageDestructible(lua_State *pLuaState)
{
    ISceneEventContext *pSceneEventContext = writableSceneEventContext(pLuaState);
    const uint32_t id = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const int damage = static_cast<int>(luaL_checkinteger(pLuaState, 2));
    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && pSceneEventContext->damageDestructible(id, damage));
    return 1;
}

int luaDestroyDestructible(lua_State *pLuaState)
{
    ISceneEventContext *pSceneEventContext = writableSceneEventContext(pLuaState);
    const uint32_t id = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    lua_pushboolean(pLuaState, pSceneEventContext != nullptr && pSceneEventContext->destroyDestructible(id));
    return 1;
}

int luaSetDestructibleDamage(lua_State *pLuaState)
{
    ISceneEventContext *pSceneEventContext = writableSceneEventContext(pLuaState);
    const uint32_t id = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const bool enabled = luaEventBoolean(pLuaState, 2);
    lua_pushboolean(
        pLuaState,
        pSceneEventContext != nullptr && pSceneEventContext->setDestructibleDamageEnabled(id, enabled));
    return 1;
}

int luaIsDestructibleDestroyed(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const uint32_t id = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    bool destroyed = false;

    if (pRuntimeState != nullptr)
    {
        const auto stateIt = pRuntimeState->destructibles.find(id);
        destroyed = stateIt != pRuntimeState->destructibles.end() && stateIt->second.destroyed;
    }

    lua_pushboolean(pLuaState, destroyed);
    return 1;
}

int luaSetSprite(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const uint32_t cogNumber = eventReferenceId(luaL_checkinteger(pLuaState, 1));
    const bool visible = luaEventBoolean(pLuaState, 2);
    EventRuntimeState::SpriteOverride spriteOverride = {};
    spriteOverride.hidden = !visible;

    if (lua_gettop(pLuaState) >= 3 && lua_type(pLuaState, 3) == LUA_TSTRING)
    {
        spriteOverride.textureName = sanitizeEventString(lua_tostring(pLuaState, 3));
    }

    pRuntimeState->spriteOverrides[cogNumber] = std::move(spriteOverride);
    ++pRuntimeState->indoorLightRevision;
    GAMEPLAY_DEBUG_TRACE(
        std::string("event_set_sprite")
        + " map=\"" + pRuntimeState->mapFileName + "\""
        + " event_id=" + std::to_string(pExecutionContext != nullptr ? pExecutionContext->currentEventId : 0)
        + " cog=" + std::to_string(cogNumber)
        + " visible=" + (visible ? std::string("true") : std::string("false"))
        + " hidden=" + (!visible ? std::string("true") : std::string("false"))
        + " texture=" + traceQuoted(pRuntimeState->spriteOverrides.at(cogNumber).textureName.value_or(std::string())));
    return 0;
}

int luaEnterHouse(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t houseId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    pRuntimeState->messages.clear();

    EventRuntimeState::PendingDialogueContext context = {};
    context.kind = DialogueContextKind::HouseService;
    context.sourceId = houseId;
    context.hostHouseId = context.sourceId;
    context.mapNoteSourcePoint = pRuntimeState->activeEventMapNoteSourcePoint;
    pRuntimeState->dialogueState.hostHouseId = context.sourceId;
    pRuntimeState->pendingDialogueContext = std::move(context);

    return 0;
}

int luaSpeakNpc(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    pRuntimeState->messages.clear();
    EventRuntimeState::PendingDialogueContext context = {};
    context.kind = DialogueContextKind::NpcTalk;
    context.sourceId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    context.hostHouseId = pRuntimeState->dialogueState.hostHouseId;
    pRuntimeState->pendingDialogueContext = std::move(context);
    return 0;
}

int luaOpenMm9Rude(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const lua_Integer rawRudeId = luaL_checkinteger(pLuaState, 1);
    if (rawRudeId <= 0 || rawRudeId > std::numeric_limits<uint32_t>::max())
    {
        return luaL_error(pLuaState, "MM9 RUDE id is out of range");
    }
    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    pRuntimeState->messages.clear();
    EventRuntimeState::PendingDialogueContext context = {};
    context.kind = DialogueContextKind::Mm9Rude;
    context.sourceId = static_cast<uint32_t>(rawRudeId);

    // evt.OpenMm9Rude(rudeId[, actorIndex]): the speaker, when a map script opens the talk outside a click or hook
    // (an approach talk from a timer), so that the dialogue's close runs his OnRudeExit event (50000 + DAT index).
    if (lua_gettop(pLuaState) >= 2 && !lua_isnil(pLuaState, 2))
    {
        const lua_Integer actorIndex = luaL_checkinteger(pLuaState, 2);

        if (actorIndex < 0 || actorIndex > std::numeric_limits<uint32_t>::max())
        {
            return luaL_error(pLuaState, "MM9 RUDE speaker actor index is out of range");
        }

        context.sourceActorIndex = static_cast<uint32_t>(actorIndex);
    }
    else if (pRuntimeState->activeHookContext.has_value())
    {
        context.sourceActorIndex = pRuntimeState->activeHookContext->actorIndex;
    }
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pScene = pExecutionContext == nullptr ? nullptr
        : pExecutionContext->pSceneEventContext != nullptr ? pExecutionContext->pSceneEventContext
        : pExecutionContext->pReadonlySceneEventContext;
    if (!context.sourceActorIndex && pScene != nullptr && pExecutionContext->currentEventId != 0)
    {
        context.sourceDecorationKey = pScene->decorationSpriteKeyForScriptEvent(pExecutionContext->currentEventId);
    }
    pRuntimeState->pendingDialogueContext = std::move(context);
    return 0;
}

// MM9's AddNPC / RemoveNPC from a script (Tamur Leng joins, NPC309.scr; Forad leaves at the council,
// ARGUMENT.scr): the party's MM9 hireling of that RUDE id, no fee; quest keys stay as the script sets them. Returns
// whether the party changed.
int luaAddMm9Hireling(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const lua_Integer rawRudeId = luaL_checkinteger(pLuaState, 1);
    const bool added = pParty != nullptr && rawRudeId > 0 && rawRudeId <= std::numeric_limits<uint32_t>::max()
        && pParty->addHirelingByRudeId(static_cast<uint32_t>(rawRudeId));
    lua_pushboolean(pLuaState, added ? 1 : 0);
    return 1;
}

int luaRemoveMm9Hireling(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const lua_Integer rawRudeId = luaL_checkinteger(pLuaState, 1);
    const bool removed = pParty != nullptr && rawRudeId > 0 && rawRudeId <= std::numeric_limits<uint32_t>::max()
        && pParty->removeHireling(static_cast<uint32_t>(rawRudeId));
    lua_pushboolean(pLuaState, removed ? 1 : 0);
    return 1;
}

int luaMoveToMap(lua_State *pLuaState)
{
    const int argumentCount = lua_gettop(pLuaState);
    // The map name is the 9th argument of the legacy tuple, or the 5th and last of the short form (x, y, z, yaw,
    // mapFile). A string anywhere else would silently become a move on this map: an error, for every script.
    int lastArgument = argumentCount;

    while (lastArgument > 0 && lua_type(pLuaState, lastArgument) == LUA_TNIL)
    {
        --lastArgument;
    }

    const int mapNameArgumentIndex = lastArgument >= 9 ? 9 : lastArgument == 5 ? 5 : 0;

    for (int index = 1; index <= argumentCount; ++index)
    {
        if (index != mapNameArgumentIndex && lua_type(pLuaState, index) == LUA_TSTRING)
        {
            return luaL_error(pLuaState,
                "evt.MoveToMap: argument %d is a string; the map name goes 9th (x, y, z, yaw, lookAngle, speedZ, "
                "houseText, icon, mapFile[, options]) or 5th and last (x, y, z, yaw, mapFile)",
                index);
        }
    }

    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    EventRuntimeState::PendingMapMove move = {};
    move.x = static_cast<int32_t>(luaL_checkinteger(pLuaState, 1));
    move.y = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));
    move.z = static_cast<int32_t>(luaL_checkinteger(pLuaState, 3));

    std::optional<int32_t> yawUnits;

    if (argumentCount >= 4 && lua_type(pLuaState, 4) != LUA_TNIL)
    {
        yawUnits = static_cast<int32_t>(luaL_checkinteger(pLuaState, 4));
        move.directionDegrees = moveToMapYawUnitsToDegrees(*yawUnits);
    }

    if (mapNameArgumentIndex != 0 && lua_type(pLuaState, mapNameArgumentIndex) == LUA_TSTRING)
    {
        const std::string mapName = sanitizeEventString(lua_tostring(pLuaState, mapNameArgumentIndex));

        if (!mapName.empty() && !isCurrentMapMoveSentinel(mapName))
        {
            move.mapName = mapName;
        }
    }

    if (pExecutionContext != nullptr)
    {
        move.traceSourceKind = "lua_event";
        move.traceEventId = pExecutionContext->currentEventId;
        move.traceDestinationName = move.mapName.value_or(std::string("current_map"));
    }

    if (move.mapName.has_value() && move.x == 0 && move.y == 0 && move.z == 0)
    {
        move.useMapStartPosition = true;

        if (yawUnits.has_value() && *yawUnits == 0)
        {
            move.directionDegrees.reset();
        }
    }

    const uint32_t transitionTextId =
        argumentCount >= 7 && lua_type(pLuaState, 7) != LUA_TNIL
            ? static_cast<uint32_t>(std::max(0, static_cast<int>(luaL_checkinteger(pLuaState, 7))))
            : 0u;
    const uint32_t transitionImageId =
        argumentCount >= 8 && lua_type(pLuaState, 8) != LUA_TNIL
            ? static_cast<uint32_t>(std::max(0, static_cast<int>(luaL_checkinteger(pLuaState, 8))))
            : 0u;

    // A table after the map name: {direct = true} moves without the leave-the-dungeon dialogue (an exit with neither
    // house nor icon, as the original does: falling off Celeste); {keepHeight = true} arrives at z in the air.
    bool direct = false;

    if (argumentCount >= 10 && lua_type(pLuaState, 10) == LUA_TTABLE)
    {
        lua_getfield(pLuaState, 10, "direct");
        direct = lua_toboolean(pLuaState, -1) != 0;
        lua_pop(pLuaState, 1);
        lua_getfield(pLuaState, 10, "keepHeight");
        move.keepHeight = lua_toboolean(pLuaState, -1) != 0;
        lua_pop(pLuaState, 1);
    }

    const bool confirmationRequired = transitionTextId != 0 || transitionImageId != 0
        || (!direct && moveToMapLeavesIndoorDungeon(pExecutionContext, move));

    // A move to another map is a transition request, as a house's or a map edge's is (scenarios assert on it).
    if (move.mapName.has_value())
    {
        // The clicked doorway goes on the journal map as soon as it offers travel, even if the party declines.
        Party *pParty = writableParty(pLuaState);

        if (pParty != nullptr && pExecutionContext != nullptr && pRuntimeState->activeEventMapNoteSourcePoint)
        {
            const EventRuntimeState::MapNoteSourcePoint &point = *pRuntimeState->activeEventMapNoteSourcePoint;
            pParty->campaign().rememberMapTransition(toLowerCopy(pRuntimeState->mapFileName),
                pExecutionContext->currentEventId, point.x, point.y, toLowerCopy(*move.mapName));
        }

        EventRuntimeState::MapTransitionTrace trace = {};
        trace.sourceKind = "lua_event";
        trace.eventId = move.traceEventId;
        trace.confirmationRequired = confirmationRequired;
        trace.destinationMap = *move.mapName;
        trace.destinationName = move.traceDestinationName;
        trace.useStartPosition = move.useMapStartPosition;
        trace.x = move.x;
        trace.y = move.y;
        trace.z = move.z;
        trace.directionDegrees = move.directionDegrees;
        pRuntimeState->lastMapTransitionRequested = std::move(trace);
    }

    if (confirmationRequired)
    {
        EventRuntimeState::PendingDialogueContext context = {};
        context.kind = DialogueContextKind::MapTransition;
        context.transitionMapMove = std::move(move);
        context.transitionTextId = transitionTextId;
        context.transitionImageId = transitionImageId;
        pRuntimeState->pendingDialogueContext = std::move(context);
    }
    else
    {
        GAMEPLAY_DEBUG_TRACE(
            "event_move_to_map_queued map=\"" + pRuntimeState->mapFileName + "\""
            + " event_id=" + std::to_string(pExecutionContext != nullptr ? pExecutionContext->currentEventId : 0)
            + " scope=\""
            + (pExecutionContext != nullptr && pExecutionContext->executingGlobalHandler ? "global" : "local")
            + "\" target_map=\"" + move.mapName.value_or(std::string("current_map")) + "\""
            + " use_start_position=" + (move.useMapStartPosition ? std::string("true") : std::string("false"))
            + " pos=(" + std::to_string(move.x)
            + "," + std::to_string(move.y)
            + "," + std::to_string(move.z) + ")"
            + " direction_degrees="
            + (move.directionDegrees.has_value() ? std::to_string(*move.directionDegrees) : std::string("none")));
        move.forced = true;
        pRuntimeState->pendingMapMove = std::move(move);
    }

    return 0;
}

int luaCastSpell(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr)
    {
        return 0;
    }

    pExecutionContext->pSceneEventContext->castEventSpell(
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)),
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2)),
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 3)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 4)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 5)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 6)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 7)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 8)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 9)));
    return 0;
}

// evt.StopTimer(eventId) / evt.StartTimer(eventId[, delaySeconds]): stop the event's timers, or run them again with
// their next alarm delaySeconds from now (game seconds, as RegisterMapTimerEvent's; default: one interval).
int luaStopTimer(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState != nullptr)
    {
        pRuntimeState->timerControls.push_back({uint16_t(luaL_checkinteger(pLuaState, 1)), false, -1.0});
    }
    return 0;
}

int luaStartTimer(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState != nullptr)
    {
        const double delaySeconds = luaL_optnumber(pLuaState, 2, -1.0);
        pRuntimeState->timerControls.push_back(
            {uint16_t(luaL_checkinteger(pLuaState, 1)), true, delaySeconds >= 0.0 ? delaySeconds / 60.0 : -1.0});
    }
    return 0;
}

int luaAimDecoration(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState != nullptr)
    {
        EventRuntimeState::DecorationAim &aim =
            pRuntimeState->decorationAims[eventReferenceId(luaL_checkinteger(pLuaState, 1))];
        constexpr double RadiansPerDegree = 3.14159265358979323846 / 180.0;
        aim.targetRadians = static_cast<float>(luaL_checknumber(pLuaState, 2) * RadiansPerDegree);
        aim.radiansPerSecond = static_cast<float>(std::max(0.0, luaL_optnumber(pLuaState, 3, 0.0)) * RadiansPerDegree);
        if (aim.radiansPerSecond <= 0.0f)
        {
            aim.currentRadians = aim.targetRadians;
        }
    }
    return 0;
}

int luaRecoilDecoration(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState != nullptr)
    {
        EventRuntimeState::DecorationAim &aim =
            pRuntimeState->decorationAims[eventReferenceId(luaL_checkinteger(pLuaState, 1))];
        aim.recoilDistance = static_cast<float>(luaL_checknumber(pLuaState, 2));
        aim.recoilSeconds = static_cast<float>(std::max(0.0, luaL_checknumber(pLuaState, 3)));
        aim.recoilElapsedSeconds = 0.0f;
    }
    return 0;
}

// evt.PlayDecorationClip(cog, clip[, mode]): the moving part of the decorations with this cog (a coffin's lid) plays
// its clip: mode "once" (default) plays it and holds its last frame, "loop" repeats it, "end" shows its last frame at
// once (a part left open, shown again on load); an empty clip returns the part to rest. Runtime only.
int luaPlayDecorationClip(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    if (pRuntimeState == nullptr)
    {
        return 0;
    }
    const uint32_t key = eventReferenceId(luaL_checkinteger(pLuaState, 1));
    const std::string clip = sanitizeEventString(luaL_checkstring(pLuaState, 2));
    const std::string mode = luaL_optstring(pLuaState, 3, "once");
    if (mode != "once" && mode != "loop" && mode != "end")
    {
        return luaL_error(pLuaState, "PlayDecorationClip: mode is once, loop or end");
    }
    if (clip.empty())
    {
        pRuntimeState->decorationClips.erase(key);
        return 0;
    }
    pRuntimeState->decorationClips[key] = {clip, mode == "end" ? std::numeric_limits<float>::max() : 0.0f,
        mode == "loop"};
    return 0;
}

// evt.DecorationAim(cog): the degrees it is turned from its map facing now.
int luaDecorationAim(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    double degrees = 0.0;
    if (pRuntimeState != nullptr)
    {
        const auto found = pRuntimeState->decorationAims.find(eventReferenceId(luaL_checkinteger(pLuaState, 1)));
        if (found != pRuntimeState->decorationAims.end())
        {
            degrees = double(found->second.currentRadians) * 180.0 / 3.14159265358979323846;
        }
    }
    lua_pushnumber(pLuaState, degrees);
    return 1;
}

// evt.FireMissile(missile, fromX, fromY, fromZ, toX, toY, toZ, damage, damageType, radius[, seconds[, strikesParty]]):
// returns whether it flew (EventMissileRequest).
int luaFireMissile(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    EventMissileRequest request;
    request.missile = sanitizeEventString(luaL_checkstring(pLuaState, 1));
    request.fromX = static_cast<float>(luaL_checknumber(pLuaState, 2));
    request.fromY = static_cast<float>(luaL_checknumber(pLuaState, 3));
    request.fromZ = static_cast<float>(luaL_checknumber(pLuaState, 4));
    request.toX = static_cast<float>(luaL_checknumber(pLuaState, 5));
    request.toY = static_cast<float>(luaL_checknumber(pLuaState, 6));
    request.toZ = static_cast<float>(luaL_checknumber(pLuaState, 7));
    request.damage = static_cast<int>(luaL_checkinteger(pLuaState, 8));
    request.damageType = sanitizeEventString(luaL_checkstring(pLuaState, 9));
    request.radius = static_cast<float>(luaL_checknumber(pLuaState, 10));
    request.flightSeconds = static_cast<float>(luaL_optnumber(pLuaState, 11, 0.0));
    request.strikesParty = lua_toboolean(pLuaState, 12) != 0;
    const bool fired = pExecutionContext != nullptr && pExecutionContext->pSceneEventContext != nullptr
        && pExecutionContext->pSceneEventContext->fireEventMissile(request);
    lua_pushboolean(pLuaState, fired ? 1 : 0);
    return 1;
}

// evt.SpendAction(seconds): using a console or a device takes the active character's action, as drinking a potion
// does: it recovers for the seconds (at least what it already had to wait). Returns whether there was one.
int luaSpendAction(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const float seconds = static_cast<float>(luaL_checknumber(pLuaState, 1));
    lua_pushboolean(pLuaState, pParty != nullptr && pParty->applyRecoveryToActiveMember(seconds) ? 1 : 0);
    return 1;
}

int luaFaceExpression(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);

    if (pParty == nullptr)
    {
        return 0;
    }

    const std::optional<PortraitId> portraitId = eventPortraitId(static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)));

    if (!portraitId)
    {
        return 0;
    }

    for (size_t memberIndex : selectedTargetMemberIndices(pLuaState))
    {
        Character *pMember = pParty->member(memberIndex);

        if (pMember == nullptr)
        {
            continue;
        }

        pMember->portraitState = *portraitId;
        pMember->portraitElapsedTicks = 0;
        pMember->portraitDurationTicks = DefaultEventPortraitDurationTicks;
        pMember->portraitSequenceCounter += 1;
    }

    return 0;
}

int luaCheckItemsCount(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const Party *pParty = readableParty(pLuaState);
    const int argumentCount = lua_gettop(pLuaState);

    if (argumentCount >= 3)
    {
        const uint32_t minimumItemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
        const uint32_t maximumItemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 2)));
        const int32_t requiredCount = static_cast<int32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 3)));
        const int32_t currentCount =
            inventoryItemCountInRange(*pRuntimeState, pParty, minimumItemId, maximumItemId, std::nullopt);
        lua_pushboolean(pLuaState, currentCount >= requiredCount);
        return 1;
    }

    const uint32_t itemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const int32_t requiredCount = static_cast<int32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 2)));
    const int32_t currentCount = EventRuntime::getInventoryItemCount(
        *pRuntimeState,
        pParty,
        itemId,
        singleTargetMemberIndex(selectedTargetMemberIndices(pLuaState)));
    lua_pushboolean(pLuaState, currentCount >= requiredCount);
    return 1;
}

// evt.CountItems(minItemId, maxItemId): how many items of the range the party carries.
int luaCountItems(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const Party *pParty = readableParty(pLuaState);
    const uint32_t minimumItemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
    const uint32_t maximumItemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 2)));
    lua_pushinteger(
        pLuaState, inventoryItemCountInRange(*pRuntimeState, pParty, minimumItemId, maximumItemId, std::nullopt));
    return 1;
}

int luaCheckSkill(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);

    if (pParty == nullptr)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    const int rawSkillArgument = std::max(0, static_cast<int>(luaL_checkinteger(pLuaState, 1)));
    const int rawMasteryArgument = std::max(0, static_cast<int>(luaL_checkinteger(pLuaState, 2)));
    const std::optional<std::string> skillName =
        skillNameForCheckSkillArgument(static_cast<uint32_t>(rawSkillArgument));
    const uint32_t level = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 3));
    bool passed = false;

    if (!skillName)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    if (Party::isPartyWideUtilitySkill(*skillName))
    {
        const std::optional<size_t> memberIndex = pParty->bestPartyWideUtilitySkillMemberIndex(*skillName);
        const Character *pMember = memberIndex ? pParty->member(*memberIndex) : nullptr;
        passed =
            pMember != nullptr
            && characterMeetsSkillCheck(*pMember, *skillName, static_cast<uint32_t>(rawMasteryArgument), level);
    }
    else
    {
        for (size_t memberIndex : selectedTargetMemberIndices(pLuaState))
        {
            const Character *pMember = pParty->member(memberIndex);

            if (pMember != nullptr
                && characterMeetsSkillCheck(*pMember, *skillName, static_cast<uint32_t>(rawMasteryArgument), level))
            {
                passed = true;
                break;
            }
        }
    }

    lua_pushboolean(pLuaState, passed);
    return 1;
}

int luaSummonItem(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr)
    {
        return 0;
    }

    pExecutionContext->pSceneEventContext->summonEventItem(
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 2)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 3)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 4)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 5)),
        static_cast<uint32_t>(luaL_optinteger(pLuaState, 6, 1)),
        luaEventBoolean(pLuaState, 7));
    return 0;
}

// evt.SummonRandomItem(treasureLevel, kindItemId, x, y, z, speed, count, randomRotate): count random items of the
// treasure level and of the kind (equip type) of kindItemId, thrown like evt.SummonItem. MM8 encodes this in its
// summon payload as treasureLevel * 1000 + kindItemId.
int luaSummonRandomItem(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    Party *pParty = writableParty(pLuaState);
    const ItemTable *pItemTable = pParty != nullptr ? pParty->itemTable() : nullptr;

    if (pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr
        || pRuntimeState == nullptr || pItemTable == nullptr)
    {
        return 0;
    }

    const uint32_t treasureLevel = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const ItemDefinition *pKind = pItemTable->get(static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2)));

    if (pKind == nullptr)
    {
        return 0;
    }

    const std::string kindEquipStat = pKind->equipStat;
    const uint32_t count = static_cast<uint32_t>(luaL_optinteger(pLuaState, 7, 1));

    for (uint32_t index = 0; index < count; ++index)
    {
        const std::optional<InventoryItem> item = generateRandomEventItem(
            *pRuntimeState,
            pParty,
            treasureLevel,
            [&kindEquipStat](const ItemDefinition &itemDefinition)
            {
                return itemDefinition.equipStat == kindEquipStat;
            });

        if (item)
        {
            pExecutionContext->pSceneEventContext->summonEventInventoryItem(
                *item,
                static_cast<int32_t>(luaL_checkinteger(pLuaState, 3)),
                static_cast<int32_t>(luaL_checkinteger(pLuaState, 4)),
                static_cast<int32_t>(luaL_checkinteger(pLuaState, 5)),
                static_cast<int32_t>(luaL_checkinteger(pLuaState, 6)),
                luaEventBoolean(pLuaState, 8));
        }
    }

    return 0;
}

// evt.SummonGold(amount, x, y, z[, speed]): a gold heap of the amount on the ground. Returns whether it appeared.
int luaSummonGold(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const lua_Integer amount = luaL_checkinteger(pLuaState, 1);
    const bool summoned = pExecutionContext != nullptr && pExecutionContext->pSceneEventContext != nullptr
        && amount > 0
        && pExecutionContext->pSceneEventContext->summonEventGold(
            static_cast<uint32_t>(amount),
            static_cast<int32_t>(luaL_checkinteger(pLuaState, 2)),
            static_cast<int32_t>(luaL_checkinteger(pLuaState, 3)),
            static_cast<int32_t>(luaL_checkinteger(pLuaState, 4)),
            static_cast<int32_t>(luaL_optinteger(pLuaState, 5, 0)));
    lua_pushboolean(pLuaState, summoned ? 1 : 0);
    return 1;
}

int luaSummonObject(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr)
    {
        return 0;
    }

    pExecutionContext->pSceneEventContext->summonEventObject(
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 2)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 3)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 4)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 5)),
        static_cast<uint32_t>(luaL_optinteger(pLuaState, 6, 1)),
        luaEventBoolean(pLuaState, 7));
    return 0;
}

int luaSetMonsterGroup(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    pRuntimeState->actorIdGroupOverrides[static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1))] =
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    return 0;
}

int luaSetNpcGreeting(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t greetingId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    pRuntimeState->npcGreetingOverrides[npcId] = greetingId;
    pRuntimeState->npcGreetingDisplayCounts[npcId] = 0;

    if (pExecutionContext->pParty != nullptr)
    {
        pExecutionContext->pParty->campaign().setNpcGreetingOverride(npcId, greetingId);
    }

    return 0;
}

int luaSetNpcName(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const char *pName = luaL_checkstring(pLuaState, 2);

    if (pRuntimeState != nullptr)
    {
        if (pName[0] == '\0')
        {
            pRuntimeState->npcNameOverrides.erase(npcId);
        }
        else
        {
            pRuntimeState->npcNameOverrides[npcId] = pName;
        }
    }

    return 0;
}

int luaSetNpcPicture(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t pictureId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));

    if (pRuntimeState != nullptr)
    {
        if (pictureId == 0)
        {
            pRuntimeState->npcPictureOverrides.erase(npcId);
        }
        else
        {
            pRuntimeState->npcPictureOverrides[npcId] = pictureId;
        }
    }

    return 0;
}

int luaSetNpcProfession(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t professionId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));

    if (pRuntimeState != nullptr)
    {
        if (professionId == 0)
        {
            pRuntimeState->npcProfessionOverrides.erase(npcId);
        }
        else
        {
            pRuntimeState->npcProfessionOverrides[npcId] = professionId;
        }
    }

    return 0;
}

int luaSetNpcItem(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const bool isGive = lua_gettop(pLuaState) < 3 || luaEventBoolean(pLuaState, 3);
    pRuntimeState->npcItemOverrides[npcId] = isGive ? itemId : 0;

    if (pExecutionContext->pParty != nullptr)
    {
        pExecutionContext->pParty->campaign().setNpcItemOverride(npcId, isGive ? itemId : 0);
    }

    return 0;
}

int luaSetMonsterItem(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t actorId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const bool isGive = lua_gettop(pLuaState) < 3 || luaEventBoolean(pLuaState, 3);

    if (isGive && itemId != 0)
    {
        const auto primaryIterator = pRuntimeState->actorItemOverrides.find(actorId);

        if (primaryIterator == pRuntimeState->actorItemOverrides.end() || primaryIterator->second == 0)
        {
            pRuntimeState->actorItemOverrides[actorId] = itemId;
        }
        else if (primaryIterator->second != itemId)
        {
            std::vector<uint32_t> &extraItems = pRuntimeState->actorExtraItemOverrides[actorId];

            if (std::find(extraItems.begin(), extraItems.end(), itemId) == extraItems.end())
            {
                extraItems.push_back(itemId);
            }
        }

        pRuntimeState->actorSetMasks[actorId] |= static_cast<uint32_t>(EvtActorAttribute::HasItem);
        pRuntimeState->actorClearMasks[actorId] &= ~static_cast<uint32_t>(EvtActorAttribute::HasItem);
    }
    else
    {
        pRuntimeState->actorItemOverrides.erase(actorId);
        pRuntimeState->actorExtraItemOverrides.erase(actorId);
        pRuntimeState->actorClearMasks[actorId] |= static_cast<uint32_t>(EvtActorAttribute::HasItem);
        pRuntimeState->actorSetMasks[actorId] &= ~static_cast<uint32_t>(EvtActorAttribute::HasItem);
    }

    return 0;
}

int luaFaceAnimation(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);

    if (pParty == nullptr)
    {
        return 0;
    }

    const uint32_t legacyFaceAnimationId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const std::optional<SpeechId> speechId = speechIdForLegacyFaceAnimationId(legacyFaceAnimationId);

    if (!speechId)
    {
        return 0;
    }

    if (legacyFaceAnimationId == static_cast<uint32_t>(FaceAnimationId::DoorLocked))
    {
        pParty->requestSpeech(pParty->activeMemberIndex(), *speechId);
        return 0;
    }

    for (size_t memberIndex : selectedTargetMemberIndices(pLuaState))
    {
        pParty->requestSpeech(memberIndex, *speechId);
    }

    return 0;
}

int luaChangeGroupToGroup(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    pRuntimeState->actorGroupOverrides[static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1))] =
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    return 0;
}

int luaChangeGroupAlly(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    pRuntimeState->actorGroupAllyOverrides[static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1))] =
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    return 0;
}

int luaCheckSeason(lua_State *pLuaState)
{
    lua_pushboolean(
        pLuaState,
        currentSeasonFromRuntimeState(*readableRuntimeState(pLuaState))
            == static_cast<EvtSeason>(luaL_checkinteger(pLuaState, 1)));
    return 1;
}

int luaSetChestBit(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t chestId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t flag = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const bool isOn = luaEventBoolean(pLuaState, 3);

    if (isOn)
    {
        pRuntimeState->chestSetMasks[chestId] |= flag;
        pRuntimeState->chestClearMasks[chestId] &= ~flag;
    }
    else
    {
        pRuntimeState->chestClearMasks[chestId] |= flag;
        pRuntimeState->chestSetMasks[chestId] &= ~flag;
    }

    if ((flag & static_cast<uint32_t>(EvtChestFlag::Opened)) != 0 && isOn)
    {
        pRuntimeState->openedChestIds.push_back(chestId);
        pRuntimeState->openedChestRequests.push_back(
            EventRuntimeState::OpenedChestRequest{
                .chestId = chestId,
                .openedByTelekinesis = pRuntimeState->activeEventOpenedByTelekinesis,
                .decorationKey = pRuntimeState->activeEventDecorationKey,
            });
    }

    return 0;
}

int luaEnsureChestItem(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    const uint32_t chestId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    EventRuntimeState::ChestItemRequest request = {};
    request.itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    request.gridX = static_cast<uint8_t>(std::clamp(static_cast<int>(luaL_optinteger(pLuaState, 3, 0)), 0, 255));
    request.gridY = static_cast<uint8_t>(std::clamp(static_cast<int>(luaL_optinteger(pLuaState, 4, 0)), 0, 255));

    if (request.itemId != 0)
    {
        pRuntimeState->chestItemRequests[chestId].push_back(request);
    }

    return 0;
}

int luaRemoveFollowerProfession(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t professionId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));

    if (pRuntimeState == nullptr)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    const auto iterator = std::find_if(
        pRuntimeState->hiredNpcFollowers.begin(),
        pRuntimeState->hiredNpcFollowers.end(),
        [professionId](const EventRuntimeState::HiredNpcFollower &follower)
        {
            return follower.professionId == professionId;
        });

    if (iterator != pRuntimeState->hiredNpcFollowers.end())
    {
        const uint32_t npcId = iterator->npcId;
        pRuntimeState->hiredNpcFollowers.erase(iterator);
        pRuntimeState->unavailableNpcIds.erase(npcId);

        Party *pParty = writableParty(pLuaState);
        if (pParty != nullptr)
        {
            pParty->removeHiredNpcFollower(npcId);
            pParty->campaign().setNpcUnavailable(npcId, false);
        }

        lua_pushboolean(pLuaState, 1);
        return 1;
    }

    lua_pushboolean(pLuaState, 0);
    return 1;
}

int luaHasArcomageWin(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const lua_Integer house = luaL_checkinteger(pLuaState, 1);
    lua_pushboolean(pLuaState, pParty && house > 0 && house <= 65535 && pParty->campaign().hasArcomageWinAt(house));
    return 1;
}

int luaHasFollowerNpc(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));

    if (pRuntimeState == nullptr || npcId == 0)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    const bool hasFollower = std::find_if(
        pRuntimeState->hiredNpcFollowers.begin(),
        pRuntimeState->hiredNpcFollowers.end(),
        [npcId](const EventRuntimeState::HiredNpcFollower &follower)
        {
            return follower.npcId == npcId;
        }) != pRuntimeState->hiredNpcFollowers.end();

    lua_pushboolean(pLuaState, hasFollower ? 1 : 0);
    return 1;
}

// The most NPC followers a party has, as the hire dialogue counts them (GameplayDialogController).
constexpr size_t MaxNpcFollowerCount = 4;

// The NPC follows the acting party (the event state's list and the party's own), its name and picture as events set
// them.
void addHiredFollowerNpc(
    lua_State *pLuaState,
    EventRuntimeState *pRuntimeState,
    uint32_t npcId,
    uint32_t professionId,
    uint32_t weeklyCost)
{
    EventRuntimeState::HiredNpcFollower follower = {};
    follower.npcId = npcId;
    follower.professionId = professionId;
    follower.weeklyCost = weeklyCost;

    const std::unordered_map<uint32_t, std::string>::const_iterator nameIt =
        pRuntimeState->npcNameOverrides.find(npcId);
    if (nameIt != pRuntimeState->npcNameOverrides.end())
    {
        follower.name = nameIt->second;
    }

    const std::unordered_map<uint32_t, uint32_t>::const_iterator pictureIt =
        pRuntimeState->npcPictureOverrides.find(npcId);
    if (pictureIt != pRuntimeState->npcPictureOverrides.end())
    {
        follower.pictureId = pictureIt->second;
    }

    const auto iterator = std::find_if(
        pRuntimeState->hiredNpcFollowers.begin(),
        pRuntimeState->hiredNpcFollowers.end(),
        [npcId](const EventRuntimeState::HiredNpcFollower &existingFollower)
        {
            return existingFollower.npcId == npcId;
        });

    if (iterator == pRuntimeState->hiredNpcFollowers.end())
    {
        pRuntimeState->hiredNpcFollowers.push_back(follower);
    }
    else
    {
        *iterator = follower;
    }

    pRuntimeState->unavailableNpcIds.insert(npcId);

    Party *pParty = writableParty(pLuaState);
    if (pParty != nullptr)
    {
        pParty->addHiredNpcFollower(follower);
        pParty->campaign().setNpcUnavailable(npcId, true);
    }
}

int luaAddFollowerNpc(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t professionId = static_cast<uint32_t>(luaL_optinteger(pLuaState, 2, 0));
    const uint32_t weeklyCost = static_cast<uint32_t>(luaL_optinteger(pLuaState, 3, 0));

    if (pRuntimeState == nullptr || npcId == 0)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    addHiredFollowerNpc(pLuaState, pRuntimeState, npcId, professionId, weeklyCost);
    lua_pushboolean(pLuaState, 1);
    return 1;
}

// The mod Lua API's evt.AddFollower (ModLuaApi.yml, feature followers 1): the NPC joins the acting party (in a co-op
// session the party of the player whose event runs) as a quest follower, with no profession and no fee, when the
// party has room (MaxNpcFollowerCount) and its world has NPC followers. False, and nothing changes, when it has no room,
// the world has none or the NPC follows another party of the session; true when it joined or already follows.
// AddFollowerNpc, which the game's own scripts call, adds whatever the party holds.
int luaJoinFollowerNpc(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const Party *pParty = writableParty(pLuaState);

    if (pRuntimeState == nullptr || npcId == 0 || (pParty != nullptr && !pParty->npcFollowersActive()))
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    const std::vector<EventRuntimeState::HiredNpcFollower> &followers = pRuntimeState->hiredNpcFollowers;

    if (std::any_of(followers.begin(), followers.end(),
            [npcId](const EventRuntimeState::HiredNpcFollower &follower) { return follower.npcId == npcId; }))
    {
        lua_pushboolean(pLuaState, 1);
        return 1;
    }

    const bool followsAnotherParty = std::any_of(pRuntimeState->coopParties.begin(), pRuntimeState->coopParties.end(),
        [pParty, npcId](const Party *pOtherParty)
        { return pOtherParty != pParty && pOtherParty->hasHiredNpcFollower(npcId); });

    if (followsAnotherParty || followers.size() >= MaxNpcFollowerCount)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    addHiredFollowerNpc(pLuaState, pRuntimeState, npcId, 0, 0);
    lua_pushboolean(pLuaState, 1);
    return 1;
}

int luaRemoveFollowerNpc(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));

    if (pRuntimeState == nullptr || npcId == 0)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    const auto iterator = std::remove_if(
        pRuntimeState->hiredNpcFollowers.begin(),
        pRuntimeState->hiredNpcFollowers.end(),
        [npcId](const EventRuntimeState::HiredNpcFollower &follower)
        {
            return follower.npcId == npcId;
        });

    const bool removed = iterator != pRuntimeState->hiredNpcFollowers.end();
    if (removed)
    {
        pRuntimeState->hiredNpcFollowers.erase(iterator, pRuntimeState->hiredNpcFollowers.end());
    }

    pRuntimeState->unavailableNpcIds.erase(npcId);

    Party *pParty = writableParty(pLuaState);
    if (pParty != nullptr)
    {
        pParty->removeHiredNpcFollower(npcId);
        pParty->campaign().setNpcUnavailable(npcId, false);
    }

    // An NPC follows one party, and in a co-op session that need not be the acting player's: a guest who hands the
    // Dwarf King his rescued dwarves sends them home from the host's party too.
    for (Party *pOtherParty : pRuntimeState->coopParties)
    {
        if (pOtherParty != pParty)
        {
            pOtherParty->removeHiredNpcFollower(npcId);
        }
    }

    lua_pushboolean(pLuaState, removed ? 1 : 0);
    return 1;
}

int luaCurrentGameMinutes(lua_State *pLuaState)
{
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(executionContextFromLua(pLuaState));
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const int32_t currentGameMinutes = pSceneEventContext != nullptr
        ? std::max(0, floorToInt(pSceneEventContext->currentGameMinutes()))
        : (pRuntimeState != nullptr ? currentGameMinutesFromRuntimeState(*pRuntimeState) : 0);
    lua_pushinteger(pLuaState, currentGameMinutes);
    return 1;
}

int luaAdvanceGameMinutes(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const float minutes = static_cast<float>(luaL_checknumber(pLuaState, 1));

    if (pExecutionContext == nullptr || pExecutionContext->readonly || minutes == 0.0f)
    {
        return 0;
    }

    IGameplayWorldRuntime *pWorldRuntime = dynamic_cast<IGameplayWorldRuntime *>(pExecutionContext->pSceneEventContext);
    if (pWorldRuntime != nullptr)
    {
        pWorldRuntime->advanceGameMinutes(minutes);
    }

    // The original engines store buff expiry as an absolute game time, so a script jumping the clock (the two-week
    // MMerge cast-off to Harmondale) also runs out the party's buffs; ours count down, so age them with the clock.
    if (Party *pParty = writableParty(pLuaState))
    {
        pParty->advanceTimedStates(minutes * 60.0f);
    }

    return 0;
}

// Rests the party as a boat or stable trip does: buffs end without their aftereffects (Haste's weakness), and sleep,
// weakness and the other temporary conditions clear.
int luaRestAndHealParty(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->readonly)
    {
        return 0;
    }

    if (Party *pParty = writableParty(pLuaState))
    {
        pParty->restAndHealAll();
    }

    return 0;
}

int luaGetRuntimeVariable(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const uint32_t rawVariableId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));

    if (pRuntimeState == nullptr)
    {
        lua_pushinteger(pLuaState, 0);
        return 1;
    }

    const std::unordered_map<uint32_t, int32_t>::const_iterator iterator = pRuntimeState->variables.find(rawVariableId);
    lua_pushinteger(pLuaState, iterator != pRuntimeState->variables.end() ? iterator->second : 0);
    return 1;
}

int luaSetRuntimeVariable(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t rawVariableId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const int32_t value = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));

    if (pRuntimeState != nullptr)
    {
        if (value == 0)
        {
            pRuntimeState->variables.erase(rawVariableId);
        }
        else
        {
            pRuntimeState->variables[rawVariableId] = value;
        }
    }

    return 0;
}

int luaGetActiveEventSpellId(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    lua_pushinteger(pLuaState, pRuntimeState != nullptr ? pRuntimeState->activeEventSpellId : 0);
    return 1;
}

int luaGetPartyVariable(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const uint16_t variableId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 1));
    lua_pushinteger(pLuaState, pParty != nullptr ? pParty->campaign().eventVariableValue(variableId) : 0);
    return 1;
}

int luaSetPartyVariable(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const uint16_t variableId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 1));
    const int32_t value = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));

    if (pParty != nullptr)
    {
        pParty->campaign().setEventVariableValue(variableId, value);
    }

    return 0;
}

int luaGetClassId(lua_State *pLuaState)
{
    const char *pClassName = luaL_checkstring(pLuaState, 1);
    const std::optional<uint32_t> classId =
        tableBackedClassIdForName(readableParty(pLuaState), pClassName != nullptr ? pClassName : "");
    lua_pushinteger(pLuaState, classId ? static_cast<lua_Integer>(*classId) : -1);
    return 1;
}

int luaGetClassName(lua_State *pLuaState)
{
    const uint32_t classId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const std::optional<std::string> className = tableBackedClassNameForId(readableParty(pLuaState), classId);
    lua_pushstring(pLuaState, className ? className->c_str() : "");
    return 1;
}

int luaGetClassDisplayName(lua_State *pLuaState)
{
    const std::optional<std::string> className = luaClassNameArgument(pLuaState, 1);
    const std::string name = className ? Engine::localize(displayClassName(*className), "class") : "";
    lua_pushlstring(pLuaState, name.data(), name.size());
    return 1;
}

int luaGetPlayerClass(lua_State *pLuaState)
{
    keepHandlerGiftsPersonal(pLuaState);
    const Party *pParty = readableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    const Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;

    if (pMember == nullptr)
    {
        lua_pushinteger(pLuaState, -1);
        return 1;
    }

    const std::optional<uint32_t> classId = tableBackedClassIdForName(pParty, scriptClassName(pParty, *pMember));
    lua_pushinteger(pLuaState, classId ? static_cast<lua_Integer>(*classId) : -1);
    return 1;
}

int luaGetPlayerClassName(lua_State *pLuaState)
{
    keepHandlerGiftsPersonal(pLuaState);
    const Party *pParty = readableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    const Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;
    lua_pushstring(pLuaState, pMember != nullptr ? scriptClassName(pParty, *pMember).c_str() : "");
    return 1;
}

int luaSetPlayerClass(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    const std::optional<std::string> className = luaClassNameArgument(pLuaState, 2);

    const Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;
    const std::optional<std::string> memberClassName =
        pMember != nullptr && className ? scriptClassChange(pParty, *pMember, *className) : std::nullopt;

    if (!memberClassName)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    lua_pushboolean(pLuaState, pParty->setMemberClassName(*memberIndex, *memberClassName) ? 1 : 0);
    return 1;
}

// The hive mind's directives (docs/kreegan/HIVE_MIND.md, the party's HiveMindTable): nothing without one.
const HiveMindDirective *luaDirectiveArgument(lua_State *pLuaState, int argumentIndex)
{
    const Party *pParty = readableParty(pLuaState);
    const HiveMindTable *pTable = pParty != nullptr ? pParty->hiveMindTable() : nullptr;
    const char *pId = luaL_checkstring(pLuaState, argumentIndex);
    return pTable != nullptr && pId != nullptr ? pTable->findDirective(pId) : nullptr;
}

void pushStringList(lua_State *pLuaState, const std::vector<std::string> &values)
{
    lua_createtable(pLuaState, int(values.size()), 0);

    for (size_t index = 0; index < values.size(); ++index)
    {
        lua_pushstring(pLuaState, values[index].c_str());
        lua_rawseti(pLuaState, -2, lua_Integer(index + 1));
    }
}

void pushIdList(lua_State *pLuaState, const std::vector<uint32_t> &values)
{
    lua_createtable(pLuaState, int(values.size()), 0);

    for (size_t index = 0; index < values.size(); ++index)
    {
        lua_pushinteger(pLuaState, lua_Integer(values[index]));
        lua_rawseti(pLuaState, -2, lua_Integer(index + 1));
    }
}

// evt.ReportDirective(id): closes a ready directive (HiveMindServices::reportDirective): returns whether it did, the
// Queen's or the refusal's line, and the NPC followers handed in, which the caller sends off (evt.RemoveFollowerNpc).
int luaReportDirective(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const HiveMindDirective *pDirective = luaDirectiveArgument(pLuaState, 1);

    if (pParty == nullptr || pDirective == nullptr)
    {
        lua_pushboolean(pLuaState, 0);
        lua_pushstring(pLuaState, "");
        lua_newtable(pLuaState);
        return 3;
    }

    const HiveMindServices::DirectiveResult result = HiveMindServices::reportDirective(*pParty,
        *pParty->hiveMindTable(), *pDirective, pRuntimeState != nullptr ? pRuntimeState->activeHistoryContinentId : 1);
    lua_pushboolean(pLuaState, result.succeeded ? 1 : 0);
    lua_pushstring(pLuaState, result.message.c_str());
    pushIdList(pLuaState, result.followersTaken);
    return 3;
}

// evt.DirectiveState(id): "hidden", "open", "ready" or "done" ("hidden" for an unknown id).
int luaDirectiveState(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const HiveMindDirective *pDirective = luaDirectiveArgument(pLuaState, 1);
    const HiveMindServices::DirectiveState state = pParty != nullptr && pDirective != nullptr
        ? HiveMindServices::directiveState(*pParty, *pDirective)
        : HiveMindServices::DirectiveState::Hidden;
    static constexpr const char *Names[] = {"hidden", "open", "ready", "done"};
    lua_pushstring(pLuaState, Names[size_t(state)]);
    return 1;
}

// evt.ReadyDirectives(): the ids of the Secretary's directives the party can hand in now, in table order.
int luaReadyDirectives(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const HiveMindTable *pTable = pParty != nullptr ? pParty->hiveMindTable() : nullptr;
    std::vector<std::string> ids;

    if (pTable == nullptr)
    {
        pushStringList(pLuaState, ids);
        return 1;
    }

    for (const HiveMindDirective &directive : pTable->directives())
    {
        if (directive.handIn == HiveMindHandIn::Secretary
            && HiveMindServices::directiveState(*pParty, directive) == HiveMindServices::DirectiveState::Ready)
        {
            ids.push_back(directive.id);
        }
    }

    pushStringList(pLuaState, ids);
    return 1;
}

// evt.UpdateDirectives(): gives the directives due on this map (HiveMindServices::updateDirectives); returns the
// Voice's lines.
int luaUpdateDirectives(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    std::vector<std::string> lines;

    if (pParty != nullptr && pParty->hiveMindTable() != nullptr)
    {
        lines = HiveMindServices::updateDirectives(*pParty, *pParty->hiveMindTable(),
            pRuntimeState != nullptr ? pRuntimeState->mapFileName : std::string());
    }

    pushStringList(pLuaState, lines);
    return 1;
}

// evt.TakeDirectiveMail(mapStem): on the map of that stem (the mailbox's, "outa1"), the reported directives' items
// now due in the mailbox, marked mailed (the script puts them into the chest with evt.EnsureChestItem); elsewhere
// none.
int luaTakeDirectiveMail(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    std::string mapStem = luaL_checkstring(pLuaState, 1);
    std::string map = pRuntimeState != nullptr ? pRuntimeState->mapFileName : std::string();
    const auto lower = [](std::string &text)
    {
        std::transform(text.begin(), text.end(), text.begin(), [](unsigned char c) { return char(std::tolower(c)); });
    };
    lower(mapStem);
    lower(map);
    std::vector<uint32_t> items;

    if (pParty != nullptr && pParty->hiveMindTable() != nullptr && map.substr(0, map.rfind('.')) == mapStem)
    {
        items = HiveMindServices::takeDueMail(*pParty, *pParty->hiveMindTable());
    }

    pushIdList(pLuaState, items);
    return 1;
}

// evt.ReplaceItem(from, to): the first carried or worn item `from` becomes `to`, keeping its enchantment, charges and
// identification (a Forge's upgrade).
int luaReplaceItem(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const uint32_t fromItemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t toItemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    lua_pushboolean(pLuaState,
        pParty != nullptr && HiveMindServices::replaceItem(*pParty, fromItemId, toItemId) ? 1 : 0);
    return 1;
}

int luaGetClassSkillCap(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const ClassSkillTable *pClassSkillTable = pParty != nullptr ? pParty->classSkillTable() : nullptr;
    const std::optional<std::string> className = luaClassNameArgument(pLuaState, 1);
    const char *pSkillName = luaL_checkstring(pLuaState, 2);

    if (pClassSkillTable == nullptr || !className || pSkillName == nullptr)
    {
        lua_pushinteger(pLuaState, 0);
        return 1;
    }

    lua_pushinteger(
        pLuaState,
        static_cast<lua_Integer>(pClassSkillTable->getClassCap(*className, pSkillName)));
    return 1;
}

int luaCanClassLearnSkill(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const ClassSkillTable *pClassSkillTable = pParty != nullptr ? pParty->classSkillTable() : nullptr;
    const std::optional<std::string> className = luaClassNameArgument(pLuaState, 1);
    const char *pSkillName = luaL_checkstring(pLuaState, 2);
    const SkillMastery requiredMastery =
        static_cast<SkillMastery>(std::clamp(static_cast<int>(luaL_optinteger(pLuaState, 3, 1)), 1, 4));

    lua_pushboolean(
        pLuaState,
        pClassSkillTable != nullptr
            && className
            && pSkillName != nullptr
            && pClassSkillTable->getClassCap(*className, pSkillName) >= requiredMastery);
    return 1;
}

int luaCanPlayerLearnSkill(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    const Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;
    const ClassSkillTable *pClassSkillTable = pParty != nullptr ? pParty->classSkillTable() : nullptr;
    const char *pSkillName = luaL_checkstring(pLuaState, 2);
    const SkillMastery requiredMastery =
        static_cast<SkillMastery>(std::clamp(static_cast<int>(luaL_optinteger(pLuaState, 3, 1)), 1, 4));

    lua_pushboolean(
        pLuaState,
        pMember != nullptr
            && pClassSkillTable != nullptr
            && pSkillName != nullptr
            && pClassSkillTable->getEffectiveCap(pMember->className, pMember->raceId, pSkillName)
                >= requiredMastery);
    return 1;
}

// The member's base level and mastery (0 none .. 4 Grandmaster) of a skill; 0, 0 when they lack it.
int luaGetPlayerSkill(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    const Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;
    const char *pSkillName = luaL_checkstring(pLuaState, 2);
    const CharacterSkill *pSkill =
        pMember != nullptr && skillAvailable(pSkillName) ? pMember->findSkill(pSkillName) : nullptr;
    lua_pushinteger(pLuaState, pSkill != nullptr ? static_cast<lua_Integer>(pSkill->level) : 0);
    lua_pushinteger(pLuaState, pSkill != nullptr ? static_cast<lua_Integer>(pSkill->mastery) : 0);
    return 2;
}

// Sets the member's skill to a base level and mastery (0 none .. 4 Grandmaster); level or mastery 0 removes it.
int luaSetPlayerSkill(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;
    const std::string skillName = canonicalSkillName(luaL_checkstring(pLuaState, 2));
    const uint32_t level = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 3)));
    const SkillMastery mastery =
        static_cast<SkillMastery>(std::clamp(static_cast<int>(luaL_checkinteger(pLuaState, 4)), 0, 4));

    // Implants cannot be taught while no world provides them (skillAvailable).
    if (pMember == nullptr || skillName.empty() || !skillAvailable(skillName))
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    // A skill the member learns by it shows the learned portrait effect, as the EVT skill variables'.
    if (setCharacterSkillValue(pParty, *pMember, skillName, level, mastery))
    {
        if (EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState))
        {
            queuePortraitFxRequest(*pRuntimeState, PortraitFxEventKind::QuestComplete, pParty, {*memberIndex});
        }
    }

    lua_pushboolean(pLuaState, 1);
    return 1;
}

void appendLuaStringTable(lua_State *pLuaState, int tableIndex, std::vector<std::string> &values)
{
    const lua_Integer tableLength = static_cast<lua_Integer>(lua_rawlen(pLuaState, tableIndex));

    for (lua_Integer index = 1; index <= tableLength; ++index)
    {
        lua_rawgeti(pLuaState, tableIndex, index);

        if (lua_type(pLuaState, -1) == LUA_TSTRING)
        {
            const char *pValue = lua_tostring(pLuaState, -1);
            values.emplace_back(pValue != nullptr ? pValue : "");
        }

        lua_pop(pLuaState, 1);
    }
}

bool appendPendingMessageText(lua_State *pLuaState, EventRuntimeState &runtimeState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || !pExecutionContext->pendingMessageText)
    {
        return false;
    }

    runtimeState.messages.push_back(*pExecutionContext->pendingMessageText);
    pExecutionContext->pendingMessageText.reset();
    return true;
}

bool currentLuaHandlerHasAddedMessage(lua_State *pLuaState, const EventRuntimeState &runtimeState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    return pExecutionContext != nullptr && runtimeState.messages.size() > pExecutionContext->initialMessageCount;
}

void tracePendingInputPromptCreated(
    const EventRuntimeState &runtimeState,
    const EventRuntimeState::PendingInputPrompt &prompt,
    const char *pSource)
{
    if (!gameplayDebugTraceEnabled() || gameplayDebugTraceSuppressed())
    {
        return;
    }

    const char *pContextKind = "none";

    if (runtimeState.pendingDialogueContext)
    {
        switch (runtimeState.pendingDialogueContext->kind)
        {
            case DialogueContextKind::None:
                pContextKind = "none";
                break;
            case DialogueContextKind::MapEvent:
                pContextKind = "map_event";
                break;
            case DialogueContextKind::MapTransition:
                pContextKind = "map_transition";
                break;
            case DialogueContextKind::HouseService:
                pContextKind = "house_service";
                break;
            case DialogueContextKind::NpcTalk:
                pContextKind = "npc_talk";
                break;
            case DialogueContextKind::NpcNews:
                pContextKind = "npc_news";
                break;
            case DialogueContextKind::Mm9Rude:
                pContextKind = "mm9_rude";
                break;
        }
    }

    GAMEPLAY_DEBUG_TRACE(
        std::string("input_prompt_created source=") + pSource
        + " map=" + traceQuoted(runtimeState.mapFileName)
        + " context=" + pContextKind
        + " event_id=" + std::to_string(prompt.eventId)
        + " continue_step=" + std::to_string(prompt.continueStep)
        + " correct_step=" + std::to_string(prompt.correctStep)
        + " text_id=" + std::to_string(prompt.textId)
        + " prompt=" + traceQuoted(prompt.text.value_or(std::string()))
        + " answer_count=" + std::to_string(prompt.answers.size())
        + " message_count=" + std::to_string(runtimeState.messages.size()));
}

void setPendingInputPrompt(lua_State *pLuaState, EventRuntimeState &runtimeState,
    EventRuntimeState::PendingInputPrompt prompt)
{
    runtimeState.pendingInputPrompt = std::move(prompt);

    if (LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState))
    {
        ++pExecutionContext->promptCount;
    }
}

int luaAskQuestion(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    ensureMapEventDialogueContext(pLuaState, *pRuntimeState);

    EventRuntimeState::PendingInputPrompt prompt = {};
    prompt.kind = EventRuntimeState::PendingInputPrompt::Kind::InputString;
    prompt.eventId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 1));
    prompt.continueStep = static_cast<uint8_t>(luaL_checkinteger(pLuaState, 2));
    prompt.textId = static_cast<uint32_t>(luaL_optinteger(pLuaState, 3, 0));

    const int argumentCount = lua_gettop(pLuaState);
    int textArgumentIndex = 4;

    if (argumentCount >= 4 && lua_type(pLuaState, 4) == LUA_TNUMBER)
    {
        prompt.correctStep = static_cast<uint8_t>(lua_tointeger(pLuaState, 4));
        textArgumentIndex = 5;

        for (int argumentIndex = 5; argumentIndex <= argumentCount; ++argumentIndex)
        {
            if (lua_type(pLuaState, argumentIndex) == LUA_TNUMBER)
            {
                prompt.answerTextIds.push_back(static_cast<uint32_t>(lua_tointeger(pLuaState, argumentIndex)));
                textArgumentIndex = argumentIndex + 1;
                continue;
            }

            break;
        }
    }

    for (int argumentIndex = textArgumentIndex; argumentIndex <= argumentCount; ++argumentIndex)
    {
        if (lua_type(pLuaState, argumentIndex) == LUA_TTABLE && prompt.text)
        {
            appendLuaStringTable(pLuaState, argumentIndex, prompt.answers);
            continue;
        }

        if (lua_type(pLuaState, argumentIndex) == LUA_TSTRING)
        {
            const char *pText = lua_tostring(pLuaState, argumentIndex);

            if (prompt.text)
            {
                prompt.answers.emplace_back(pText != nullptr ? pText : "");
            }
            else
            {
                prompt.text = localizedEventText(pLuaState, pText != nullptr ? pText : "");
            }
        }
    }

    if (!appendPendingMessageText(pLuaState, *pRuntimeState)
        && !currentLuaHandlerHasAddedMessage(pLuaState, *pRuntimeState)
        && prompt.text
        && !prompt.text->empty())
    {
        pRuntimeState->messages.push_back(*prompt.text);
    }

    tracePendingInputPromptCreated(*pRuntimeState, prompt, "AskQuestion");
    setPendingInputPrompt(pLuaState, *pRuntimeState, std::move(prompt));
    return 0;
}

// AskQuestionWithAnswerSteps (typed answer) and AskChoiceWithAnswerSteps (one dialog button per answer): (event,
// continue step, text, {{Answer=..., Step=...}, ...}).
int pushAnswerStepsPrompt(lua_State *pLuaState, EventRuntimeState::PendingInputPrompt::Kind kind, const char *pName)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    ensureMapEventDialogueContext(pLuaState, *pRuntimeState);

    EventRuntimeState::PendingInputPrompt prompt = {};
    prompt.kind = kind;
    prompt.eventId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 1));
    prompt.continueStep = static_cast<uint8_t>(luaL_checkinteger(pLuaState, 2));
    prompt.text = localizedEventText(pLuaState, luaL_checkstring(pLuaState, 3));

    luaL_checktype(pLuaState, 4, LUA_TTABLE);
    const lua_Integer choiceCount = static_cast<lua_Integer>(lua_rawlen(pLuaState, 4));

    for (lua_Integer choiceIndex = 1; choiceIndex <= choiceCount; ++choiceIndex)
    {
        lua_rawgeti(pLuaState, 4, choiceIndex);

        if (lua_type(pLuaState, -1) == LUA_TTABLE)
        {
            lua_getfield(pLuaState, -1, "Answer");
            const char *pAnswer = lua_tostring(pLuaState, -1);
            std::string answer = pAnswer != nullptr ? pAnswer : "";
            lua_pop(pLuaState, 1);

            if (answer.empty())
            {
                lua_rawgeti(pLuaState, -1, 1);
                pAnswer = lua_tostring(pLuaState, -1);
                answer = pAnswer != nullptr ? pAnswer : "";
                lua_pop(pLuaState, 1);
            }

            lua_getfield(pLuaState, -1, "Step");
            uint8_t step = static_cast<uint8_t>(lua_tointeger(pLuaState, -1));
            lua_pop(pLuaState, 1);

            if (step == 0)
            {
                lua_rawgeti(pLuaState, -1, 2);
                step = static_cast<uint8_t>(lua_tointeger(pLuaState, -1));
                lua_pop(pLuaState, 1);
            }

            prompt.answers.push_back(answer);
            prompt.answerContinueSteps.push_back(step);
        }
        else if (lua_type(pLuaState, -1) == LUA_TSTRING)
        {
            prompt.answers.emplace_back(lua_tostring(pLuaState, -1));
            prompt.answerContinueSteps.push_back(0);
        }

        lua_pop(pLuaState, 1);
    }

    // The fifth argument {Title = "...", Picture = "<texture>"} heads an event's own box (Kore S-4); a box that is a
    // conversation's or a house's keeps its own heading.
    if (lua_type(pLuaState, 5) == LUA_TTABLE && pRuntimeState->pendingDialogueContext
        && pRuntimeState->pendingDialogueContext->kind == DialogueContextKind::MapEvent)
    {
        lua_getfield(pLuaState, 5, "Title");
        const char *pTitle = lua_tostring(pLuaState, -1);
        pRuntimeState->pendingDialogueContext->headingTitle =
            pTitle != nullptr ? localizedEventText(pLuaState, pTitle) : std::string();
        lua_pop(pLuaState, 1);
        lua_getfield(pLuaState, 5, "Picture");
        const char *pPicture = lua_tostring(pLuaState, -1);
        pRuntimeState->pendingDialogueContext->headingPicture =
            pPicture != nullptr ? sanitizeEventString(pPicture) : std::string();
        lua_pop(pLuaState, 1);
    }

    if (!appendPendingMessageText(pLuaState, *pRuntimeState)
        && !currentLuaHandlerHasAddedMessage(pLuaState, *pRuntimeState)
        && prompt.text
        && !prompt.text->empty())
    {
        pRuntimeState->messages.push_back(*prompt.text);
    }

    tracePendingInputPromptCreated(*pRuntimeState, prompt, pName);
    setPendingInputPrompt(pLuaState, *pRuntimeState, std::move(prompt));
    return 0;
}

int luaAskQuestionWithAnswerSteps(lua_State *pLuaState)
{
    return pushAnswerStepsPrompt(
        pLuaState, EventRuntimeState::PendingInputPrompt::Kind::InputString, "AskQuestionWithAnswerSteps");
}

int luaAskChoiceWithAnswerSteps(lua_State *pLuaState)
{
    return pushAnswerStepsPrompt(
        pLuaState, EventRuntimeState::PendingInputPrompt::Kind::Choice, "AskChoiceWithAnswerSteps");
}

int luaPressAnyKey(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    ensureMapEventDialogueContext(pLuaState, *pRuntimeState);

    EventRuntimeState::PendingInputPrompt prompt = {};
    prompt.kind = EventRuntimeState::PendingInputPrompt::Kind::PressAnyKey;
    prompt.eventId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 1));
    prompt.continueStep = static_cast<uint8_t>(luaL_checkinteger(pLuaState, 2));
    appendPendingMessageText(pLuaState, *pRuntimeState);
    setPendingInputPrompt(pLuaState, *pRuntimeState, std::move(prompt));
    return 0;
}

int luaSpecialJump(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr)
    {
        return 0;
    }

    pExecutionContext->pSceneEventContext->specialJump(
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)),
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2)));
    return 0;
}

int luaJump(lua_State *pLuaState)
{
    return luaSpecialJump(pLuaState);
}

// evt.PushParty(x, y, distance): pushes the party `distance` units along the direction (x, y) over a third of a
// second, against the world's collision (the dash of a monster's push and MAW's Knight Charge). A grounded party
// stays grounded, so the push lasts, unlike evt.Jump's horizontal speed, which a grounded party loses after one
// step. MM9's DamageBrush knockbacks use it.
int luaPushParty(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr)
    {
        return 0;
    }

    const float directionX = static_cast<float>(luaL_checknumber(pLuaState, 1));
    const float directionY = static_cast<float>(luaL_checknumber(pLuaState, 2));
    const float distance = static_cast<float>(luaL_checknumber(pLuaState, 3));
    const float length = std::sqrt(directionX * directionX + directionY * directionY);

    if (length <= 0.001f || distance <= 0.0f)
    {
        return 0;
    }

    pExecutionContext->pSceneEventContext->dashParty(directionX / length, directionY / length, distance);
    return 0;
}

int luaIsTotalBountyInRange(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const int32_t totalBounty = pParty != nullptr
        ? pParty->campaign().eventVariableValue(static_cast<uint16_t>(EvtVariable::NumBounties))
        : 0;
    const int32_t minValue = static_cast<int32_t>(luaL_checkinteger(pLuaState, 1));
    const int32_t maxValue = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));
    lua_pushboolean(pLuaState, totalBounty >= minValue && totalBounty <= maxValue);
    return 1;
}

int luaIsNpcInParty(lua_State *pLuaState)
{
    lua_pushboolean(
        pLuaState,
        activePartyHasRosterMember(readableParty(pLuaState), static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1))));
    return 1;
}

int luaCheckMonstersKilled(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || readonlySceneEventContext(pExecutionContext) == nullptr)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    lua_pushboolean(
        pLuaState,
        readonlySceneEventContext(pExecutionContext)->checkMonstersKilled(
            static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)),
            static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2)),
            static_cast<uint32_t>(luaL_checkinteger(pLuaState, 3)),
            luaEventBoolean(pLuaState, 4)));
    return 1;
}

int luaIsHouseOpen(lua_State *pLuaState)
{
    const EventRuntime *pEventRuntime = readableEventRuntime(pLuaState);
    const HouseTable *pHouseTable = pEventRuntime != nullptr ? pEventRuntime->houseTable() : nullptr;
    const HouseEntry *pHouse = pHouseTable != nullptr
        ? pHouseTable->get(static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)))
        : nullptr;

    if (pHouse == nullptr)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const float currentGameMinutes = pSceneEventContext != nullptr
        ? pSceneEventContext->currentGameMinutes()
        : (pRuntimeState != nullptr ? static_cast<float>(currentGameMinutesFromRuntimeState(*pRuntimeState)) : 0.0f);
    lua_pushboolean(pLuaState, isHouseOpenAtGameMinute(*pHouse, currentGameMinutes));
    return 1;
}

int luaNpcText(lua_State *pLuaState)
{
    const uint32_t textId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const char *pFallback = lua_gettop(pLuaState) >= 2 && !lua_isnil(pLuaState, 2)
        ? luaL_checkstring(pLuaState, 2)
        : "";

    const EventRuntime *pEventRuntime = readableEventRuntime(pLuaState);
    const NpcDialogTable *pNpcDialogTable = pEventRuntime != nullptr ? pEventRuntime->npcDialogTable() : nullptr;

    if (pNpcDialogTable != nullptr)
    {
        const std::optional<std::string> text = pNpcDialogTable->getText(textId);

        if (text.has_value())
        {
            lua_pushlstring(pLuaState, text->data(), text->size());
            return 1;
        }
    }

    lua_pushstring(pLuaState, pFallback);
    return 1;
}

// The topic an NPC offers in a slot: the one an event set with SetNPCTopic, else the NPC table's.
int luaGetNpcTopic(lua_State *pLuaState)
{
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t topicSlotIndex = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);

    if (pRuntimeState != nullptr)
    {
        const auto npcIt = pRuntimeState->npcTopicOverrides.find(npcId);

        if (npcIt != pRuntimeState->npcTopicOverrides.end())
        {
            const auto slotIt = npcIt->second.find(topicSlotIndex);

            if (slotIt != npcIt->second.end())
            {
                lua_pushinteger(pLuaState, slotIt->second);
                return 1;
            }
        }
    }

    const EventRuntime *pEventRuntime = readableEventRuntime(pLuaState);
    const NpcDialogTable *pNpcDialogTable = pEventRuntime != nullptr ? pEventRuntime->npcDialogTable() : nullptr;
    const NpcEntry *pNpc = pNpcDialogTable != nullptr ? pNpcDialogTable->getNpc(npcId) : nullptr;
    lua_pushinteger(pLuaState,
        pNpc != nullptr && topicSlotIndex < pNpc->topicIds.size() ? pNpc->topicIds[topicSlotIndex] : 0);
    return 1;
}

int luaSetGuardEnemyGroup(lua_State *pLuaState)
{
    const lua_Integer guard = luaL_checkinteger(pLuaState, 1);
    const lua_Integer enemy = luaL_checkinteger(pLuaState, 2);
    luaL_argcheck(pLuaState, guard > 0 && guard <= 0x7FFF, 1, "guard group must be 1-32767");
    luaL_argcheck(pLuaState, enemy >= 0 && enemy <= std::numeric_limits<int32_t>::max() && enemy != guard,
        2, "expected a different enemy group or zero to clear");

    if (EventRuntimeState *pState = writableRuntimeState(pLuaState))
    {
        const uint32_t key = GameplayActorService::guardEnemyGroupKey(uint32_t(guard));
        if (enemy == 0)
        {
            if (!pState->monsterRelationOverrides.erase(key))
            {
                return 0;
            }
        }
        else
        {
            pState->monsterRelationOverrides[key] = int32_t(enemy);
        }
        LuaExecutionContext *pContext = executionContextFromLua(pLuaState);
        if (auto *pWorld = dynamic_cast<IGameplayWorldRuntime *>(pContext->pSceneEventContext))
        {
            pWorld->refreshRulesetMonsters(uint32_t(guard));
        }
    }
    return 0;
}

int luaSetMonsterRelation(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    // evt.SetMonsterRelation(left, right, relation): each side a monster id or {group = n}, an actor group of the map
    // (GameplayActorService::relationGroupSide).
    const auto side = [pLuaState](int index)
    {
        if (!lua_istable(pLuaState, index))
        {
            return static_cast<uint32_t>(luaL_checkinteger(pLuaState, index));
        }

        lua_getfield(pLuaState, index, "group");
        const lua_Integer group = luaL_checkinteger(pLuaState, -1);
        lua_pop(pLuaState, 1);
        luaL_argcheck(pLuaState, group > 0 && group <= 0x7FFF, index, "group must be 1-32767");
        return GameplayActorService::relationGroupSide(static_cast<uint32_t>(group));
    };
    const uint32_t leftMonsterId = side(1);
    const uint32_t rightMonsterId = side(2);
    const int32_t relation = static_cast<int32_t>(luaL_checkinteger(pLuaState, 3));
    pRuntimeState->monsterRelationOverrides[
        EventRuntime::monsterRelationOverrideKey(leftMonsterId, rightMonsterId)] = relation;
    return 0;
}

int luaAdd(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const EventRuntime::VariableRef variable =
        EventRuntime::decodeVariable(static_cast<uint64_t>(luaL_checkinteger(pLuaState, 1)));
    const int32_t value = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));
    const std::vector<size_t> targetMemberIndices = selectedTargetMemberIndices(pLuaState);
    noteHandlerWrite(pLuaState, variable, value, HandlerWrite::Add, targetMemberIndices);
    EventRuntime::addVariableValue(
        *pRuntimeState,
        variable,
        value,
        writableParty(pLuaState),
        targetMemberIndices,
        readonlySceneEventContext(pExecutionContext));
    return 0;
}

int luaSubtract(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const EventRuntime::VariableRef variable =
        EventRuntime::decodeVariable(static_cast<uint64_t>(luaL_checkinteger(pLuaState, 1)));
    noteHandlerWrite(
        pLuaState, variable, static_cast<int32_t>(luaL_checkinteger(pLuaState, 2)), HandlerWrite::Subtract, {});
    EventRuntime::subtractVariableValue(
        *pRuntimeState,
        variable,
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 2)),
        writableParty(pLuaState),
        variable.kind == EventRuntime::VariableKind::Inventory
            ? inventorySubtractTargetMemberIndices(pLuaState)
            : selectedTargetMemberIndices(pLuaState));
    return 0;
}

int luaSet(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const EventRuntime::VariableRef variable =
        EventRuntime::decodeVariable(static_cast<uint64_t>(luaL_checkinteger(pLuaState, 1)));
    const int32_t value = static_cast<int32_t>(luaL_checkinteger(pLuaState, 2));
    const std::vector<size_t> targetMemberIndices =
        selectedTargetMemberIndices(pLuaState, variable.kind == EventRuntime::VariableKind::Inventory);
    noteHandlerWrite(pLuaState, variable, value, HandlerWrite::Set, targetMemberIndices);
    EventRuntime::setVariableValue(
        *pRuntimeState,
        variable,
        value,
        writableParty(pLuaState),
        targetMemberIndices,
        readonlySceneEventContext(pExecutionContext));
    return 0;
}

int luaSummonMonsters(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr)
    {
        return 0;
    }

    pExecutionContext->pSceneEventContext->summonMonsters(
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1)),
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2)),
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 3)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 4)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 5)),
        static_cast<int32_t>(luaL_checkinteger(pLuaState, 6)),
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 7)),
        static_cast<uint32_t>(luaL_checkinteger(pLuaState, 8)));
    return 0;
}

// A Lua value as a YAML node, for the scene's own parsers: a table with items 1..n a sequence, any other table a map
// (its string or integer keys), numbers, strings and booleans scalars. False, with error, for anything else.
bool luaValueToYaml(lua_State *pLuaState, int index, int depth, YAML::Node &node, std::string &error)
{
    index = lua_absindex(pLuaState, index);

    switch (lua_type(pLuaState, index))
    {
        case LUA_TBOOLEAN:
            node = YAML::Node(lua_toboolean(pLuaState, index) != 0);
            return true;
        case LUA_TNUMBER:
            node = lua_isinteger(pLuaState, index) ? YAML::Node(int64_t(lua_tointeger(pLuaState, index)))
                                                   : YAML::Node(double(lua_tonumber(pLuaState, index)));
            return true;
        case LUA_TSTRING:
            node = YAML::Node(std::string(lua_tostring(pLuaState, index)));
            return true;
        case LUA_TTABLE:
            break;
        default:
            error = "a value that is not a table, number, string or boolean";
            return false;
    }

    if (depth > 8)
    {
        error = "tables nested too deep";
        return false;
    }

    const lua_Integer length = lua_Integer(lua_rawlen(pLuaState, index));

    if (length > 0)
    {
        node = YAML::Node(YAML::NodeType::Sequence);

        for (lua_Integer item = 1; item <= length; ++item)
        {
            lua_rawgeti(pLuaState, index, item);
            YAML::Node child;
            const bool ok = luaValueToYaml(pLuaState, -1, depth + 1, child, error);
            lua_pop(pLuaState, 1);

            if (!ok)
            {
                return false;
            }

            node.push_back(child);
        }

        return true;
    }

    node = YAML::Node(YAML::NodeType::Map);
    lua_pushnil(pLuaState);

    while (lua_next(pLuaState, index) != 0)
    {
        std::string key;

        if (lua_type(pLuaState, -2) == LUA_TSTRING)
        {
            key = lua_tostring(pLuaState, -2);
        }
        else if (lua_isinteger(pLuaState, -2))
        {
            key = std::to_string(lua_tointeger(pLuaState, -2));
        }
        else
        {
            lua_pop(pLuaState, 2);
            error = "a table key that is not a string or an integer";
            return false;
        }

        YAML::Node child;

        if (!luaValueToYaml(pLuaState, -1, depth + 1, child, error))
        {
            lua_pop(pLuaState, 2);
            return false;
        }

        node[key] = child;
        lua_pop(pLuaState, 1);
    }

    return true;
}

// evt.SummonMonstersById{monster, x, y, z, count = n | {min, max}, tiers = {A, B, C}, radius, group, name,
// hpScale, levelBonus, boss, speed, item, hostile, peaceful, loot, transient, seed, yawDegrees, nearActor,
// patrol = {{x,y,z}, ...}, mm9 = {...}, effect, effectScale}: MAW's pseudoSpawnpoint. nearActor replaces x, y,
// z and radius with a checked spot beside a map actor. transient = true excludes scripted indoor summons
// from the original dungeon population even on first fill. hostile = false keeps the row's hostility, as a placed
// monster's (an aggressive row attacks on sight). peaceful = true suppresses hostility until provoked.
// patrol and mm9 are a scene actor's patrol and mm9_ai (its wander path, script and ScriptParams,
// such as script_params = "1" for a Greater Demon's spawn-in),
// given to every monster. effect is a world effect played where each monster stands as it appears (MM9's
// DoClientFX on a spawned creature: an Imp gate's blue fire). Returns the count placed and their actor indices.
int luaSummonMonstersById(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    luaL_checktype(pLuaState, 1, LUA_TTABLE);

    if (pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr)
    {
        lua_pushinteger(pLuaState, 0);
        lua_newtable(pLuaState);
        return 2;
    }

    GameplayMonsterSpawnRequest request;
    request.monsterId = int16_t(luaIntegerField(pLuaState, 1, "monster", 0));
    // x, y, z: any number (a summon at an actor's place passes evt.GetMapActorPosition's unrounded position)
    request.x = luaNumberField(pLuaState, 1, "x", 0.0f);
    request.y = luaNumberField(pLuaState, 1, "y", 0.0f);
    request.z = luaNumberField(pLuaState, 1, "z", 0.0f);
    request.radius = float(luaIntegerField(pLuaState, 1, "radius", 256));
    lua_getfield(pLuaState, 1, "nearActor");
    if (!lua_isnil(pLuaState, -1))
    {
        const lua_Integer index = luaL_checkinteger(pLuaState, -1);
        luaL_argcheck(pLuaState, index >= 0, 1, "nearActor must be a nonnegative map actor index");
        request.nearActor = size_t(index);
    }
    lua_pop(pLuaState, 1);
    request.group = luaUnsignedField(pLuaState, 1, "group", 0);
    request.uniqueNameIndex = luaIntegerField(pLuaState, 1, "name", 0);
    request.levelBonus = luaIntegerField(pLuaState, 1, "levelBonus", 0);
    request.boss = luaBooleanField(pLuaState, 1, "boss", false);
    request.hostile = luaBooleanField(pLuaState, 1, "hostile", true);
    // peaceful: no hostility until provoked, whatever the row's (hostile = false keeps the row's, as a placed monster).
    request.peaceful = luaBooleanField(pLuaState, 1, "peaceful", false);
    request.transient = luaBooleanField(pLuaState, 1, "transient", false);
    request.hostile = request.hostile && !request.peaceful;
    request.dropsLoot = luaBooleanField(pLuaState, 1, "loot", true);
    request.carriedItemId = luaUnsignedField(pLuaState, 1, "item", 0);
    request.seed = uint64_t(luaIntegerField(pLuaState, 1, "seed", 0));

    if (const int32_t speed = luaIntegerField(pLuaState, 1, "speed", -1); speed >= 0)
    {
        request.moveSpeed = uint16_t(speed);
    }

    // yawDegrees: every monster's facing (counter-clockwise from +x, as map facings run); left out: the world's default.
    lua_getfield(pLuaState, 1, "yawDegrees");

    if (!lua_isnil(pLuaState, -1))
    {
        constexpr double RadiansPerDegree = 3.14159265358979323846 / 180.0;
        request.yawRadians = float(luaL_checknumber(pLuaState, -1) * RadiansPerDegree);
    }

    lua_pop(pLuaState, 1);

    lua_getfield(pLuaState, 1, "hpScale");
    request.healthMultiplier = lua_isnil(pLuaState, -1) ? 1.0f : float(luaL_checknumber(pLuaState, -1));
    lua_pop(pLuaState, 1);

    // A scene actor's patrol: {{x, y, z}, ...}.
    lua_getfield(pLuaState, 1, "patrol");

    if (!lua_isnil(pLuaState, -1))
    {
        luaL_checktype(pLuaState, -1, LUA_TTABLE);
        const lua_Integer pointCount = lua_Integer(lua_rawlen(pLuaState, -1));

        for (lua_Integer pointIndex = 1; pointIndex <= pointCount; ++pointIndex)
        {
            lua_rawgeti(pLuaState, -1, pointIndex);

            if (!lua_istable(pLuaState, -1) || lua_rawlen(pLuaState, -1) != 3)
            {
                return luaL_error(pLuaState, "evt.SummonMonstersById patrol: a list of {x, y, z} waypoints");
            }

            std::array<int32_t, 3> point = {};

            for (int axis = 0; axis < 3; ++axis)
            {
                lua_rawgeti(pLuaState, -1, axis + 1);
                point[size_t(axis)] = int32_t(std::lround(luaL_checknumber(pLuaState, -1)));
                lua_pop(pLuaState, 1);
            }

            request.patrolPoints.push_back(point);
            lua_pop(pLuaState, 1);
        }
    }

    lua_pop(pLuaState, 1);

    // A scene actor's mm9_ai, read by the scene's own parser.
    lua_getfield(pLuaState, 1, "mm9");

    if (!lua_isnil(pLuaState, -1))
    {
        YAML::Node node;
        Mm9AiPlacementRecord record;
        std::string error;

        if (!luaValueToYaml(pLuaState, -1, 0, node, error) || !parseMm9AiPlacementNode(node, record, error))
        {
            return luaL_error(pLuaState, "evt.SummonMonstersById mm9: %s", error.c_str());
        }

        request.mm9Ai = std::move(record);
    }

    lua_pop(pLuaState, 1);

    lua_getfield(pLuaState, 1, "tiers");

    if (lua_istable(pLuaState, -1))
    {
        for (int tier = 0; tier < 3; ++tier)
        {
            lua_rawgeti(pLuaState, -1, tier + 1);
            request.tierWeights[size_t(tier)] = lua_isnil(pLuaState, -1) ? 0 : int(luaL_checkinteger(pLuaState, -1));
            lua_pop(pLuaState, 1);
        }
    }

    lua_pop(pLuaState, 1);
    lua_getfield(pLuaState, 1, "count");

    if (lua_istable(pLuaState, -1))
    {
        lua_rawgeti(pLuaState, -1, 1);
        const int minimum = int(luaL_checkinteger(pLuaState, -1));
        lua_pop(pLuaState, 1);
        lua_rawgeti(pLuaState, -1, 2);
        const int maximum = int(luaL_checkinteger(pLuaState, -1));
        lua_pop(pLuaState, 1);
        std::mt19937_64 rng = gameplaySpawnRng(request);
        request.count = uint32_t(std::uniform_int_distribution<int>(minimum, std::max(minimum, maximum))(rng));
    }
    else
    {
        request.count =
            lua_isnil(pLuaState, -1) ? 1 : uint32_t(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, -1)));
    }

    lua_pop(pLuaState, 1);
    const std::string effectId = sanitizeEventString(luaStringField(pLuaState, 1, "effect", ""));
    lua_getfield(pLuaState, 1, "effectScale");
    const float effectScale = lua_isnil(pLuaState, -1) ? 1.0f : float(luaL_checknumber(pLuaState, -1));
    lua_pop(pLuaState, 1);
    const std::vector<size_t> spawned = pExecutionContext->pSceneEventContext->spawnMonsters(request);
    EventRuntimeState *pRuntimeState = effectId.empty() ? nullptr : writableRuntimeState(pLuaState);

    if (pRuntimeState != nullptr)
    {
        for (const size_t actorIndex : spawned)
        {
            EventRuntimeState::WorldEffectRequest effect;
            effect.id = effectId;
            effect.scale = effectScale;

            if (pExecutionContext->pSceneEventContext->mapActorPosition(
                    actorIndex, effect.position[0], effect.position[1], effect.position[2]))
            {
                pRuntimeState->worldEffectRequests.push_back(std::move(effect));
            }
        }
    }

    lua_pushinteger(pLuaState, lua_Integer(spawned.size()));
    // The spawned monsters' map actor indices, for the script to follow them (a kill hook, evt.MoveActorTo).
    lua_createtable(pLuaState, int(spawned.size()), 0);

    for (size_t index = 0; index < spawned.size(); ++index)
    {
        lua_pushinteger(pLuaState, lua_Integer(spawned[index]));
        lua_rawseti(pLuaState, -2, lua_Integer(index + 1));
    }

    return 2;
}

int luaChangeEvent(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState->activeDecorationContext)
    {
        EventRuntimeState::ActiveDecorationContext &context = *pRuntimeState->activeDecorationContext;
        const uint16_t targetEventId = static_cast<uint16_t>(luaL_checkinteger(pLuaState, 1));
        uint8_t newState = 0;

        if (targetEventId == 0)
        {
            newState = context.hideWhenCleared ? context.eventCount : 0;
        }
        else if (targetEventId >= context.baseEventId)
        {
            const uint16_t delta = targetEventId - context.baseEventId;
            newState = delta > std::numeric_limits<uint8_t>::max()
                ? std::numeric_limits<uint8_t>::max()
                : static_cast<uint8_t>(delta);
        }

        pRuntimeState->decorVars[context.decorVarIndex] = newState;
        context.currentEventId = targetEventId;
    }

    return 0;
}

// evt.RulesetInfo(): {id, difficulty, bolsterLevel, dimensionRun, challengeMode} of the party's rules on this continent
// and map, and soloRun (Party::soloRun(); false with no party).
int luaRulesetInfo(lua_State *pLuaState)
{
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const Party *pParty = readableParty(pLuaState);
    const RulesetScriptInfo info = gameRulesFor(pParty).monsters.scriptInfo(
        pRuntimeState != nullptr ? pRuntimeState->activeHistoryContinentId : 0);
    lua_createtable(pLuaState, 0, 7);
    lua_pushnumber(pLuaState, pParty != nullptr ? pParty->doomfall().encounterFactor() : 1.0);
    lua_setfield(pLuaState, -2, "encounterDensity");
    lua_pushstring(pLuaState, info.rulesetId.c_str());
    lua_setfield(pLuaState, -2, "id");
    lua_pushinteger(pLuaState, info.difficulty);
    lua_setfield(pLuaState, -2, "difficulty");
    lua_pushinteger(pLuaState, info.bolsterLevel);
    lua_setfield(pLuaState, -2, "bolsterLevel");
    lua_pushboolean(pLuaState, info.dimensionRun);
    lua_setfield(pLuaState, -2, "dimensionRun");
    lua_pushstring(pLuaState, info.challengeMode.c_str());
    lua_setfield(pLuaState, -2, "challengeMode");
    lua_pushboolean(pLuaState, pParty != nullptr && pParty->soloRun());
    lua_setfield(pLuaState, -2, "soloRun");
    return 1;
}

// evt.QuestGold(base): a quest reward of `base` gold as the party's rules pay it: with the bonus the game adds by
// itself to a picked topic that pays both gold and experience (payQuestGoldBonus).
int luaQuestGold(lua_State *pLuaState)
{
    constexpr lua_Integer MaxBase = 10000000;
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const Party *pParty = readableParty(pLuaState);
    const lua_Integer base = luaL_checkinteger(pLuaState, 1);
    luaL_argcheck(pLuaState, base >= 0 && base <= MaxBase, 1, "gold from 0 to 10000000");
    lua_pushinteger(pLuaState, base + gameRulesFor(pParty).experience.questGoldBonus(
        int(base), pRuntimeState != nullptr ? pRuntimeState->activeHistoryContinentId : 0));
    return 1;
}

// evt.ArenaMonster(wave): the monster family the rules' Endless Arena brings in this wave, or 0.
int luaArenaMonster(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const IGameplayWorldRuntime *pWorld =
        dynamic_cast<const IGameplayWorldRuntime *>(readonlySceneEventContext(pExecutionContext));
    const MonsterTable *pMonsterTable = pWorld != nullptr ? pWorld->monsterTable() : nullptr;
    lua_pushinteger(pLuaState, pMonsterTable != nullptr
            ? gameRulesFor(readableParty(pLuaState)).monsters.arenaWaveMonster(
                int(luaL_checkinteger(pLuaState, 1)), *pMonsterTable)
            : 0);
    return 1;
}

// evt.RulesTopic(topic): what the NPC says for a topic the party's rules run (MAW's Dimensional Maps), or nil; then
// the further rules topic the NPC offers after it, and the rules topic that carries the answer out once the party
// typed "yes" (each nil when there is none).
int luaRulesTopic(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const IGameplayWorldRuntime *pWorld =
        dynamic_cast<const IGameplayWorldRuntime *>(readonlySceneEventContext(executionContextFromLua(pLuaState)));
    const std::optional<RulesTopicReply> reply = pParty != nullptr
        ? gameRulesFor(pParty).monsters.rulesTopic(luaL_checkstring(pLuaState, 1), *pParty, pWorld)
        : std::nullopt;

    if (!reply)
    {
        lua_pushnil(pLuaState);
        return 1;
    }

    const auto pushTopic = [&](const std::string &topic)
    {
        if (topic.empty())
        {
            lua_pushnil(pLuaState);
        }
        else
        {
            lua_pushstring(pLuaState, topic.c_str());
        }
    };

    lua_pushstring(pLuaState, reply->text.c_str());
    pushTopic(reply->offeredTopic);
    pushTopic(reply->confirmTopic);
    return 3;
}

// evt.SetUnscaledExperience(on): AddValue(Experience) gives exact amounts until switched off.
int luaSetUnscaledExperience(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    pRuntimeState->unscaledExperience = luaEventBoolean(pLuaState, 1);
    return 0;
}

int luaStatusText(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const char *pText = luaL_checkstring(pLuaState, 1);
    // evt.StatusText(text, seconds): seconds is optional; without it the text stays the default 2 seconds.
    float seconds = 0.0f;

    if (!lua_isnoneornil(pLuaState, 2))
    {
        const double requested = luaL_checknumber(pLuaState, 2);
        // fmax picks the minimum for a NaN.
        seconds = static_cast<float>(
            std::fmin(std::fmax(requested, MinStatusMessageSeconds), MaxStatusMessageSeconds));
    }

    // Other code adds status messages without seconds: line the seconds up with the message this one gets.
    pRuntimeState->statusMessageSeconds.resize(pRuntimeState->statusMessages.size(), 0.0f);
    pRuntimeState->statusMessageSeconds.push_back(seconds);
    pRuntimeState->statusMessages.push_back(localizedEventText(pLuaState, pText));
    return 0;
}

int luaOpenChest(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t chestId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    pRuntimeState->openedChestIds.push_back(chestId);
    pRuntimeState->openedChestRequests.push_back(
        EventRuntimeState::OpenedChestRequest{
            .chestId = chestId,
            .openedByTelekinesis = pRuntimeState->activeEventOpenedByTelekinesis,
            .decorationKey = pRuntimeState->activeEventDecorationKey,
        });

    // The world still opens the chest after the event (a trap goes off, a refusal is shown), but a chest that stays
    // shut ends the event here, as in the original: a quest chest that sets its one-time bit after OpenChest
    // (7d20's Heart of the Wood) must open again on the next click.
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext != nullptr
        && pExecutionContext->pSceneEventContext != nullptr
        && !pExecutionContext->pSceneEventContext->scriptedChestOpens(chestId))
    {
        pExecutionContext->handlerEndedByScript = true;
        pExecutionContext->handlerEndError = "chest " + std::to_string(chestId) + " stays shut";
        return luaL_error(pLuaState, "%s", pExecutionContext->handlerEndError.c_str());
    }

    return 0;
}

int luaSearchLootProp(lua_State *pLuaState)
{
    const char *pSourceId = luaL_checkstring(pLuaState, 1);
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const bool handled = pExecutionContext != nullptr
        && pExecutionContext->pSceneEventContext != nullptr
        && pExecutionContext->pSceneEventContext->searchLootProp(pSourceId != nullptr ? pSourceId : "");
    lua_pushboolean(pLuaState, handled ? 1 : 0);
    return 1;
}

int luaSpawnLootContainer(lua_State *pLuaState)
{
    const char *pSourceId = luaL_checkstring(pLuaState, 1);
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const bool handled = pExecutionContext != nullptr
        && pExecutionContext->pSceneEventContext != nullptr
        && pExecutionContext->pSceneEventContext->spawnLootContainer(pSourceId != nullptr ? pSourceId : "");
    lua_pushboolean(pLuaState, handled ? 1 : 0);
    return 1;
}

int luaConsumeWorldItem(lua_State *pLuaState)
{
    const char *pSourceId = luaL_checkstring(pLuaState, 1);
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const bool handled = pExecutionContext != nullptr
        && pExecutionContext->pSceneEventContext != nullptr
        && pExecutionContext->pSceneEventContext->consumeWorldItem(pSourceId != nullptr ? pSourceId : "");
    lua_pushboolean(pLuaState, handled ? 1 : 0);
    return 1;
}

int luaSetPersistentItemMechanismState(lua_State *pLuaState)
{
    const char *pSourceId = luaL_checkstring(pLuaState, 1);
    const bool visible = luaEventBoolean(pLuaState, 2);
    const bool solid = luaEventBoolean(pLuaState, 3);
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const bool handled = pExecutionContext != nullptr
        && pExecutionContext->pSceneEventContext != nullptr
        && pExecutionContext->pSceneEventContext->setPersistentItemMechanismState(
            pSourceId != nullptr ? pSourceId : "",
            visible,
            solid);
    lua_pushboolean(pLuaState, handled ? 1 : 0);
    return 1;
}

int luaSetPersistentItemMechanismVariant(lua_State *pLuaState)
{
    const char *pSourceId = luaL_checkstring(pLuaState, 1);
    const uint32_t variantIndex = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const bool handled = pExecutionContext != nullptr
        && pExecutionContext->pSceneEventContext != nullptr
        && pExecutionContext->pSceneEventContext->setPersistentItemMechanismVariant(
            pSourceId != nullptr ? pSourceId : "",
            variantIndex);
    lua_pushboolean(pLuaState, handled ? 1 : 0);
    return 1;
}

int luaApplyPartyPrimaryStatBuff(lua_State *pLuaState)
{
    Party *pParty = writableParty(pLuaState);
    const uint32_t statIndex = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const int power = static_cast<int>(luaL_checkinteger(pLuaState, 2));
    const float durationSeconds = static_cast<float>(luaL_checknumber(pLuaState, 3));
    if (pParty != nullptr)
    {
        pParty->applyTemporaryPrimaryStatBonus(statIndex, power, durationSeconds);

        if (EventRuntimeState::HandlerGifts *pGifts = sharedHandlerGifts(pLuaState))
        {
            pGifts->statBuffs.push_back({statIndex, power, durationSeconds});
        }
    }
    return 0;
}

// evt.AddStatUntilRest("Might", 40): adds amount (may be negative) to the temporary event bonus of a primary stat
// (Might, Intellect, Personality, Endurance, Speed, Accuracy or Luck) of the members evt.ForPlayer selected, kept in
// [-255, 255] and cleared at rest. The MightBonus-style variables clamp at 0 (MM6 scripts rely on it); this does not.
int luaAddStatUntilRest(lua_State *pLuaState)
{
    static constexpr std::array<std::pair<const char *, int CharacterStatBonuses::*>, 7> Stats = {{
        {"Might", &CharacterStatBonuses::might}, {"Intellect", &CharacterStatBonuses::intellect},
        {"Personality", &CharacterStatBonuses::personality}, {"Endurance", &CharacterStatBonuses::endurance},
        {"Speed", &CharacterStatBonuses::speed}, {"Accuracy", &CharacterStatBonuses::accuracy},
        {"Luck", &CharacterStatBonuses::luck},
    }};
    const std::string name = luaL_checkstring(pLuaState, 1);
    const int amount = static_cast<int>(luaL_checkinteger(pLuaState, 2));
    const auto found = std::find_if(Stats.begin(), Stats.end(),
        [&name](const std::pair<const char *, int CharacterStatBonuses::*> &entry) { return name == entry.first; });

    if (found == Stats.end())
    {
        return luaL_error(pLuaState, "AddStatUntilRest: unknown stat '%s'", name.c_str());
    }

    Party *pParty = writableParty(pLuaState);

    if (pParty == nullptr)
    {
        return 0;
    }

    for (size_t memberIndex : selectedTargetMemberIndices(pLuaState))
    {
        if (Character *pMember = pParty->member(memberIndex))
        {
            int &bonus = pMember->temporaryEventBonuses.*(found->second);
            bonus = std::clamp(bonus + amount, -255, 255);
        }
    }

    pParty->rebuildMagicalBonusesFromBuffs();
    return 0;
}

// A party buff by its name (PartyBuffId's names: Fly, Levitate, WaterWalk, FeatherFall, ..., LavaWalk).
std::optional<PartyBuffId> partyBuffByName(const std::string &name)
{
    static constexpr std::array<std::pair<const char *, PartyBuffId>, PartyBuffCount> Names = {{
        {"TorchLight", PartyBuffId::TorchLight}, {"WizardEye", PartyBuffId::WizardEye},
        {"FeatherFall", PartyBuffId::FeatherFall}, {"DetectLife", PartyBuffId::DetectLife},
        {"WaterWalk", PartyBuffId::WaterWalk}, {"Fly", PartyBuffId::Fly},
        {"Invisibility", PartyBuffId::Invisibility}, {"Stoneskin", PartyBuffId::Stoneskin},
        {"DayOfGods", PartyBuffId::DayOfGods}, {"ProtectionFromMagic", PartyBuffId::ProtectionFromMagic},
        {"FireResistance", PartyBuffId::FireResistance}, {"WaterResistance", PartyBuffId::WaterResistance},
        {"AirResistance", PartyBuffId::AirResistance}, {"EarthResistance", PartyBuffId::EarthResistance},
        {"MindResistance", PartyBuffId::MindResistance}, {"BodyResistance", PartyBuffId::BodyResistance},
        {"Shield", PartyBuffId::Shield}, {"Heroism", PartyBuffId::Heroism}, {"Haste", PartyBuffId::Haste},
        {"Immolation", PartyBuffId::Immolation}, {"Glamour", PartyBuffId::Glamour},
        {"Levitate", PartyBuffId::Levitate}, {"FleetFoot", PartyBuffId::FleetFoot},
        {"LavaWalk", PartyBuffId::LavaWalk},
        {"GuardianAngel", PartyBuffId::GuardianAngel},
    }};
    const auto found = std::find_if(Names.begin(), Names.end(),
        [&name](const std::pair<const char *, PartyBuffId> &entry) { return name == entry.first; });
    return found != Names.end() ? std::optional<PartyBuffId>(found->second) : std::nullopt;
}

// evt.ApplyPartyBuff("LavaWalk", seconds): gives the party a buff by its name for that many game seconds (no spell, no
// caster; a longer one already on is kept). Hesper's Ember Skin font gives LavaWalk with it.
int luaApplyPartyBuff(lua_State *pLuaState)
{
    const std::string name = luaL_checkstring(pLuaState, 1);
    const std::optional<PartyBuffId> buff = partyBuffByName(name);

    if (!buff)
    {
        return luaL_error(pLuaState, "ApplyPartyBuff: unknown party buff '%s'", name.c_str());
    }

    const float seconds = float(std::max<lua_Number>(0, luaL_checknumber(pLuaState, 2)));

    if (Party *pParty = writableParty(pLuaState))
    {
        pParty->applyPartyBuff(*buff, seconds, 0, 0, 0, SkillMastery::None, 0);
    }

    return 0;
}

// evt.CreditImplantKills(kills): more kills for the party's fitted implants (DECISIONS H-83: Hesper's bosses and uniques
// count 10, the engine having counted 1); shows a line for each implant that evolves. Nothing without implants.
int luaCreditImplantKills(lua_State *pLuaState)
{
    const lua_Integer kills = luaL_checkinteger(pLuaState, 1);
    Party *pParty = writableParty(pLuaState);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pParty != nullptr && kills > 0)
    {
        for (std::string &line : pParty->creditImplantKills(uint32_t(kills)))
        {
            if (pRuntimeState != nullptr)
            {
                pRuntimeState->statusMessages.push_back(std::move(line));
            }
        }
    }

    return 0;
}

// evt.ImplantKills(member, socket): the kills of the implant in a member's socket ("cranial" ... "neural") and its
// stage (1-3); 0, 0 for an empty socket. Read only.
int luaImplantKills(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);
    const std::optional<size_t> memberIndex = luaMemberIndexArgument(pLuaState, 1);
    const std::optional<ImplantSocket> socket = parseImplantSocket(luaL_checkstring(pLuaState, 2));
    const Character *pMember = pParty != nullptr && memberIndex ? pParty->member(*memberIndex) : nullptr;
    const InventoryItem *pImplant =
        pMember != nullptr && socket && pMember->implants[size_t(*socket)].objectDescriptionId != 0
        ? &pMember->implants[size_t(*socket)]
        : nullptr;
    lua_pushinteger(pLuaState, pImplant != nullptr ? lua_Integer(pImplant->implantKills) : 0);
    lua_pushinteger(pLuaState, pImplant != nullptr ? lua_Integer(pParty->implantStage(*pImplant)) : 0);
    return 2;
}

// evt.HasPartyBuff("LavaWalk"): whether the party buff of that name is on.
int luaHasPartyBuff(lua_State *pLuaState)
{
    const std::string name = luaL_checkstring(pLuaState, 1);
    const std::optional<PartyBuffId> buff = partyBuffByName(name);

    if (!buff)
    {
        return luaL_error(pLuaState, "HasPartyBuff: unknown party buff '%s'", name.c_str());
    }

    const Party *pParty = readableParty(pLuaState);
    lua_pushboolean(pLuaState, pParty != nullptr && pParty->hasPartyBuff(*buff) ? 1 : 0);
    return 1;
}

// evt.RemovePartyBuff("Fly"): ends a party buff by its name (partyBuffByName). Returns whether it was on. D-36's bat
// storm beats a flying party out of the sky with it.
int luaRemovePartyBuff(lua_State *pLuaState)
{
    const std::string name = luaL_checkstring(pLuaState, 1);
    const std::optional<PartyBuffId> buff = partyBuffByName(name);

    if (!buff)
    {
        return luaL_error(pLuaState, "RemovePartyBuff: unknown party buff '%s'", name.c_str());
    }

    Party *pParty = writableParty(pLuaState);
    const bool wasOn = pParty != nullptr && pParty->hasPartyBuff(*buff);

    if (wasOn)
    {
        pParty->clearPartyBuff(*buff);
    }

    lua_pushboolean(pLuaState, wasOn ? 1 : 0);
    return 1;
}

int luaGiveItem(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    Party *pParty = writableParty(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    int argumentCount = lua_gettop(pLuaState);
    // A trailing options table: {identified = true} grants the item identified; {enchant = true} with a level and an
    // id rolls the fixed item's loot enchantment at that treasure level, as a random item of the level is enchanted.
    std::optional<bool> identified;
    bool enchant = false;

    if (argumentCount > 0 && lua_istable(pLuaState, argumentCount))
    {
        lua_getfield(pLuaState, argumentCount, "identified");

        if (!lua_isnil(pLuaState, -1))
        {
            identified = luaEventBoolean(pLuaState, -1);
        }

        lua_pop(pLuaState, 1);
        lua_getfield(pLuaState, argumentCount, "enchant");
        enchant = !lua_isnil(pLuaState, -1) && luaEventBoolean(pLuaState, -1);
        lua_pop(pLuaState, 1);
        --argumentCount;
    }

    if (argumentCount <= 0)
    {
        return 0;
    }

    std::optional<InventoryItem> item;

    if (argumentCount == 1)
    {
        const uint32_t itemId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
        item = createGrantedEventItem(*pRuntimeState, pParty, 1, 0, itemId);
    }
    else
    {
        const uint32_t treasureLevel = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
        const uint32_t treasureType = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
        const uint32_t itemId =
            argumentCount >= 3 ? static_cast<uint32_t>(luaL_checkinteger(pLuaState, 3)) : 0;
        item = createGrantedEventItem(*pRuntimeState, pParty, treasureLevel, treasureType, itemId, enchant);
    }

    if (item)
    {
        if (identified)
        {
            item->identified = *identified;
        }

        pRuntimeState->grantedItems.push_back(*item);
    }

    return 0;
}

// A content mod's hand-in as its generated script passes it (game/content/ContentModHandIns.cpp).
struct ContentHandInRequest
{
    std::vector<uint32_t> requiresQBits;
    std::vector<uint32_t> forbidsQBits;
    uint32_t consumeItem = 0;
    uint32_t consumeCount = 1;
    uint32_t rewardItem = 0;
    int32_t rewardGold = 0;
    int32_t rewardExperience = 0;
    std::vector<uint32_t> setQBits;
    std::vector<uint32_t> clearQBits;
    // The roster adventurer who joins; 0 none.
    uint32_t recruit = 0;
};

ContentHandInRequest readContentHandIn(lua_State *pLuaState, int index)
{
    luaL_checktype(pLuaState, index, LUA_TTABLE);
    ContentHandInRequest request;
    const auto integer = [pLuaState, index](const char *pName)
    {
        lua_getfield(pLuaState, index, pName);
        const lua_Integer value = lua_isnil(pLuaState, -1) ? 0 : luaL_checkinteger(pLuaState, -1);
        lua_pop(pLuaState, 1);
        return value;
    };
    const auto numbers = [pLuaState, index](const char *pName)
    {
        std::vector<uint32_t> values;
        lua_getfield(pLuaState, index, pName);

        if (lua_istable(pLuaState, -1))
        {
            const lua_Integer count = static_cast<lua_Integer>(lua_rawlen(pLuaState, -1));

            for (lua_Integer position = 1; position <= count; ++position)
            {
                lua_rawgeti(pLuaState, -1, position);
                values.push_back(static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, -1))));
                lua_pop(pLuaState, 1);
            }
        }

        lua_pop(pLuaState, 1);
        return values;
    };
    request.requiresQBits = numbers("requires");
    request.forbidsQBits = numbers("forbids");
    request.consumeItem = static_cast<uint32_t>(std::max<lua_Integer>(0, integer("consume")));
    request.consumeCount = static_cast<uint32_t>(std::max<lua_Integer>(1, integer("count")));
    request.rewardItem = static_cast<uint32_t>(std::max<lua_Integer>(0, integer("item")));
    request.rewardGold = static_cast<int32_t>(std::max<lua_Integer>(0, integer("gold")));
    request.rewardExperience = static_cast<int32_t>(std::max<lua_Integer>(0, integer("experience")));
    request.setQBits = numbers("set");
    request.clearQBits = numbers("clear");
    request.recruit = static_cast<uint32_t>(std::max<lua_Integer>(0, integer("recruit")));
    return request;
}

// Why the hand-in cannot be made now, as a stable reason, or empty: the QBits first, then (with `includeItems`) the
// item it takes, counted where Party::planItemTake takes it from (the cursor, bags, pouches once, equipment; never
// items that wait for room or an event still gives), so the check and the removal cannot disagree. Reward room is not
// asked: an event's item waits for room (Party::waitingGivenItems).
std::string contentHandInBlocker(
    const EventRuntimeState &runtimeState,
    const Party *pParty,
    const ContentHandInRequest &request,
    bool includeItems)
{
    if (pParty == nullptr)
    {
        return "no_party";
    }

    const auto isSet = [&runtimeState, pParty](uint32_t qbit)
    {
        const uint64_t selector = (static_cast<uint64_t>(qbit) << 16) | static_cast<uint64_t>(EvtVariable::QBits);
        return EventRuntime::getVariableValue(runtimeState, EventRuntime::decodeVariable(selector), pParty) != 0;
    };

    if (std::any_of(request.forbidsQBits.begin(), request.forbidsQBits.end(), isSet))
    {
        return "already_completed";
    }

    // An adventurer joins once: not while with the party or waiting at the Adventurer's Inn.
    if (request.recruit != 0 && pParty->hasRosterMember(request.recruit))
    {
        return "already_recruited";
    }

    if (!std::all_of(request.requiresQBits.begin(), request.requiresQBits.end(), isSet))
    {
        return "requirements_unmet";
    }

    if (includeItems && request.consumeItem != 0 && !pParty->planItemTake(request.consumeItem, request.consumeCount))
    {
        return "missing_items";
    }

    return {};
}

// The status line of a hand-in that went through: the item it took, else the quest.
std::string contentHandInStatus(const Party &party, const ContentHandInRequest &request)
{
    const ItemTable *pItemTable = party.itemTable();
    const ItemDefinition *pItem =
        pItemTable != nullptr && request.consumeItem != 0 ? pItemTable->get(request.consumeItem) : nullptr;

    if (pItem == nullptr)
    {
        return Engine::tr("Quest updated");
    }

    InventoryItem item = {};
    item.objectDescriptionId = request.consumeItem;
    item.identified = true;
    return Engine::tr("{item} handed in", {{"item", ItemRuntime::displayName(item, *pItem)}});
}

// evt._ContentHandIn(handIn) -> true, or false and a reason: checks the whole hand-in, then takes the item, gives the
// reward and sets and clears the QBits together. A failure changes nothing; the reward comes only once the item is
// taken, and the status line and the quest sound only then.
int luaContentHandIn(lua_State *pLuaState)
{
    const ContentHandInRequest request = readContentHandIn(pLuaState, 1);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    Party *pParty = writableParty(pLuaState);
    std::string blocker =
        pRuntimeState != nullptr ? contentHandInBlocker(*pRuntimeState, pParty, request, false) : "read_only";
    std::optional<ItemTakePlan> take;

    if (blocker.empty() && request.consumeItem != 0)
    {
        take = pParty->planItemTake(request.consumeItem, request.consumeCount);

        if (!take || !pParty->applyItemTake(*take))
        {
            blocker = "missing_items";
        }
    }

    if (!blocker.empty())
    {
        lua_pushboolean(pLuaState, 0);
        lua_pushstring(pLuaState, blocker.c_str());
        return 2;
    }

    // The cursor's item leaves the cursor with the next frame (GameplayHeldItemController).
    if (take && take->takesHeldItem())
    {
        pRuntimeState->takenHeldItemId = request.consumeItem;
    }

    const std::vector<size_t> everyone = resolveTargetMemberIndices({PartySelectorKind::All, 0}, pParty);

    if (request.rewardItem != 0)
    {
        std::optional<InventoryItem> reward = createGrantedEventItem(*pRuntimeState, pParty, 1, 0, request.rewardItem);

        if (reward)
        {
            reward->identified = true;
            pRuntimeState->grantedItems.push_back(*reward);
        }
    }

    if (request.rewardGold > 0 && !everyone.empty())
    {
        EventRuntime::addVariableValue(*pRuntimeState,
            EventRuntime::decodeVariable(static_cast<uint64_t>(EvtVariable::Gold)), request.rewardGold, pParty,
            {everyone.front()});
    }

    if (request.rewardExperience > 0)
    {
        EventRuntime::addVariableValue(*pRuntimeState,
            EventRuntime::decodeVariable(static_cast<uint64_t>(EvtVariable::Experience)), request.rewardExperience,
            pParty, everyone);
    }

    for (const uint32_t qbit : request.setQBits)
    {
        EventRuntime::setQuestBitValue(*pRuntimeState, *pParty, qbit, true);
    }

    for (const uint32_t qbit : request.clearQBits)
    {
        EventRuntime::setQuestBitValue(*pRuntimeState, *pParty, qbit, false);
    }

    // The adventurer joins through the game's recruit once the topic's event has run (the dialogue takes it).
    if (request.recruit != 0)
    {
        pRuntimeState->pendingRosterRecruit = request.recruit;
    }

    // One quest sound however many journal QBits changed: requests of one kind merge.
    queuePortraitFxRequest(*pRuntimeState, PortraitFxEventKind::QuestComplete, pParty, everyone);
    pRuntimeState->statusMessages.push_back(contentHandInStatus(*pParty, request));
    lua_pushboolean(pLuaState, 1);
    return 1;
}

// evt._ContentHandInReady(handIn, "quest_state" or "eligible") -> whether the topic is offered.
int luaContentHandInReady(lua_State *pLuaState)
{
    const ContentHandInRequest request = readContentHandIn(pLuaState, 1);
    const std::string show = luaL_checkstring(pLuaState, 2);
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    lua_pushboolean(pLuaState, pRuntimeState != nullptr
        && contentHandInBlocker(*pRuntimeState, readableParty(pLuaState), request, show == "eligible").empty());
    return 1;
}

int luaRemoveItems(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const int argumentCount = lua_gettop(pLuaState);

    if (argumentCount >= 3)
    {
        const uint32_t minimumItemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));
        const uint32_t maximumItemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 2)));
        const uint32_t quantity = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 3)));
        appendRemovedInventoryItemsInRange(*pRuntimeState, readableParty(pLuaState), minimumItemId, maximumItemId, quantity);
        return 0;
    }

    const uint32_t itemId = static_cast<uint32_t>(std::max<lua_Integer>(0, luaL_checkinteger(pLuaState, 1)));

    if (!takeHeldItemInstead(*pRuntimeState, writableParty(pLuaState), itemId))
    {
        pRuntimeState->removedItemIds.push_back(itemId);
    }

    return 0;
}

int luaSetDoorState(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    const uint32_t mechanismId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t actionValue = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const MapDeltaData *pMapDeltaData =
        pExecutionContext != nullptr && pExecutionContext->pSceneEventContext != nullptr
            ? pExecutionContext->pSceneEventContext->mapDeltaData()
            : nullptr;
    const MapDeltaDoor *pDoor = findMechanismDoorById(pMapDeltaData, mechanismId);

    auto [iterator, inserted] = pRuntimeState->mechanisms.try_emplace(mechanismId);
    RuntimeMechanismState &runtimeMechanism = iterator->second;

    if (inserted && pDoor != nullptr)
    {
        initializeRuntimeMechanismStateFromDoor(*pDoor, runtimeMechanism);
    }

    MechanismAction action = MechanismAction::Open;

    if (actionValue == static_cast<uint32_t>(EvtMechanismAction::Close))
    {
        action = MechanismAction::Close;
    }
    else if (actionValue == static_cast<uint32_t>(EvtMechanismAction::Trigger))
    {
        action = MechanismAction::Trigger;
    }

    const uint16_t previousState = runtimeMechanism.state;
    const bool wasMoving = runtimeMechanism.isMoving;
    EventRuntime::applyMechanismAction(runtimeMechanism, pDoor, action);
    GAMEPLAY_DEBUG_TRACE(
        "mechanism_triggered kind=indoor_door id=" + std::to_string(mechanismId)
        + " action=" + gameplayDebugTraceMechanismActionName(actionValue)
        + " raw_action=" + std::to_string(actionValue)
        + " previous_state=" + gameplayDebugTraceMechanismStateName(previousState)
        + " new_state=" + gameplayDebugTraceMechanismStateName(runtimeMechanism.state)
        + " was_moving=" + (wasMoving ? "true" : "false")
        + " moving=" + (runtimeMechanism.isMoving ? "true" : "false")
        + " door_slot=" + std::to_string(pDoor != nullptr ? pDoor->slotIndex : 0)
        + " move_length=" + std::to_string(pDoor != nullptr ? pDoor->moveLength : 0)
        + " open_speed=" + std::to_string(pDoor != nullptr ? pDoor->openSpeed : 0)
        + " close_speed=" + std::to_string(pDoor != nullptr ? pDoor->closeSpeed : 0));
    pRuntimeState->lastAffectedMechanismIds.push_back(mechanismId);
    return 0;
}

// evt.GetDoorState(door): the door's current state as the world runs it (indoors and outdoors alike), one of
// MechanismState's Open 0, Closing 1, Closed 2, Opening 3; nil for an id that is no door of the map. It sees what
// the scripts do not do themselves, such as a door's auto-close (docs/INDOOR_ROTATING_MOVERS_AND_LADDERS.md).
int luaGetDoorState(lua_State *pLuaState)
{
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const EventRuntimeState *pRuntimeState = readableRuntimeState(pLuaState);
    const uint32_t mechanismId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));

    if (pRuntimeState != nullptr)
    {
        const auto iterator = pRuntimeState->mechanisms.find(mechanismId);

        if (iterator != pRuntimeState->mechanisms.end())
        {
            lua_pushinteger(pLuaState, iterator->second.state);
            return 1;
        }
    }

    // Not touched since the map was entered: the state the map delta holds.
    const ISceneEventContext *pSceneEventContext = readonlySceneEventContext(pExecutionContext);
    const MapDeltaData *pMapDeltaData = pSceneEventContext != nullptr ? pSceneEventContext->mapDeltaData() : nullptr;
    const MapDeltaDoor *pDoor = findMechanismDoorById(pMapDeltaData, mechanismId);

    if (pDoor == nullptr)
    {
        lua_pushnil(pLuaState);
        return 1;
    }

    lua_pushinteger(pLuaState, pDoor->state);
    return 1;
}

// evt.SpinMover(door, "on" | "off" | "toggle" | "reverse"): MM9's On/Off/Toggle/Reverse to a RotatingBrush, a door
// with a scene `mover.spin` (docs/INDOOR_ROTATING_MOVERS_AND_LADDERS.md "Continuous spinners"). Its speed ramps by
// its spin-up and spin-down times (IndoorSceneRuntime::advanceMoverSpins); "reverse" turns it the other way, at once
// while it is on and from its next start while it is off.
int luaSpinMover(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pRuntimeState == nullptr || pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr)
    {
        return 0;
    }

    const uint32_t doorId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const std::string action = sanitizeEventString(luaL_checkstring(pLuaState, 2));
    const std::optional<bool> startsOn = pExecutionContext->pSceneEventContext->indoorMoverSpinStartsOn(doorId);
    const auto iterator = pRuntimeState->mechanisms.find(doorId);

    if (!startsOn || iterator == pRuntimeState->mechanisms.end())
    {
        return 0;
    }

    RuntimeMechanismState &mechanism = iterator->second;

    if (!mechanism.spinSet)
    {
        mechanism.spinOn = *startsOn;
        mechanism.spinSet = true;
    }

    if (action == "on")
    {
        mechanism.spinOn = true;
    }
    else if (action == "off")
    {
        mechanism.spinOn = false;
    }
    else if (action == "toggle")
    {
        mechanism.spinOn = !mechanism.spinOn;
    }
    else if (action == "reverse")
    {
        mechanism.spinDirection = mechanism.spinDirection < 0 ? int8_t(1) : int8_t(-1);
    }
    else
    {
        return luaL_error(pLuaState, "evt.SpinMover: unknown action \"%s\"", action.c_str());
    }

    GAMEPLAY_DEBUG_TRACE("mover_spin id=" + std::to_string(doorId) + " action=" + action
        + " on=" + (mechanism.spinOn ? "true" : "false") + " direction=" + std::to_string(mechanism.spinDirection));
    return 0;
}

int luaRegisterOutdoorModelMechanism(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext == nullptr || pExecutionContext->pSceneEventContext == nullptr)
    {
        return 0;
    }

    const uint32_t mechanismId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const std::string modelName = sanitizeEventString(luaL_checkstring(pLuaState, 2));
    const int32_t dx = static_cast<int32_t>(luaL_checkinteger(pLuaState, 3));
    const int32_t dy = static_cast<int32_t>(luaL_checkinteger(pLuaState, 4));
    const int32_t dz = static_cast<int32_t>(luaL_checkinteger(pLuaState, 5));
    const uint32_t moveTimeMs = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 6));
    const bool closed = lua_gettop(pLuaState) < 7 || luaEventBoolean(pLuaState, 7);
    const bool moveParty = lua_gettop(pLuaState) >= 8 && luaEventBoolean(pLuaState, 8);

    pExecutionContext->pSceneEventContext->registerOutdoorModelMechanism(
        mechanismId,
        modelName,
        dx,
        dy,
        dz,
        moveTimeMs,
        closed,
        moveParty);
    return 0;
}

int luaSetOutdoorModelMechanismState(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    const uint32_t mechanismId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t actionValue = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));

    if (pRuntimeState->outdoorModelMechanisms.find(mechanismId) == pRuntimeState->outdoorModelMechanisms.end())
    {
        return 0;
    }

    RuntimeMechanismState &runtimeMechanism = pRuntimeState->mechanisms[mechanismId];
    const EventRuntimeState::OutdoorModelMechanismDefinition &definition =
        pRuntimeState->outdoorModelMechanisms.at(mechanismId);
    MechanismAction action = MechanismAction::Open;

    if (actionValue == static_cast<uint32_t>(EvtMechanismAction::Close))
    {
        action = MechanismAction::Close;
    }
    else if (actionValue == static_cast<uint32_t>(EvtMechanismAction::Trigger))
    {
        action = MechanismAction::Trigger;
    }

    const uint16_t previousState = runtimeMechanism.state;
    const bool wasMoving = runtimeMechanism.isMoving;
    EventRuntime::applyMechanismAction(runtimeMechanism, nullptr, action);
    queueMechanismMovementAudio(
        *pRuntimeState,
        outdoorMechanismAudioKey(mechanismId),
        definition.audio,
        previousState,
        wasMoving,
        runtimeMechanism);
    GAMEPLAY_DEBUG_TRACE(
        "mechanism_triggered kind=outdoor_model id=" + std::to_string(mechanismId)
        + " action=" + gameplayDebugTraceMechanismActionName(actionValue)
        + " raw_action=" + std::to_string(actionValue)
        + " previous_state=" + gameplayDebugTraceMechanismStateName(previousState)
        + " new_state=" + gameplayDebugTraceMechanismStateName(runtimeMechanism.state)
        + " was_moving=" + (wasMoving ? "true" : "false")
        + " moving=" + (runtimeMechanism.isMoving ? "true" : "false")
        + " model=\"" + definition.modelName + "\""
        + " bmodel_index=" + std::to_string(definition.bmodelIndex)
        + " move_time_ms=" + std::to_string(definition.moveTimeMs)
        + " delta=(" + std::to_string(definition.dx) + "," + std::to_string(definition.dy)
        + "," + std::to_string(definition.dz) + ")"
        + " move_party=" + (definition.moveParty ? "true" : "false"));
    pRuntimeState->lastAffectedMechanismIds.push_back(mechanismId);
    markOutdoorSurfaceStateChanged(*pRuntimeState);
    return 0;
}

int luaStopDoor(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t mechanismId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    RuntimeMechanismState &runtimeMechanism = pRuntimeState->mechanisms[mechanismId];
    const bool wasMoving = runtimeMechanism.isMoving;
    runtimeMechanism.isMoving = false;

    if (wasMoving && pRuntimeState->outdoorModelMechanisms.contains(mechanismId))
    {
        queueMechanismAudioStop(*pRuntimeState, outdoorMechanismAudioKey(mechanismId));
    }

    GAMEPLAY_DEBUG_TRACE(
        "mechanism_stopped id=" + std::to_string(mechanismId)
        + " state=" + gameplayDebugTraceMechanismStateName(runtimeMechanism.state)
        + " was_moving=" + (wasMoving ? "true" : "false"));
    pRuntimeState->lastAffectedMechanismIds.push_back(mechanismId);
    return 0;
}

// A face reference of evt.SetTexture and evt.SetFacetBit: positive, a cog number (every face of that cog, as MM7's
// and MM8's events); negative, one indoor face by its index (MMerge's MM6 maps: "the facet itself").
uint32_t eventFaceReferenceKey(lua_Integer rawReference)
{
    const bool namesFace = rawReference < 0
        || (rawReference > std::numeric_limits<int32_t>::max()
            && rawReference <= static_cast<lua_Integer>(std::numeric_limits<uint32_t>::max()));
    return namesFace ? EventRuntime::indoorFaceReferenceKey(eventReferenceId(rawReference))
                     : eventReferenceId(rawReference);
}

// evt.SetTexture(reference, name), the reference as eventFaceReferenceKey.
int luaSetTexture(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t key = eventFaceReferenceKey(luaL_checkinteger(pLuaState, 1));

    if (lua_gettop(pLuaState) >= 2 && lua_type(pLuaState, 2) == LUA_TSTRING)
    {
        pRuntimeState->textureOverrides[key] = sanitizeEventString(lua_tostring(pLuaState, 2));
    }
    else
    {
        pRuntimeState->textureOverrides.erase(key);
    }

    markOutdoorSurfaceStateChanged(*pRuntimeState);
    return 0;
}

int luaSetOutdoorModelFacetTexture(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);

    if (pRuntimeState == nullptr)
    {
        return 0;
    }

    const uint32_t modelIndex = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t faceIndex = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const uint32_t key = EventRuntime::outdoorModelFacetTextureOverrideKey(modelIndex, faceIndex);

    if (lua_gettop(pLuaState) >= 3 && lua_type(pLuaState, 3) == LUA_TSTRING)
    {
        pRuntimeState->outdoorModelFacetTextureOverrides[key] = sanitizeEventString(lua_tostring(pLuaState, 3));
    }
    else
    {
        pRuntimeState->outdoorModelFacetTextureOverrides.erase(key);
    }

    markOutdoorSurfaceStateChanged(*pRuntimeState);
    return 0;
}

int luaSetLight(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const lua_Integer rawReferenceId = luaL_checkinteger(pLuaState, 1);
    const bool enabled = luaEventBoolean(pLuaState, 2);
    const LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext != nullptr && pExecutionContext->pSceneEventContext != nullptr)
    {
        const std::vector<uint32_t> resolvedLightIds =
            pExecutionContext->pSceneEventContext->resolveIndoorLightReferenceIds(
                static_cast<int32_t>(rawReferenceId));

        if (!resolvedLightIds.empty())
        {
            for (uint32_t lightId : resolvedLightIds)
            {
                const auto iterator = pRuntimeState->indoorLightsEnabled.find(lightId);
                if (iterator == pRuntimeState->indoorLightsEnabled.end() || iterator->second != enabled)
                {
                    pRuntimeState->indoorLightsEnabled[lightId] = enabled;
                    ++pRuntimeState->indoorLightRevision;
                }
            }
            return 0;
        }
    }

    const uint32_t lightId = eventReferenceId(rawReferenceId);
    const auto iterator = pRuntimeState->indoorLightsEnabled.find(lightId);
    if (iterator == pRuntimeState->indoorLightsEnabled.end() || iterator->second != enabled)
    {
        pRuntimeState->indoorLightsEnabled[lightId] = enabled;
        ++pRuntimeState->indoorLightRevision;
    }
    return 0;
}

// evt.SetSectorAmbient(sector, level): the indoor sector's ambient level, 0 (brightest) to 31 (darkest) as BLV
// sectors store it; a negative level restores the map's own.
int luaSetSectorAmbient(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const lua_Integer sectorId = luaL_checkinteger(pLuaState, 1);
    const lua_Integer level = luaL_checkinteger(pLuaState, 2);

    if (sectorId < 0 || sectorId > 65535 || level > 31)
    {
        return luaL_error(pLuaState, "SetSectorAmbient: sector 0-65535 and level 0-31 (negative: the map's own)");
    }

    const uint16_t sector = uint16_t(sectorId);
    const auto iterator = pRuntimeState->sectorAmbientLevels.find(sector);

    if (level < 0)
    {
        if (iterator != pRuntimeState->sectorAmbientLevels.end())
        {
            pRuntimeState->sectorAmbientLevels.erase(iterator);
            ++pRuntimeState->indoorLightRevision;
        }
    }
    else if (iterator == pRuntimeState->sectorAmbientLevels.end() || iterator->second != level)
    {
        pRuntimeState->sectorAmbientLevels[sector] = int16_t(level);
        ++pRuntimeState->indoorLightRevision;
    }

    return 0;
}

int luaSetFacetBit(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t cogNumber = eventFaceReferenceKey(luaL_checkinteger(pLuaState, 1));
    const uint32_t bit = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const bool isOn = luaEventBoolean(pLuaState, 3);

    if (pExecutionContext != nullptr
        && pExecutionContext->pSceneEventContext != nullptr
        && pExecutionContext->pSceneEventContext->setFacetBit(cogNumber, bit, isOn))
    {
        markOutdoorSurfaceStateChanged(*pRuntimeState);
        return 0;
    }

    if (isOn)
    {
        pRuntimeState->facetSetMasks[cogNumber] |= bit;
        pRuntimeState->facetClearMasks[cogNumber] &= ~bit;
    }
    else
    {
        pRuntimeState->facetClearMasks[cogNumber] |= bit;
        pRuntimeState->facetSetMasks[cogNumber] &= ~bit;
    }

    markOutdoorSurfaceStateChanged(*pRuntimeState);
    return 0;
}

int luaSetMonsterBit(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t actorId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t bit = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const bool isOn = luaEventBoolean(pLuaState, 3);

    if (isOn)
    {
        pRuntimeState->actorSetMasks[actorId] |= bit;
        pRuntimeState->actorClearMasks[actorId] &= ~bit;
        if (pRuntimeState->actorClearMasks[actorId] == 0)
        {
            pRuntimeState->actorClearMasks.erase(actorId);
        }
    }
    else
    {
        pRuntimeState->actorClearMasks[actorId] |= bit;
        pRuntimeState->actorSetMasks[actorId] &= ~bit;
        if (pRuntimeState->actorSetMasks[actorId] == 0)
        {
            pRuntimeState->actorSetMasks.erase(actorId);
        }
    }

    if (bit == static_cast<uint32_t>(EvtActorAttribute::Hostile))
    {
        pRuntimeState->actorHostilityRequests[actorId] = isOn;
    }

    return 0;
}

int luaSetMonGroupBit(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    const uint32_t groupId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t bit = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const bool isOn = luaEventBoolean(pLuaState, 3);

    if (isOn)
    {
        pRuntimeState->actorGroupSetMasks[groupId] |= bit;
        pRuntimeState->actorGroupClearMasks[groupId] &= ~bit;
        if (pRuntimeState->actorGroupClearMasks[groupId] == 0)
        {
            pRuntimeState->actorGroupClearMasks.erase(groupId);
        }
    }
    else
    {
        pRuntimeState->actorGroupClearMasks[groupId] |= bit;
        pRuntimeState->actorGroupSetMasks[groupId] &= ~bit;
        if (pRuntimeState->actorGroupSetMasks[groupId] == 0)
        {
            pRuntimeState->actorGroupSetMasks.erase(groupId);
        }
    }

    if (bit == static_cast<uint32_t>(EvtActorAttribute::Hostile))
    {
        pRuntimeState->actorGroupHostilityRequests[groupId] = isOn;
    }

    return 0;
}

int luaSetNpcTopic(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const uint32_t npcId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t topicSlotIndex = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    const uint32_t topicId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 3));
    pRuntimeState->npcTopicOverrides[npcId][topicSlotIndex] = topicId;

    if (pExecutionContext->pParty != nullptr)
    {
        pExecutionContext->pParty->campaign().setNpcTopicOverride(npcId, topicSlotIndex, topicId);
    }

    return 0;
}

int luaSetNpcGroupNews(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);
    const uint32_t groupId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 1));
    const uint32_t newsId = static_cast<uint32_t>(luaL_checkinteger(pLuaState, 2));
    pRuntimeState->npcGroupNews[groupId] = newsId;

    if (pExecutionContext->pParty != nullptr)
    {
        pExecutionContext->pParty->campaign().setNpcGroupNews(groupId, newsId);
    }

    return 0;
}

int luaSetMessage(lua_State *pLuaState)
{
    LuaExecutionContext *pExecutionContext = executionContextFromLua(pLuaState);

    if (pExecutionContext != nullptr)
    {
        pExecutionContext->pendingMessageText = localizedEventText(pLuaState, luaL_checkstring(pLuaState, 1));

        EventRuntimeState *pRuntimeState = pExecutionContext->pRuntimeState;
        const bool isNpcTopicExecution = !pExecutionContext->allowStandaloneMapEventDialogueContext;
        const bool shouldDisplayGlobalMessage =
            pRuntimeState != nullptr
            &&
            pExecutionContext->executingGlobalHandler
            && (!pRuntimeState->pendingDialogueContext
                || pRuntimeState->pendingDialogueContext->kind != DialogueContextKind::MapEvent);
        const bool hasNonMapDialogueContext =
            pRuntimeState != nullptr
            && pRuntimeState->pendingDialogueContext
            && pRuntimeState->pendingDialogueContext->kind != DialogueContextKind::None
            && pRuntimeState->pendingDialogueContext->kind != DialogueContextKind::MapEvent
            && pRuntimeState->pendingDialogueContext->kind != DialogueContextKind::MapTransition;

        if (pRuntimeState != nullptr && (isNpcTopicExecution || shouldDisplayGlobalMessage || hasNonMapDialogueContext))
        {
            pRuntimeState->messages.push_back(*pExecutionContext->pendingMessageText);
            pExecutionContext->pendingMessageText.reset();
        }
    }

    return 0;
}

int luaSimpleMessage(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    ensureMapEventDialogueContext(pLuaState, *pRuntimeState);

    if (lua_gettop(pLuaState) >= 1 && lua_type(pLuaState, 1) == LUA_TSTRING)
    {
        pRuntimeState->messages.push_back(localizedEventText(pLuaState, lua_tostring(pLuaState, 1)));
        return 0;
    }

    appendPendingMessageText(pLuaState, *pRuntimeState);

    return 0;
}

int luaCanPlayerAct(lua_State *pLuaState)
{
    const Party *pParty = readableParty(pLuaState);

    if (pParty == nullptr)
    {
        lua_pushboolean(pLuaState, 0);
        return 1;
    }

    const int rosterId = static_cast<int>(luaL_checkinteger(pLuaState, 1));

    for (const Character &member : pParty->members())
    {
        if (member.rosterId == rosterId)
        {
            lua_pushboolean(pLuaState, GameMechanics::canAct(member));
            return 1;
        }
    }

    lua_pushboolean(pLuaState, 0);
    return 1;
}

int luaRefundChestArtifacts(lua_State *pLuaState)
{
    (void)pLuaState;
    return 0;
}

int luaQuestion(lua_State *pLuaState)
{
    EventRuntimeState *pRuntimeState = writableRuntimeState(pLuaState);
    EventRuntimeState::PendingInputPrompt prompt = {};
    prompt.kind = EventRuntimeState::PendingInputPrompt::Kind::InputString;
    prompt.eventId = executionContextFromLua(pLuaState) != nullptr
        ? executionContextFromLua(pLuaState)->currentEventId
        : 0;
    prompt.continueStep = 0;
    prompt.text = localizedEventText(pLuaState, luaL_checkstring(pLuaState, 1));
    setPendingInputPrompt(pLuaState, *pRuntimeState, std::move(prompt));
    return 0;
}

// _ModText(owner, context, english): a message of a content mod's generated script (its hand-ins, topics and map
// additions), by the mod that owns it and the record it comes from, translated by that mod's own catalogue
// (Engine::localizeOwned) when the event runs. The message's sink (evt.SetMessage, StatusText) localizes what it gets
// once more, as for every script text: under qps that sink marks it, so the English passes through unmarked here.
int luaModText(lua_State *pLuaState)
{
    size_t ownerLength = 0;
    const char *pOwner = luaL_checklstring(pLuaState, 1, &ownerLength);
    size_t contextLength = 0;
    const char *pContext = luaL_checklstring(pLuaState, 2, &contextLength);
    size_t length = 0;
    const char *pEnglish = luaL_checklstring(pLuaState, 3, &length);
    const std::string_view english(pEnglish, length);

    if (Engine::activeLanguageId() == Engine::PseudoLanguageId)
    {
        lua_pushlstring(pLuaState, pEnglish, length);
        return 1;
    }

    const std::string text = Engine::localizeOwned(english, std::string_view(pOwner, ownerLength),
                                                   std::string_view(pContext, contextLength));
    lua_pushlstring(pLuaState, text.data(), text.size());
    return 1;
}

// tr(text[, {name = value, ...}]): a sentence a hand-written script builds, in the interface language, with its
// {name} placeholders filled from the table (docs/LOCALIZATION.md). Joining translated pieces with .. cannot be
// translated; one sentence with placeholders can.
int luaTranslate(lua_State *pLuaState)
{
    const std::string text = localizedEventText(pLuaState, luaL_checkstring(pLuaState, 1));
    std::vector<Engine::TextArgument> arguments;

    if (lua_type(pLuaState, 2) == LUA_TTABLE)
    {
        lua_pushnil(pLuaState);

        while (lua_next(pLuaState, 2) != 0)
        {
            if (lua_type(pLuaState, -2) == LUA_TSTRING)
            {
                // A copy converts, so lua_next still sees the original key and value.
                lua_pushvalue(pLuaState, -1);
                const char *pValue = lua_isinteger(pLuaState, -1) ? nullptr : lua_tostring(pLuaState, -1);
                const std::string value = pValue != nullptr
                    ? std::string(pValue)
                    : lua_isinteger(pLuaState, -1) ? std::to_string(lua_tointeger(pLuaState, -1)) : std::string();
                arguments.emplace_back(lua_tostring(pLuaState, -3), value);
                lua_pop(pLuaState, 1);
            }

            lua_pop(pLuaState, 1);
        }
    }

    const std::string formatted = Engine::formatText(text, arguments);
    lua_pushlstring(pLuaState, formatted.data(), formatted.size());
    return 1;
}

void registerLuaFunction(lua_State *pLuaState, const char *pName, lua_CFunction function)
{
    lua_pushcfunction(pLuaState, function);
    lua_setfield(pLuaState, -2, pName);
}

void registerEventBindings(LuaSessionCache &session)
{
    lua_State *pLuaState = session.lua.state();
    lua_newtable(pLuaState);

    registerLuaFunction(pLuaState, "_BeginEvent", luaBeginEvent);
    registerLuaFunction(pLuaState, "_BeginCanShowTopic", luaBeginCanShowTopic);
    registerLuaFunction(pLuaState, "_RunReplacedEvent", luaRunReplacedEvent);
    registerLuaFunction(pLuaState, "_PromptCount", luaPromptCount);
    registerLuaFunction(pLuaState, "Debug", luaDebugPrint);
    registerLuaFunction(pLuaState, "_RandomJump", luaRandomJump);
    registerLuaFunction(pLuaState, "RandomBetween", luaRandomBetween);
    registerLuaFunction(pLuaState, "AskQuestion", luaAskQuestion);
    registerLuaFunction(pLuaState, "AskQuestionWithAnswerSteps", luaAskQuestionWithAnswerSteps);
    registerLuaFunction(pLuaState, "AskChoiceWithAnswerSteps", luaAskChoiceWithAnswerSteps);
    registerLuaFunction(pLuaState, "_PressAnyKey", luaPressAnyKey);
    registerLuaFunction(pLuaState, "_SpecialJump", luaSpecialJump);
    registerLuaFunction(pLuaState, "_IsNpcInParty", luaIsNpcInParty);

    registerLuaFunction(pLuaState, "ForPlayer", luaForPlayer);
    registerLuaFunction(pLuaState, "Cmp", luaCompare);
    registerLuaFunction(pLuaState, "HasEverOwnedItem", luaHasEverOwnedItem);
    registerLuaFunction(pLuaState, "HasItemAnywhere", luaHasItemAnywhere);
    registerLuaFunction(pLuaState, "_ContentHandIn", luaContentHandIn);
    registerLuaFunction(pLuaState, "_ContentHandInReady", luaContentHandInReady);
    registerLuaFunction(pLuaState, "HasQuestBit", luaHasQuestBit);
    registerLuaFunction(pLuaState, "SetQuestBit", luaSetQuestBit);
    registerLuaFunction(pLuaState, "QuestCompleteFeedback", luaQuestCompleteFeedback);
    registerLuaFunction(pLuaState, "ClearQuestBit", luaClearQuestBit);
    registerLuaFunction(pLuaState, "GetPartyPosition", luaGetPartyPosition);
    registerLuaFunction(pLuaState, "IsTurnBased", luaIsTurnBased);
    registerLuaFunction(pLuaState, "FloorHeight", luaFloorHeight);
    registerLuaFunction(pLuaState, "GetEnemyDetectorState", luaGetEnemyDetectorState);
    registerLuaFunction(pLuaState, "TownPortalRefusal", luaTownPortalRefusal);
    registerLuaFunction(pLuaState, "SetMapActorPosition", luaSetMapActorPosition);
    registerLuaFunction(pLuaState, "KillMapActor", luaKillMapActor);
    registerLuaFunction(pLuaState, "AddMonsterLoot", luaAddMonsterLoot);
    registerLuaFunction(pLuaState, "ReviveMapActor", luaReviveMapActor);
    registerLuaFunction(pLuaState, "GetMapActorHp", luaGetMapActorHp);
    registerLuaFunction(pLuaState, "CallMapHook", luaCallMapHook);
    registerLuaFunction(pLuaState, "SetMapActorHp", luaSetMapActorHp);
    registerLuaFunction(pLuaState, "VoiceQueueBusy", luaVoiceQueueBusy);
    registerLuaFunction(pLuaState, "MoveActorTo", luaMoveActorTo);
    registerLuaFunction(pLuaState, "StopActorMove", luaStopActorMove);
    registerLuaFunction(pLuaState, "SetRestAlarm", luaSetRestAlarm);
    registerLuaFunction(pLuaState, "IsActorMoving", luaIsActorMoving);
    registerLuaFunction(pLuaState, "SetActorTarget", luaSetActorTarget);
    registerLuaFunction(pLuaState, "SetActorImmobile", luaSetActorImmobile);
    registerLuaFunction(pLuaState, "AttachActorItem", luaAttachActorItem);
    registerLuaFunction(pLuaState, "SetActorRoutine", luaSetActorRoutine);
    registerLuaFunction(pLuaState, "DetachActorItem", luaDetachActorItem);
    registerLuaFunction(pLuaState, "SetMm9ActorCanReceiveDamage", luaSetMm9ActorCanReceiveDamage);
    registerLuaFunction(pLuaState, "GetMapPeasants", luaGetMapPeasants);
    registerLuaFunction(pLuaState, "GetMapActorMonsterId", luaGetMapActorMonsterId);
    registerLuaFunction(pLuaState, "GetMapActorPosition", luaGetMapActorPosition);
    registerLuaFunction(pLuaState, "TurnActor", luaTurnActor);
    registerLuaFunction(pLuaState, "TurnGroup", luaTurnGroup);
    registerLuaFunction(pLuaState, "WakeActor", luaWakeActor);
    registerLuaFunction(pLuaState, "WakeGroup", luaWakeGroup);
    registerLuaFunction(pLuaState, "DamageMonstersInBox", luaDamageMonstersInBox);
    registerLuaFunction(pLuaState, "LineOfSight", luaLineOfSight);
    registerLuaFunction(pLuaState, "ActorSeesParty", luaActorSeesParty);
    registerLuaFunction(pLuaState, "SetActorBehavior", luaSetActorBehavior);
    registerLuaFunction(pLuaState, "TriggerActor", luaTriggerActor);
    registerLuaFunction(pLuaState, "IsMapActorHostile", luaIsMapActorHostile);
    registerLuaFunction(pLuaState, "IsMapActorDead", luaIsMapActorDead);
    registerLuaFunction(pLuaState, "IsMapActorWithinPartyDistance", luaIsMapActorWithinPartyDistance);
    registerLuaFunction(pLuaState, "GetCurrentScreen", luaGetCurrentScreen);
    registerLuaFunction(pLuaState, "GetCurrentMapName", luaGetCurrentMapName);
    registerLuaFunction(pLuaState, "GetCurrentMapFile", luaGetCurrentMapFile);
    registerLuaFunction(pLuaState, "GetCurrentContinent", luaGetCurrentContinent);
    registerLuaFunction(pLuaState, "SaveCurrentLocation", luaSaveCurrentLocation);
    registerLuaFunction(pLuaState, "HasSavedLocation", luaHasSavedLocation);
    registerLuaFunction(pLuaState, "MoveToSavedLocation", luaMoveToSavedLocation);
    registerLuaFunction(pLuaState, "ClearSavedLocation", luaClearSavedLocation);
    registerLuaFunction(pLuaState, "SetTransportRouteOverride", luaSetTransportRouteOverride);
    registerLuaFunction(pLuaState, "ClearTransportRouteOverride", luaClearTransportRouteOverride);
    registerLuaFunction(pLuaState, "GetMapVar", luaGetMapVar);
    registerLuaFunction(pLuaState, "SetMapVar", luaSetMapVar);
    registerLuaFunction(pLuaState, "GetGlobalVar", luaGetGlobalVar);
    registerLuaFunction(pLuaState, "SetGlobalVar", luaSetGlobalVar);
    registerLuaFunction(pLuaState, "GetHeldItemId", luaGetHeldItemId);
    registerLuaFunction(pLuaState, "SetHeldItem", luaSetHeldItem);
    registerLuaFunction(pLuaState, "ClearHeldItem", luaClearHeldItem);
    registerLuaFunction(pLuaState, "GetGold", luaGetGold);
    registerLuaFunction(pLuaState, "GetPlayerStat", luaGetPlayerStat);
    registerLuaFunction(pLuaState, "EquippedSetCount", luaEquippedSetCount);
    registerLuaFunction(pLuaState, "GetPartyMemberCount", luaGetPartyMemberCount);
    registerLuaFunction(pLuaState, "GetCurrentPlayerIndex", luaGetCurrentPlayerIndex);
    registerLuaFunction(pLuaState, "GetPartyMemberPortraitId", luaGetPartyMemberPortraitId);
    registerLuaFunction(pLuaState, "GetPartyMemberName", luaGetPartyMemberName);
    registerLuaFunction(pLuaState, "SetMapNote", luaSetMapNote);
    registerLuaFunction(pLuaState, "RemoveMapNote", luaRemoveMapNote);
    registerLuaFunction(pLuaState, "SetPartyMemberPortraitId", luaSetPartyMemberPortraitId);
    registerLuaFunction(pLuaState, "PartyMemberHasItem", luaPartyMemberHasItem);
    registerLuaFunction(pLuaState, "PartyMemberItemCount", luaPartyMemberItemCount);
    registerLuaFunction(pLuaState, "GivePartyMemberItem", luaGivePartyMemberItem);
    registerLuaFunction(pLuaState, "ReplacePartyInventoryItems", luaReplacePartyInventoryItems);
    registerLuaFunction(pLuaState, "PartyMemberKnowsSpell", luaPartyMemberKnowsSpell);
    registerLuaFunction(pLuaState, "LearnSpell", luaLearnSpell);
    registerLuaFunction(pLuaState, "ForgetPartyMemberSpell", luaForgetPartyMemberSpell);
    registerLuaFunction(pLuaState, "RemovePartyMemberItem", luaRemovePartyMemberItem);
    registerLuaFunction(pLuaState, "ApplyLichTransformation", luaApplyLichTransformation);
    registerLuaFunction(pLuaState, "SkillResetCost", luaSkillResetCost);
    registerLuaFunction(pLuaState, "ResetSkills", luaResetSkills);
    registerLuaFunction(pLuaState, "PartyMemberHasEquippedItem", luaPartyMemberHasEquippedItem);
    registerLuaFunction(pLuaState, "PartyMemberCanWearArmor", luaPartyMemberCanWearArmor);
    registerLuaFunction(pLuaState, "CanFitWorkshopMod", luaCanFitWorkshopMod);
    registerLuaFunction(pLuaState, "FitWorkshopMod", luaFitWorkshopMod);
    registerLuaFunction(pLuaState, "GetHookContext", luaGetHookContext);
    registerLuaFunction(pLuaState, "GetMapEnterCause", luaGetMapEnterCause);
    registerLuaFunction(pLuaState, "SetHookBlocked", luaSetHookBlocked);
    registerLuaFunction(pLuaState, "SetHookDamage", luaSetHookDamage);
    registerLuaFunction(pLuaState, "SetHookRestFoodCost", luaSetHookRestFoodCost);
    registerLuaFunction(pLuaState, "SetHookHouseTopics", luaSetHookHouseTopics);
    registerLuaFunction(pLuaState, "EnterHouse", luaEnterHouse);
    registerLuaFunction(pLuaState, "PlaySound", luaPlaySound);
    registerLuaFunction(pLuaState, "PlaySoundOnce", luaPlaySoundOnce);
    registerLuaFunction(pLuaState, "PlaySoundName", luaPlaySoundName);
    registerLuaFunction(pLuaState, "PlayVoiceLine", luaPlayVoiceLine);
    registerLuaFunction(pLuaState, "VoiceLinesStarted", luaVoiceLinesStarted);
    registerLuaFunction(pLuaState, "SpawnWorldEffect", luaSpawnWorldEffect);
    registerLuaFunction(pLuaState, "SpawnWorldModel", luaSpawnWorldModel);
    registerLuaFunction(pLuaState, "MoveToMap", luaMoveToMap);
    registerLuaFunction(pLuaState, "OpenChest", luaOpenChest);
    registerLuaFunction(pLuaState, "SearchLootProp", luaSearchLootProp);
    registerLuaFunction(pLuaState, "SpawnLootContainer", luaSpawnLootContainer);
    registerLuaFunction(pLuaState, "ConsumeWorldItem", luaConsumeWorldItem);
    registerLuaFunction(
        pLuaState,
        "SetPersistentItemMechanismState",
        luaSetPersistentItemMechanismState);
    registerLuaFunction(
        pLuaState,
        "SetPersistentItemMechanismVariant",
        luaSetPersistentItemMechanismVariant);
    registerLuaFunction(pLuaState, "ApplyPartyPrimaryStatBuff", luaApplyPartyPrimaryStatBuff);
    registerLuaFunction(pLuaState, "AddStatUntilRest", luaAddStatUntilRest);
    registerLuaFunction(pLuaState, "RemovePartyBuff", luaRemovePartyBuff);
    registerLuaFunction(pLuaState, "ApplyPartyBuff", luaApplyPartyBuff);
    registerLuaFunction(pLuaState, "HasPartyBuff", luaHasPartyBuff);
    registerLuaFunction(pLuaState, "CreditImplantKills", luaCreditImplantKills);
    registerLuaFunction(pLuaState, "ImplantKills", luaImplantKills);
    registerLuaFunction(pLuaState, "FaceExpression", luaFaceExpression);
    registerLuaFunction(pLuaState, "DamagePlayer", luaDamagePlayer);
    registerLuaFunction(pLuaState, "SetSnow", luaSetSnow);
    registerLuaFunction(pLuaState, "SetRain", luaSetRain);
    registerLuaFunction(pLuaState, "SetOutdoorSky", luaSetOutdoorSky);
    registerLuaFunction(pLuaState, "SetOutdoorFog", luaSetOutdoorFog);
    registerLuaFunction(pLuaState, "OpenDimensionDoor", luaOpenDimensionDoor);
    registerLuaFunction(pLuaState, "OpenTownPortal", luaOpenTownPortal);
    registerLuaFunction(pLuaState, "SetTexture", luaSetTexture);
    registerLuaFunction(pLuaState, "SetTextureOutdoors", luaSetTexture);
    registerLuaFunction(pLuaState, "SetOutdoorModelFacetTexture", luaSetOutdoorModelFacetTexture);
    registerLuaFunction(pLuaState, "ShowMovie", luaShowMovie);
    registerLuaFunction(pLuaState, "PlayCinematic", luaPlayCinematic);
    registerLuaFunction(pLuaState, "SkipCinematic", luaSkipCinematic);
    registerLuaFunction(pLuaState, "CameraShake", luaCameraShake);
    registerLuaFunction(pLuaState, "LightningFlash", luaLightningFlash);
    registerLuaFunction(pLuaState, "MoveDecoration", luaMoveDecoration);
    registerLuaFunction(pLuaState, "PlayDecorationClip", luaPlayDecorationClip);
    registerLuaFunction(pLuaState, "PlayActorClip", luaPlayActorClip);
    registerLuaFunction(pLuaState, "FaceActorTo", luaFaceActorTo);
    registerLuaFunction(pLuaState, "ClearActorPresentation", luaClearActorPresentation);
    registerLuaFunction(pLuaState, "ReturnToMainMenu", luaReturnToMainMenu);
    registerLuaFunction(pLuaState, "SetSprite", luaSetSprite);
    registerLuaFunction(pLuaState, "DamageDestructible", luaDamageDestructible);
    registerLuaFunction(pLuaState, "DestroyDestructible", luaDestroyDestructible);
    registerLuaFunction(pLuaState, "SetDestructibleDamage", luaSetDestructibleDamage);
    registerLuaFunction(pLuaState, "IsDestructibleDestroyed", luaIsDestructibleDestroyed);
    registerLuaFunction(pLuaState, "SetDoorState", luaSetDoorState);
    registerLuaFunction(pLuaState, "GetDoorState", luaGetDoorState);
    registerLuaFunction(pLuaState, "SpinMover", luaSpinMover);
    registerLuaFunction(pLuaState, "SetFog", luaSetFog);
    registerLuaFunction(pLuaState, "ClearFog", luaClearFog);
    registerLuaFunction(pLuaState, "SetMist", luaSetMist);
    registerLuaFunction(pLuaState, "RegisterOutdoorModelMechanism", luaRegisterOutdoorModelMechanism);
    registerLuaFunction(pLuaState, "SetOutdoorModelMechanismState", luaSetOutdoorModelMechanismState);
    registerLuaFunction(pLuaState, "Add", luaAdd);
    registerLuaFunction(pLuaState, "Subtract", luaSubtract);
    registerLuaFunction(pLuaState, "ShareGift", luaShareGift);
    registerLuaFunction(pLuaState, "Set", luaSet);
    registerLuaFunction(pLuaState, "SummonMonsters", luaSummonMonsters);
    registerLuaFunction(pLuaState, "SummonMonstersById", luaSummonMonstersById);
    registerLuaFunction(pLuaState, "CastSpell", luaCastSpell);
    registerLuaFunction(pLuaState, "FireMissile", luaFireMissile);
    registerLuaFunction(pLuaState, "AimDecoration", luaAimDecoration);
    registerLuaFunction(pLuaState, "StopTimer", luaStopTimer);
    registerLuaFunction(pLuaState, "SpendAction", luaSpendAction);
    registerLuaFunction(pLuaState, "StartTimer", luaStartTimer);
    registerLuaFunction(pLuaState, "RecoilDecoration", luaRecoilDecoration);
    registerLuaFunction(pLuaState, "DecorationAim", luaDecorationAim);
    registerLuaFunction(pLuaState, "SpeakNPC", luaSpeakNpc);
    registerLuaFunction(pLuaState, "OpenMm9Rude", luaOpenMm9Rude);
    registerLuaFunction(pLuaState, "AddMm9Hireling", luaAddMm9Hireling);
    registerLuaFunction(pLuaState, "RemoveMm9Hireling", luaRemoveMm9Hireling);
    registerLuaFunction(pLuaState, "SetFacetBit", luaSetFacetBit);
    registerLuaFunction(pLuaState, "SetFacetBitOutdoors", luaSetFacetBit);
    registerLuaFunction(pLuaState, "SetMonsterBit", luaSetMonsterBit);
    registerLuaFunction(pLuaState, "Question", luaQuestion);
    registerLuaFunction(pLuaState, "StatusText", luaStatusText);
    registerLuaFunction(pLuaState, "SetUnscaledExperience", luaSetUnscaledExperience);
    registerLuaFunction(pLuaState, "RulesetInfo", luaRulesetInfo);
    registerLuaFunction(pLuaState, "QuestGold", luaQuestGold);
    registerLuaFunction(pLuaState, "CountItems", luaCountItems);
    registerLuaFunction(pLuaState, "ArenaMonster", luaArenaMonster);
    registerLuaFunction(pLuaState, "RulesTopic", luaRulesTopic);
    registerLuaFunction(pLuaState, "SetMessage", luaSetMessage);
    registerLuaFunction(pLuaState, "SetLight", luaSetLight);
    registerLuaFunction(pLuaState, "SetSectorAmbient", luaSetSectorAmbient);
    registerLuaFunction(pLuaState, "Beam", luaBeam);
    registerLuaFunction(pLuaState, "BeamToParty", luaBeamToParty);
    registerLuaFunction(pLuaState, "StopBeam", luaStopBeam);
    registerLuaFunction(pLuaState, "SpawnActorEffect", luaSpawnActorEffect);
    registerLuaFunction(pLuaState, "StopActorEffect", luaStopActorEffect);
    registerLuaFunction(pLuaState, "SimpleMessage", luaSimpleMessage);
    registerLuaFunction(pLuaState, "SummonItem", luaSummonItem);
    registerLuaFunction(pLuaState, "SummonObject", luaSummonObject);
    registerLuaFunction(pLuaState, "SummonRandomItem", luaSummonRandomItem);
    registerLuaFunction(pLuaState, "SummonGold", luaSummonGold);
    registerLuaFunction(pLuaState, "SetNPCTopic", luaSetNpcTopic);
    registerLuaFunction(pLuaState, "MoveNPC", luaMoveNpc);
    registerLuaFunction(pLuaState, "GiveItem", luaGiveItem);
    registerLuaFunction(pLuaState, "ChangeEvent", luaChangeEvent);
    registerLuaFunction(pLuaState, "CheckSkill", luaCheckSkill);
    registerLuaFunction(pLuaState, "SetNPCGroupNews", luaSetNpcGroupNews);
    registerLuaFunction(pLuaState, "SetMonsterGroup", luaSetMonsterGroup);
    registerLuaFunction(pLuaState, "SetNPCItem", luaSetNpcItem);
    registerLuaFunction(pLuaState, "SetNPCGreeting", luaSetNpcGreeting);
    registerLuaFunction(pLuaState, "SetNPCName", luaSetNpcName);
    registerLuaFunction(pLuaState, "SetNPCPicture", luaSetNpcPicture);
    registerLuaFunction(pLuaState, "SetNPCProfession", luaSetNpcProfession);
    registerLuaFunction(pLuaState, "CheckMonstersKilled", luaCheckMonstersKilled);
    registerLuaFunction(pLuaState, "IsHouseOpen", luaIsHouseOpen);
    registerLuaFunction(pLuaState, "NPCText", luaNpcText);
    registerLuaFunction(pLuaState, "GetNPCTopic", luaGetNpcTopic);
    registerLuaFunction(pLuaState, "ChangeGroupToGroup", luaChangeGroupToGroup);
    registerLuaFunction(pLuaState, "ChangeGroupAlly", luaChangeGroupAlly);
    registerLuaFunction(pLuaState, "CheckSeason", luaCheckSeason);
    registerLuaFunction(pLuaState, "SetMonGroupBit", luaSetMonGroupBit);
    registerLuaFunction(pLuaState, "SetChestBit", luaSetChestBit);
    registerLuaFunction(pLuaState, "EnsureChestItem", luaEnsureChestItem);
    registerLuaFunction(pLuaState, "RemoveFollowerProfession", luaRemoveFollowerProfession);
    registerLuaFunction(pLuaState, "HasArcomageWin", luaHasArcomageWin);
    registerLuaFunction(pLuaState, "HasFollowerNpc", luaHasFollowerNpc);
    registerLuaFunction(pLuaState, "AddFollowerNpc", luaAddFollowerNpc);
    registerLuaFunction(pLuaState, "JoinFollowerNpc", luaJoinFollowerNpc);
    registerLuaFunction(pLuaState, "RemoveFollowerNpc", luaRemoveFollowerNpc);
    registerLuaFunction(pLuaState, "CurrentGameMinutes", luaCurrentGameMinutes);
    registerLuaFunction(pLuaState, "AdvanceGameMinutes", luaAdvanceGameMinutes);
    registerLuaFunction(pLuaState, "RestAndHealParty", luaRestAndHealParty);
    registerLuaFunction(pLuaState, "GetRuntimeVariable", luaGetRuntimeVariable);
    registerLuaFunction(pLuaState, "SetRuntimeVariable", luaSetRuntimeVariable);
    registerLuaFunction(pLuaState, "GetActiveEventSpellId", luaGetActiveEventSpellId);
    registerLuaFunction(pLuaState, "GetPartyVariable", luaGetPartyVariable);
    registerLuaFunction(pLuaState, "SetPartyVariable", luaSetPartyVariable);
    registerLuaFunction(pLuaState, "GetClassId", luaGetClassId);
    registerLuaFunction(pLuaState, "GetClassName", luaGetClassName);
    registerLuaFunction(pLuaState, "GetClassDisplayName", luaGetClassDisplayName);
    registerLuaFunction(pLuaState, "GetPlayerClass", luaGetPlayerClass);
    registerLuaFunction(pLuaState, "GetPlayerClassName", luaGetPlayerClassName);
    registerLuaFunction(pLuaState, "SetPlayerClass", luaSetPlayerClass);
    registerLuaFunction(pLuaState, "ReportDirective", luaReportDirective);
    registerLuaFunction(pLuaState, "DirectiveState", luaDirectiveState);
    registerLuaFunction(pLuaState, "ReadyDirectives", luaReadyDirectives);
    registerLuaFunction(pLuaState, "UpdateDirectives", luaUpdateDirectives);
    registerLuaFunction(pLuaState, "TakeDirectiveMail", luaTakeDirectiveMail);
    registerLuaFunction(pLuaState, "ReplaceItem", luaReplaceItem);
    registerLuaFunction(pLuaState, "GetClassSkillCap", luaGetClassSkillCap);
    registerLuaFunction(pLuaState, "CanClassLearnSkill", luaCanClassLearnSkill);
    registerLuaFunction(pLuaState, "CanPlayerLearnSkill", luaCanPlayerLearnSkill);
    registerLuaFunction(pLuaState, "GetPlayerSkill", luaGetPlayerSkill);
    registerLuaFunction(pLuaState, "SetPlayerSkill", luaSetPlayerSkill);
    registerLuaFunction(pLuaState, "SetGuardEnemyGroup", luaSetGuardEnemyGroup);
    registerLuaFunction(pLuaState, "SetMonsterRelation", luaSetMonsterRelation);
    registerLuaFunction(pLuaState, "SetLocalMonsterRelation", luaSetMonsterRelation);
    registerLuaFunction(pLuaState, "FaceAnimation", luaFaceAnimation);
    registerLuaFunction(pLuaState, "SetMonsterItem", luaSetMonsterItem);
    registerLuaFunction(pLuaState, "StopDoor", luaStopDoor);
    registerLuaFunction(pLuaState, "CheckItemsCount", luaCheckItemsCount);
    registerLuaFunction(pLuaState, "RemoveItems", luaRemoveItems);
    registerLuaFunction(pLuaState, "Jump", luaJump);
    registerLuaFunction(pLuaState, "PushParty", luaPushParty);
    registerLuaFunction(pLuaState, "IsTotalBountyInRange", luaIsTotalBountyInRange);
    registerLuaFunction(pLuaState, "CanPlayerAct", luaCanPlayerAct);
    registerLuaFunction(pLuaState, "RefundChestArtifacts", luaRefundChestArtifacts);

    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, LuaScopeGlobal);
    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, LuaScopeMap);
    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, LuaScopeCanShowTopic);
    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, "hint");
    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, "house");
    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, "str");
    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, "VarNum");
    lua_newtable(pLuaState);
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::Member0));
    lua_setfield(pLuaState, -2, "Player0");
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::Member1));
    lua_setfield(pLuaState, -2, "Player1");
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::Member2));
    lua_setfield(pLuaState, -2, "Player2");
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::Member3));
    lua_setfield(pLuaState, -2, "Player3");
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::Member4));
    lua_setfield(pLuaState, -2, "Player4");
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::Member5));
    lua_setfield(pLuaState, -2, "Player5");
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::All));
    lua_setfield(pLuaState, -2, "All");
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::Current));
    lua_setfield(pLuaState, -2, "Current");
    lua_setfield(pLuaState, -2, "Players");
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::Current));
    lua_setfield(pLuaState, -2, "CurrentPlayer");
    lua_pushinteger(pLuaState, static_cast<int>(EvtPartySelector::Current));
    lua_setfield(pLuaState, -2, "Player");
    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, "const");

    lua_newtable(pLuaState);
    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, LuaScopeGlobal);
    lua_newtable(pLuaState);
    lua_setfield(pLuaState, -2, LuaScopeMap);
    lua_setfield(pLuaState, -2, "meta");

    lua_setglobal(pLuaState, "evt");

    lua_pushcfunction(pLuaState, luaTranslate);
    lua_setglobal(pLuaState, "tr");
    lua_pushcfunction(pLuaState, luaModText);
    lua_setglobal(pLuaState, "_ModText");
}

void releaseScopeProgram(Engine::LuaStateOwner &lua, LuaScopeProgram &scopeProgram)
{
    for (auto &[eventId, reference] : scopeProgram.handlers)
    {
        (void)eventId;
        lua.releaseRegistryReference(reference);
    }

    for (auto &[topicId, reference] : scopeProgram.canShowTopicHandlers)
    {
        (void)topicId;
        lua.releaseRegistryReference(reference);
    }

    scopeProgram.handlers.clear();
    scopeProgram.canShowTopicHandlers.clear();
    scopeProgram.onLoadEventIds.clear();
    scopeProgram.onLeaveEventIds.clear();
    scopeProgram.npcEnterHookEventIds.clear();
    scopeProgram.npcExitHookEventIds.clear();
    scopeProgram.houseTopicFilterHookEventIds.clear();
    scopeProgram.houseTopicClickHookEventIds.clear();
    scopeProgram.restFoodCostHookEventIds.clear();
    scopeProgram.gameplayActionHookEventIds.clear();
    scopeProgram.mapRefillHookEventIds.clear();
    scopeProgram.mapTransitionHookEventIds.clear();
    scopeProgram.monsterKilledHookEventIds.clear();
    scopeProgram.monsterDamageHookEventIds.clear();
    scopeProgram.chestOpenHookEventIds.clear();
    scopeProgram.inventoryOpenHookEventIds.clear();
    scopeProgram.dialogueTopicHookEventIds.clear();
}

void freezeHandlerTable(
    Engine::LuaStateOwner &lua,
    const char *pTableName,
    std::unordered_map<uint16_t, int> &targetHandlers)
{
    lua_State *pLuaState = lua.state();
    lua_getglobal(pLuaState, "evt");
    lua_getfield(pLuaState, -1, pTableName);

    lua_pushnil(pLuaState);

    while (lua_next(pLuaState, -2) != 0)
    {
        if (lua_isinteger(pLuaState, -2) && lua_isfunction(pLuaState, -1))
        {
            const uint16_t eventId = static_cast<uint16_t>(lua_tointeger(pLuaState, -2));
            targetHandlers[eventId] = lua.createRegistryReference();
        }
        else
        {
            lua_pop(pLuaState, 1);
        }
    }

    lua_pop(pLuaState, 2);
}

std::vector<uint16_t> readMetaEventIdArray(
    Engine::LuaStateOwner &lua,
    std::string_view scopeName,
    const char *pFieldName)
{
    std::vector<uint16_t> eventIds;
    lua_State *pLuaState = lua.state();

    lua_getglobal(pLuaState, "evt");
    lua_getfield(pLuaState, -1, "meta");
    lua_getfield(pLuaState, -1, scopeName == LuaScopeGlobal ? LuaScopeGlobal : LuaScopeMap);
    lua_getfield(pLuaState, -1, pFieldName);

    if (lua_istable(pLuaState, -1))
    {
        const lua_Integer count = luaL_len(pLuaState, -1);

        for (lua_Integer index = 1; index <= count; ++index)
        {
            lua_geti(pLuaState, -1, index);

            if (lua_isinteger(pLuaState, -1))
            {
                const lua_Integer rawEventId = lua_tointeger(pLuaState, -1);

                if (rawEventId > 0 && rawEventId <= std::numeric_limits<uint16_t>::max())
                {
                    eventIds.push_back(static_cast<uint16_t>(rawEventId));
                }
            }

            lua_pop(pLuaState, 1);
        }
    }

    lua_pop(pLuaState, 4);
    return eventIds;
}

LuaScopeProgram buildScopeProgram(
    LuaSessionCache &session,
    const ScriptedEventProgram &program,
    std::string_view scopeName,
    const std::string &chunkName)
{
    LuaScopeProgram scopeProgram = {};
    if (!program.luaSourceText().has_value())
    {
        session.lastError = "scripted event program is missing lua source text";
        return scopeProgram;
    }

    const std::string &chunkText = *program.luaSourceText();
    const std::string resolvedChunkName = program.luaSourceName().has_value() ? *program.luaSourceName() : chunkName;

    if (!session.lua.runChunk(chunkText, resolvedChunkName, session.lastError))
    {
        return scopeProgram;
    }

    // Content mods' scripts, each in its own environment. They all loaded when the program was read; one that fails
    // here all the same is logged and left out, and the game's events go on.
    for (const ModLuaChunk &chunk : program.modChunks())
    {
        if (session.pModSandbox == nullptr)
        {
            session.pModSandbox = std::make_unique<ModLuaSandbox>(session.lua);
            LuaSessionCache *pSession = &session;
            session.pModSandbox->setHandlerEndedCheck(
                [pSession](std::string_view message)
                {
                    const LuaExecutionContext *pContext = pSession->pExecutionContext;
                    return pContext != nullptr && pContext->handlerEndedByScript
                        && message.ends_with(pContext->handlerEndError);
                });
        }

        std::string chunkError;

        if (!session.pModSandbox->runChunk(chunk, program.scope(), chunkError))
        {
            std::cerr << "Mod " << chunk.owner->modId << ": " << chunkError << '\n';
        }
    }

    freezeHandlerTable(session.lua, scopeName == LuaScopeGlobal ? LuaScopeGlobal : LuaScopeMap, scopeProgram.handlers);

    if (scopeName == LuaScopeGlobal)
    {
        freezeHandlerTable(session.lua, LuaScopeCanShowTopic, scopeProgram.canShowTopicHandlers);
    }

    scopeProgram.onLoadEventIds = program.onLoadEventIds();
    scopeProgram.onLeaveEventIds = program.onLeaveEventIds();
    scopeProgram.npcEnterHookEventIds = readMetaEventIdArray(session.lua, scopeName, "npcEnterHooks");
    scopeProgram.npcExitHookEventIds = readMetaEventIdArray(session.lua, scopeName, "npcExitHooks");
    scopeProgram.houseTopicFilterHookEventIds =
        readMetaEventIdArray(session.lua, scopeName, "houseTopicFilterHooks");
    scopeProgram.houseTopicClickHookEventIds =
        readMetaEventIdArray(session.lua, scopeName, "houseTopicClickHooks");
    scopeProgram.restFoodCostHookEventIds = readMetaEventIdArray(session.lua, scopeName, "restFoodCostHooks");
    scopeProgram.gameplayActionHookEventIds = readMetaEventIdArray(session.lua, scopeName, "gameplayActionHooks");
    scopeProgram.mapRefillHookEventIds = readMetaEventIdArray(session.lua, scopeName, "mapRefillHooks");
    scopeProgram.mapTransitionHookEventIds = readMetaEventIdArray(session.lua, scopeName, "mapTransitionHooks");
    scopeProgram.monsterKilledHookEventIds = readMetaEventIdArray(session.lua, scopeName, "monsterKilledHooks");
    scopeProgram.monsterDamageHookEventIds = readMetaEventIdArray(session.lua, scopeName, "monsterDamageHooks");
    scopeProgram.chestOpenHookEventIds = readMetaEventIdArray(session.lua, scopeName, "chestOpenHooks");
    scopeProgram.inventoryOpenHookEventIds = readMetaEventIdArray(session.lua, scopeName, "inventoryOpenHooks");
    for (size_t i = 0; i < ModHookNames.size(); ++i)
    {
        if (!program.observes(ModHook(i)))
        {
            continue;
        }
        scopeProgram.modHooks[i] = readMetaEventIdArray(session.lua, scopeName, ModHookNames[i]);
        lua_State *pState = session.lua.state();
        lua_getglobal(pState, "evt");
        lua_getfield(pState, -1, "meta");
        lua_getfield(pState, -1, scopeName == LuaScopeGlobal ? LuaScopeGlobal : LuaScopeMap);
        lua_getfield(pState, -1, "gameplayFilters");
        for (uint16_t id : scopeProgram.modHooks[i])
        {
            lua_geti(pState, -1, id);
            GameplayFilter &filter = scopeProgram.filters[id];
            lua_pushnil(pState);
            while (lua_next(pState, -2))
            {
                const char *pName = lua_tostring(pState, -2);
                if (lua_type(pState, -1) == LUA_TSTRING)
                {
                    filter.strings[pName] = lua_tostring(pState, -1);
                }
                else
                {
                    filter.numbers[pName] = lua_isboolean(pState, -1)
                        ? lua_toboolean(pState, -1) : lua_tointeger(pState, -1);
                }
                lua_pop(pState, 1);
            }
            lua_pop(pState, 1);
        }
        lua_pop(pState, 4);
    }
    scopeProgram.dialogueTopicHookEventIds = readMetaEventIdArray(session.lua, scopeName, "dialogueTopicHooks");

    return scopeProgram;
}

bool ensureLuaSession(
    const EventRuntime &eventRuntime,
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram)
{
    const ScriptedEventProgram *pLocalProgram = localProgram ? &*localProgram : nullptr;
    const ScriptedEventProgram *pGlobalProgram = globalProgram ? &*globalProgram : nullptr;
    const uint64_t localProgramCacheId = localProgram ? localProgram->cacheId() : 0;
    const uint64_t globalProgramCacheId = globalProgram ? globalProgram->cacheId() : 0;

    if (eventRuntime.m_luaSessionCache != nullptr
        && eventRuntime.m_pCachedLocalProgram == pLocalProgram
        && eventRuntime.m_pCachedGlobalProgram == pGlobalProgram
        && eventRuntime.m_cachedLocalProgramCacheId == localProgramCacheId
        && eventRuntime.m_cachedGlobalProgramCacheId == globalProgramCacheId)
    {
        return true;
    }

    eventRuntime.m_luaSessionCache.reset();
    eventRuntime.m_pCachedLocalProgram = nullptr;
    eventRuntime.m_pCachedGlobalProgram = nullptr;
    eventRuntime.m_cachedLocalProgramCacheId = 0;
    eventRuntime.m_cachedGlobalProgramCacheId = 0;

    auto session = std::make_unique<LuaSessionCache>();

    if (!session->lua.isValid())
    {
        return false;
    }

    session->lua.openEventLibraries();
    registerEventBindings(*session);

    lua_State *pLuaState = session->lua.state();
    lua_pushlightuserdata(pLuaState, &LuaSessionRegistryKey);
    lua_pushlightuserdata(pLuaState, session.get());
    lua_rawset(pLuaState, LUA_REGISTRYINDEX);

    if (globalProgram)
    {
        session->globalScope = buildScopeProgram(*session, *globalProgram, LuaScopeGlobal, "@Global.lua");

        if (session->lastError)
        {
            return false;
        }
    }

    if (localProgram)
    {
        session->localScope = buildScopeProgram(*session, *localProgram, LuaScopeMap, "@Local.lua");

        if (session->lastError)
        {
            return false;
        }
    }

    eventRuntime.m_pCachedLocalProgram = pLocalProgram;
    eventRuntime.m_pCachedGlobalProgram = pGlobalProgram;
    eventRuntime.m_cachedLocalProgramCacheId = localProgramCacheId;
    eventRuntime.m_cachedGlobalProgramCacheId = globalProgramCacheId;
    eventRuntime.m_luaSessionCache = std::move(session);
    return true;
}

bool invokeLuaHandler(
    const EventRuntime &eventRuntime,
    int handlerReference,
    LuaExecutionContext &executionContext,
    std::optional<uint8_t> continueStep = std::nullopt,
    std::optional<bool> *pBooleanResult = nullptr,
    std::string *pTextResult = nullptr)
{
    if (eventRuntime.m_luaSessionCache == nullptr)
    {
        return false;
    }

    LuaSessionCache &session = *eventRuntime.m_luaSessionCache;
    // A handler may run another one from inside (evt.KillMapActor running the map's kill hook): the outer one keeps
    // its context when the inner one returns.
    LuaExecutionContext *pOuterExecutionContext = session.pExecutionContext;
    session.pExecutionContext = &executionContext;
    lua_State *pLuaState = session.lua.state();
    session.lua.pushRegistryReference(handlerReference);
    executionContext.initialMessageCount =
        executionContext.pRuntimeState != nullptr ? executionContext.pRuntimeState->messages.size() : 0u;
    // The experience this handler awards and the status texts it shows, for the "+N experience" line below; an outer
    // handler keeps its own count.
    EventRuntimeState *pAwardState = executionContext.pRuntimeState;
    const size_t statusMessageBegin = pAwardState != nullptr ? pAwardState->statusMessages.size() : 0u;
    const int64_t outerExperienceAward =
        pAwardState != nullptr ? std::exchange(pAwardState->handlerExperienceAward, 0) : 0;
    EventRuntimeState::HandlerGifts outerGifts;

    if (pAwardState != nullptr)
    {
        std::swap(outerGifts, pAwardState->handlerGifts);
    }

    const auto finishExperienceAward =
        [pAwardState, statusMessageBegin, outerExperienceAward]()
        {
            if (pAwardState == nullptr)
            {
                return;
            }

            // An event that says what it gave (most MM6-MM8 wells and quests) keeps its own text (OY-489).
            if (pAwardState->handlerExperienceAward > 0 && pAwardState->statusMessages.size() == statusMessageBegin)
            {
                pAwardState->statusMessages.push_back(
                    Engine::tr("+{experience} experience", {{"experience", pAwardState->handlerExperienceAward}}));
            }

            pAwardState->handlerExperienceAward = outerExperienceAward;
        };

    if (continueStep)
    {
        lua_pushinteger(pLuaState, *continueStep);
    }

    std::optional<std::string> errorMessage;
    executionContext.handlerEndedByScript = false;

    // The game's handler, run from inside a mod's (a kill hook a mod's evt call set off), speaks as the game; a mod's
    // handler takes its mod's place again inside.
    if (session.pModSandbox != nullptr)
    {
        session.pModSandbox->enterGameCode();
    }

    // A volley may invoke many handlers. Never reset a nested call's shared instruction count.
    const bool gameplayCallback = !pOuterExecutionContext && pAwardState && pAwardState->activeHookContext
        && pAwardState->activeHookContext->kind == EventRuntimeHookKind::ModGameplay;
    if (gameplayCallback)
    {
        session.lua.setInstructionBudget(20000);
    }
    // The journal tells a finished quest from a dropped one by the topic event that cleared it.
    CampaignState *pCampaign = executionContext.pParty != nullptr ? &executionContext.pParty->campaign() : nullptr;
    const uint32_t outerTopicEvent = pCampaign != nullptr
        ? pCampaign->setRunningTopicEvent(executionContext.executingGlobalHandler ? executionContext.currentEventId : 0)
        : 0;
    const bool ok = session.lua.call(continueStep ? 1 : 0, pBooleanResult != nullptr ? 2 : 0, errorMessage);

    if (pCampaign != nullptr)
    {
        pCampaign->setRunningTopicEvent(outerTopicEvent);
    }

    if (gameplayCallback)
    {
        session.lua.setInstructionBudget(Engine::LuaStateOwner::EventInstructionBudget);
    }

    if (session.pModSandbox != nullptr)
    {
        executionContext.modHandlerFailed = !session.pModSandbox->leaveGameCode();
    }

    session.pExecutionContext = pOuterExecutionContext;
    finishExperienceAward();

    if (pAwardState != nullptr)
    {
        if (executionContext.pParty != nullptr)
        {
            shareHandlerGifts(*pAwardState, *executionContext.pParty);
        }

        std::swap(outerGifts, pAwardState->handlerGifts);
    }

    if (!ok && executionContext.handlerEndedByScript)
    {
        // Preserve the chest refusal for the world without signalling completion to observers.
        return true;
    }

    if (!ok)
    {
        // A runtime error in an event handler (a click, a timer, a hook) ends that handler only; say where it was.
        const std::string mapFileName =
            executionContext.pRuntimeState != nullptr ? executionContext.pRuntimeState->mapFileName : "?";
        const std::string logged = "Lua event error: map " + mapFileName
            + " event " + std::to_string(executionContext.currentEventId) + ": "
            + errorMessage.value_or("unknown error");

        if (logged != session.lastLoggedError)
        {
            std::cerr << logged << '\n';
            session.lastLoggedError = logged;
        }

        session.lastError = errorMessage;
        return false;
    }

    if (pBooleanResult != nullptr)
    {
        *pBooleanResult = lua_toboolean(pLuaState, -2) != 0;

        if (pTextResult != nullptr && lua_type(pLuaState, -1) == LUA_TSTRING)
        {
            *pTextResult = lua_tostring(pLuaState, -1);
        }

        lua_pop(pLuaState, 2);
    }

    return true;
}
}

void IGameplayWorldRuntime::configureModHooks(const std::optional<ScriptedEventProgram> &local,
    const std::optional<ScriptedEventProgram> &global, Party &party, EventRuntime &runtime)
{
    for (size_t i = 0; i < m_modHooks.size(); ++i)
    {
        m_modHooks[i] = (local && local->observes(ModHook(i))) || (global && global->observes(ModHook(i)));
    }
    // Build the scene's Lua session during loading, before the first hit or burst of projectiles.
    if (observesDamage())
    {
        ensureLuaSession(runtime, local, global);
    }
    party.observeEquipment(observes(ModHook::EquipmentChanged));
}

bool EventRuntimeState::hasFacetInvisibleOverride(uint32_t faceId) const
{
    if (facetSetMasks.empty() && facetClearMasks.empty())
    {
        return false;
    }

    if (facetInvisibleOverrideCacheRevision != outdoorSurfaceRevision
        || facetInvisibleOverrideCacheSetSize != facetSetMasks.size()
        || facetInvisibleOverrideCacheClearSize != facetClearMasks.size())
    {
        const uint32_t maxSetId = maxFacetOverrideId(facetSetMasks);
        const uint32_t maxClearId = maxFacetOverrideId(facetClearMasks);
        const uint32_t maxId = std::max(maxSetId, maxClearId);

        facetInvisibleOverrideCache.assign(static_cast<size_t>(maxId) + 1u, 0u);

        for (const std::pair<const uint32_t, uint32_t> &entry : facetSetMasks)
        {
            if ((entry.second & faceAttributeBit(FaceAttribute::Invisible)) != 0)
            {
                facetInvisibleOverrideCache[entry.first] = 1u;
            }
        }

        for (const std::pair<const uint32_t, uint32_t> &entry : facetClearMasks)
        {
            if ((entry.second & faceAttributeBit(FaceAttribute::Invisible)) != 0
                && entry.first < facetInvisibleOverrideCache.size())
            {
                facetInvisibleOverrideCache[entry.first] = 0u;
            }
        }

        facetInvisibleOverrideCacheRevision = outdoorSurfaceRevision;
        facetInvisibleOverrideCacheSetSize = facetSetMasks.size();
        facetInvisibleOverrideCacheClearSize = facetClearMasks.size();
    }

    return faceId < facetInvisibleOverrideCache.size() && facetInvisibleOverrideCache[faceId] != 0u;
}

void clearTransientEventRuntimeState(EventRuntimeState &runtimeState)
{
    runtimeState.actorHostilityRequests.clear();
    runtimeState.pendingModEvents.clear();
    runtimeState.actorGroupHostilityRequests.clear();
    runtimeState.dialogueState = {};
    runtimeState.activeDecorationContext.reset();
    runtimeState.activeHookContext.reset();
    runtimeState.messages.clear();
    runtimeState.statusMessages.clear();
    runtimeState.statusMessageSeconds.clear();
    runtimeState.openedChestIds.clear();
    runtimeState.openedChestRequests.clear();
    runtimeState.activeEventOpenedByTelekinesis = false;
    runtimeState.activeEventSpellId = 0;
    runtimeState.grantedItems.clear();
    runtimeState.grantedItemIds.clear();
    runtimeState.clearHeldItemRequest = false;
    runtimeState.takenHeldItemId = 0;
    runtimeState.removedItemIds.clear();
    runtimeState.grantedAwardIds.clear();
    runtimeState.removedAwardIds.clear();
    runtimeState.portraitFxRequests.clear();
    runtimeState.spellFxRequests.clear();
    runtimeState.pendingDialogueContext.reset();
    runtimeState.pendingMapMove.reset();
    runtimeState.pendingMovie.reset();
    runtimeState.pendingRosterRecruit.reset();
    runtimeState.pendingCinematic.reset();
    runtimeState.pendingCinematicSkip = false;
    runtimeState.cameraShakeRequests.clear();
    runtimeState.lightningFlashRequests.clear();
    runtimeState.pendingReturnToMainMenu = false;
    runtimeState.pendingDimensionDoorOverlay = false;
    runtimeState.pendingTownPortalOverlay = false;
    runtimeState.pendingInputPrompt.reset();
    runtimeState.pendingArcomageGame.reset();
    runtimeState.pendingSounds.clear();
    runtimeState.lastAffectedMechanismIds.clear();
    runtimeState.lastActivationResult.reset();
}

void keepTransientEventRuntimeState(EventRuntimeState &runtimeState, const EventRuntimeState &source)
{
    // The fields clearTransientEventRuntimeState clears, one for one.
    runtimeState.actorHostilityRequests = source.actorHostilityRequests;
    runtimeState.pendingModEvents = source.pendingModEvents;
    runtimeState.actorGroupHostilityRequests = source.actorGroupHostilityRequests;
    runtimeState.dialogueState = source.dialogueState;
    runtimeState.activeDecorationContext = source.activeDecorationContext;
    runtimeState.activeHookContext = source.activeHookContext;
    runtimeState.messages = source.messages;
    runtimeState.statusMessages = source.statusMessages;
    runtimeState.statusMessageSeconds = source.statusMessageSeconds;
    runtimeState.openedChestIds = source.openedChestIds;
    runtimeState.openedChestRequests = source.openedChestRequests;
    runtimeState.activeEventOpenedByTelekinesis = source.activeEventOpenedByTelekinesis;
    runtimeState.activeEventSpellId = source.activeEventSpellId;
    runtimeState.grantedItems = source.grantedItems;
    runtimeState.grantedItemIds = source.grantedItemIds;
    runtimeState.clearHeldItemRequest = source.clearHeldItemRequest;
    runtimeState.takenHeldItemId = source.takenHeldItemId;
    runtimeState.removedItemIds = source.removedItemIds;
    runtimeState.grantedAwardIds = source.grantedAwardIds;
    runtimeState.removedAwardIds = source.removedAwardIds;
    runtimeState.portraitFxRequests = source.portraitFxRequests;
    runtimeState.spellFxRequests = source.spellFxRequests;
    runtimeState.pendingDialogueContext = source.pendingDialogueContext;
    runtimeState.pendingMapMove = source.pendingMapMove;
    runtimeState.pendingMovie = source.pendingMovie;
    runtimeState.pendingRosterRecruit = source.pendingRosterRecruit;
    runtimeState.pendingCinematic = source.pendingCinematic;
    runtimeState.pendingCinematicSkip = source.pendingCinematicSkip;
    runtimeState.cameraShakeRequests = source.cameraShakeRequests;
    runtimeState.lightningFlashRequests = source.lightningFlashRequests;
    runtimeState.pendingReturnToMainMenu = source.pendingReturnToMainMenu;
    runtimeState.pendingDimensionDoorOverlay = source.pendingDimensionDoorOverlay;
    runtimeState.pendingTownPortalOverlay = source.pendingTownPortalOverlay;
    runtimeState.pendingInputPrompt = source.pendingInputPrompt;
    runtimeState.pendingArcomageGame = source.pendingArcomageGame;
    runtimeState.pendingSounds = source.pendingSounds;
    runtimeState.lastAffectedMechanismIds = source.lastAffectedMechanismIds;
    runtimeState.lastActivationResult = source.lastActivationResult;
}

void swapTransientEventRuntimeState(EventRuntimeState &first, EventRuntimeState &second)
{
    // The fields clearTransientEventRuntimeState clears, one for one.
    std::swap(first.actorHostilityRequests, second.actorHostilityRequests);
    std::swap(first.pendingModEvents, second.pendingModEvents);
    std::swap(first.actorGroupHostilityRequests, second.actorGroupHostilityRequests);
    std::swap(first.dialogueState, second.dialogueState);
    std::swap(first.activeDecorationContext, second.activeDecorationContext);
    std::swap(first.activeHookContext, second.activeHookContext);
    std::swap(first.messages, second.messages);
    std::swap(first.statusMessages, second.statusMessages);
    std::swap(first.statusMessageSeconds, second.statusMessageSeconds);
    std::swap(first.openedChestIds, second.openedChestIds);
    std::swap(first.openedChestRequests, second.openedChestRequests);
    std::swap(first.activeEventOpenedByTelekinesis, second.activeEventOpenedByTelekinesis);
    std::swap(first.activeEventSpellId, second.activeEventSpellId);
    std::swap(first.grantedItems, second.grantedItems);
    std::swap(first.grantedItemIds, second.grantedItemIds);
    std::swap(first.clearHeldItemRequest, second.clearHeldItemRequest);
    std::swap(first.takenHeldItemId, second.takenHeldItemId);
    std::swap(first.removedItemIds, second.removedItemIds);
    std::swap(first.grantedAwardIds, second.grantedAwardIds);
    std::swap(first.removedAwardIds, second.removedAwardIds);
    std::swap(first.portraitFxRequests, second.portraitFxRequests);
    std::swap(first.spellFxRequests, second.spellFxRequests);
    std::swap(first.pendingDialogueContext, second.pendingDialogueContext);
    std::swap(first.pendingMapMove, second.pendingMapMove);
    std::swap(first.pendingMovie, second.pendingMovie);
    std::swap(first.pendingRosterRecruit, second.pendingRosterRecruit);
    std::swap(first.pendingCinematic, second.pendingCinematic);
    std::swap(first.pendingCinematicSkip, second.pendingCinematicSkip);
    std::swap(first.cameraShakeRequests, second.cameraShakeRequests);
    std::swap(first.lightningFlashRequests, second.lightningFlashRequests);
    std::swap(first.pendingReturnToMainMenu, second.pendingReturnToMainMenu);
    std::swap(first.pendingDimensionDoorOverlay, second.pendingDimensionDoorOverlay);
    std::swap(first.pendingTownPortalOverlay, second.pendingTownPortalOverlay);
    std::swap(first.pendingInputPrompt, second.pendingInputPrompt);
    std::swap(first.pendingArcomageGame, second.pendingArcomageGame);
    std::swap(first.pendingSounds, second.pendingSounds);
    std::swap(first.lastAffectedMechanismIds, second.lastAffectedMechanismIds);
    std::swap(first.lastActivationResult, second.lastActivationResult);
}

float statusMessageSeconds(const EventRuntimeState &runtimeState, size_t index)
{
    if (index < runtimeState.statusMessageSeconds.size() && runtimeState.statusMessageSeconds[index] > 0.0f)
    {
        return runtimeState.statusMessageSeconds[index];
    }

    return DefaultStatusMessageSeconds;
}

std::vector<uint32_t> consumeOpenedChestIds(EventRuntimeState &runtimeState)
{
    std::vector<uint32_t> openedChestIds = runtimeState.openedChestIds;
    runtimeState.openedChestIds.clear();
    runtimeState.openedChestRequests.clear();
    return openedChestIds;
}

std::vector<EventRuntimeState::OpenedChestRequest> consumeOpenedChestRequests(EventRuntimeState &runtimeState)
{
    std::vector<EventRuntimeState::OpenedChestRequest> requests = runtimeState.openedChestRequests;

    if (requests.empty())
    {
        requests.reserve(runtimeState.openedChestIds.size());

        for (uint32_t chestId : runtimeState.openedChestIds)
        {
            requests.push_back(
                EventRuntimeState::OpenedChestRequest{
                    .chestId = chestId,
                    .openedByTelekinesis = false,
                });
        }
    }

    runtimeState.openedChestIds.clear();
    runtimeState.openedChestRequests.clear();
    return requests;
}

std::optional<int32_t> forwardHistoryEntryTime(uint32_t continentId, uint32_t historyId)
{
    // The opening history entries are known from the start of the game.
    if (historyId == 1 && (continentId == DefaultHistoryContinentId || continentId == Mm7HistoryContinentId))
    {
        return 1;
    }

    if (historyId == 2 && continentId == Mm7HistoryContinentId)
    {
        return 2;
    }

    return std::nullopt;
}

uint32_t normalizedHistoryContinentId(uint32_t continentId)
{
    return normalizedHistoryContinent(continentId);
}

void setActiveHistoryContinent(EventRuntimeState &runtimeState, uint32_t continentId)
{
    runtimeState.activeHistoryContinentId = normalizedHistoryContinent(continentId);
    mutableHistoryEventTimesForActiveContinent(runtimeState);
    seedForwardHistoryEntries(runtimeState);
}

const std::unordered_map<uint32_t, int32_t> &historyEventTimesForActiveContinent(
    const EventRuntimeState &runtimeState)
{
    return historyEventTimesForContinent(runtimeState, runtimeState.activeHistoryContinentId);
}

EventRuntime::EventRuntime(const HouseTable *pHouseTable, const NpcDialogTable *pNpcDialogTable)
    : m_pHouseTable(pHouseTable)
    , m_pNpcDialogTable(pNpcDialogTable)
{
}

EventRuntime::~EventRuntime() = default;
EventRuntime::EventRuntime(EventRuntime &&other) noexcept = default;
EventRuntime &EventRuntime::operator=(EventRuntime &&other) noexcept = default;

void EventRuntime::bindHouseTable(const HouseTable *pHouseTable)
{
    m_pHouseTable = pHouseTable;
}

const HouseTable *EventRuntime::houseTable() const
{
    return m_pHouseTable;
}

void EventRuntime::bindNpcDialogTable(const NpcDialogTable *pNpcDialogTable)
{
    m_pNpcDialogTable = pNpcDialogTable;
}

const NpcDialogTable *EventRuntime::npcDialogTable() const
{
    return m_pNpcDialogTable;
}

uint32_t EventRuntime::outdoorModelFacetTextureOverrideKey(uint32_t modelIndex, uint32_t faceIndex)
{
    return (modelIndex << 16) | (faceIndex & 0xFFFFu);
}

uint32_t EventRuntime::indoorFaceReferenceKey(uint32_t faceIndex)
{
    return 0x80000000u | faceIndex;
}

uint32_t EventRuntime::monsterRelationOverrideKey(uint32_t leftMonsterId, uint32_t rightMonsterId)
{
    return GameplayActorService::relationOverrideKey(leftMonsterId, rightMonsterId);
}

uint64_t EventRuntime::transportRouteOverrideKey(uint32_t houseId, uint32_t routeIndex)
{
    return (static_cast<uint64_t>(houseId) << 32) | routeIndex;
}

void EventRuntime::initializeMapRuntimeState(
    const std::optional<MapDeltaData> &mapDeltaData,
    EventRuntimeState &runtimeState
) const
{
    const std::unordered_map<std::string, int32_t> namedGlobalVars = runtimeState.namedGlobalVars;
    runtimeState = {};
    runtimeState.namedGlobalVars = namedGlobalVars;

    if (mapDeltaData)
    {
        runtimeState.processedMapRespawnCount = mapDeltaData->locationInfo.respawnCount;
        runtimeState.currentLocationReputation = mapDeltaData->locationInfo.reputation;
        runtimeState.decorVars = mapDeltaData->eventVariables.decorVars;

        for (const MapDeltaDoor &door : mapDeltaData->doors)
        {
            RuntimeMechanismState runtimeMechanism = {};
            initializeRuntimeMechanismStateFromDoor(door, runtimeMechanism);
            runtimeState.mechanisms[door.doorId] = runtimeMechanism;
        }

        for (size_t mapVarIndex = 0; mapVarIndex < mapDeltaData->eventVariables.mapVars.size(); ++mapVarIndex)
        {
            runtimeState.mapVars[mapVarIndex] = mapDeltaData->eventVariables.mapVars[mapVarIndex];
        }
    }
}

bool EventRuntime::buildOnLoadState(
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram,
    const std::optional<MapDeltaData> &mapDeltaData,
    EventRuntimeState &runtimeState,
    Party *pParty,
    ISceneEventContext *pSceneEventContext
) const
{
    initializeMapRuntimeState(mapDeltaData, runtimeState);

    return executeOnLoadEvents(localProgram, globalProgram, runtimeState, pParty, pSceneEventContext);
}

bool EventRuntime::executeOnLoadEvents(
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram,
    EventRuntimeState &runtimeState,
    Party *pParty,
    ISceneEventContext *pSceneEventContext
) const
{
    if (!ensureLuaSession(*this, localProgram, globalProgram))
    {
        return false;
    }

    if (m_luaSessionCache == nullptr)
    {
        return true;
    }

    LuaExecutionContext executionContext = {};
    executionContext.pEventRuntime = this;
    executionContext.pRuntimeState = &runtimeState;
    executionContext.pParty = pParty;
    executionContext.pSceneEventContext = pSceneEventContext;
    // Some maps queue first-entry UI from an early on-load handler and run setup handlers afterwards.
    executionContext.preservePendingOutputsOnBegin = true;

    for (uint16_t eventId : m_luaSessionCache->globalScope.onLoadEventIds)
    {
        const auto iterator = m_luaSessionCache->globalScope.handlers.find(eventId);

        if (iterator == m_luaSessionCache->globalScope.handlers.end())
        {
            continue;
        }

        executionContext.currentEventId = eventId;
        executionContext.executingGlobalHandler = true;

        if (invokeLuaHandler(*this, iterator->second, executionContext))
        {
            ++runtimeState.globalOnLoadEventsExecuted;
            GAMEPLAY_DEBUG_TRACE(
                std::string("event_onload_executed")
                + " map=\"" + runtimeState.mapFileName + "\""
                + " scope=global"
                + " event_id=" + std::to_string(eventId)
                + " local_count=" + std::to_string(runtimeState.localOnLoadEventsExecuted)
                + " global_count=" + std::to_string(runtimeState.globalOnLoadEventsExecuted)
                + " sprite_overrides=" + std::to_string(runtimeState.spriteOverrides.size()));
        }
    }

    for (uint16_t eventId : m_luaSessionCache->localScope.onLoadEventIds)
    {
        const auto iterator = m_luaSessionCache->localScope.handlers.find(eventId);

        if (iterator == m_luaSessionCache->localScope.handlers.end())
        {
            continue;
        }

        executionContext.currentEventId = eventId;
        executionContext.executingGlobalHandler = false;

        if (invokeLuaHandler(*this, iterator->second, executionContext))
        {
            ++runtimeState.localOnLoadEventsExecuted;
            GAMEPLAY_DEBUG_TRACE(
                std::string("event_onload_executed")
                + " map=\"" + runtimeState.mapFileName + "\""
                + " scope=local"
                + " event_id=" + std::to_string(eventId)
                + " local_count=" + std::to_string(runtimeState.localOnLoadEventsExecuted)
                + " global_count=" + std::to_string(runtimeState.globalOnLoadEventsExecuted)
                + " sprite_overrides=" + std::to_string(runtimeState.spriteOverrides.size()));
        }
    }

    // The map hooks the load handlers asked for (evt.CallMapHook) run now, in the same session. A world runtime runs
    // them after an event only once its view and programs are bound, which an outdoor map's are not while it loads:
    // a hook asked for on load never ran (Hesper's Crown, hiding Vharakesh's shield dome on every load).
    constexpr size_t MaxLoadHookRuns = 64;
    size_t hookRuns = 0;

    while (!runtimeState.mapHookRequests.empty() && localProgram && hookRuns < MaxLoadHookRuns)
    {
        std::vector<std::string> requests;
        requests.swap(runtimeState.mapHookRequests);

        for (const std::string &name : requests)
        {
            const std::optional<uint16_t> eventId = localProgram->findEventByTitle("hook:" + name);

            if (!eventId || hookRuns >= MaxLoadHookRuns)
            {
                continue;
            }

            const auto iterator = m_luaSessionCache->localScope.handlers.find(*eventId);

            if (iterator == m_luaSessionCache->localScope.handlers.end())
            {
                continue;
            }

            ++hookRuns;
            executionContext.currentEventId = *eventId;
            executionContext.executingGlobalHandler = false;
            invokeLuaHandler(*this, iterator->second, executionContext);
        }
    }

    return true;
}

bool EventRuntime::executeOnLeaveEvents(
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram,
    EventRuntimeState &runtimeState,
    Party *pParty,
    ISceneEventContext *pSceneEventContext
) const
{
    if ((!localProgram && !globalProgram) || !ensureLuaSession(*this, localProgram, globalProgram)
        || m_luaSessionCache == nullptr)
    {
        return false;
    }

    LuaExecutionContext executionContext = {};
    executionContext.pEventRuntime = this;
    executionContext.pRuntimeState = &runtimeState;
    executionContext.pParty = pParty;
    executionContext.pSceneEventContext = pSceneEventContext;

    bool executedAny = false;

    // The global program's leave events (content mods' map_leave observers in global scripts), then the map's, as
    // on load.
    for (const LuaScopeProgram *pScope : {&m_luaSessionCache->globalScope, &m_luaSessionCache->localScope})
    {
        for (uint16_t eventId : pScope->onLeaveEventIds)
        {
            const auto iterator = pScope->handlers.find(eventId);

            if (iterator == pScope->handlers.end())
            {
                continue;
            }

            executionContext.currentEventId = eventId;
            executionContext.executingGlobalHandler = pScope == &m_luaSessionCache->globalScope;

            if (invokeLuaHandler(*this, iterator->second, executionContext))
            {
                executedAny = true;
            }
        }
    }

    return executedAny;
}

bool EventRuntime::validateProgramBindings(
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram,
    EventRuntimeBindingReport &report
) const
{
    report = {};

    if (!ensureLuaSession(*this, localProgram, globalProgram))
    {
        if (m_luaSessionCache != nullptr && m_luaSessionCache->lastError.has_value())
        {
            report.errorMessage = *m_luaSessionCache->lastError;
        }

        return false;
    }

    if (m_luaSessionCache == nullptr)
    {
        return true;
    }

    if (localProgram)
    {
        report.localEventCount = localProgram->eventIds().size();
        report.localHandlerCount = m_luaSessionCache->localScope.handlers.size();

        for (uint16_t eventId : localProgram->eventIds())
        {
            if (!m_luaSessionCache->localScope.handlers.contains(eventId))
            {
                report.missingLocalHandlerEventIds.push_back(eventId);
            }
        }
    }

    if (globalProgram)
    {
        report.globalEventCount = globalProgram->eventIds().size();
        report.globalHandlerCount = m_luaSessionCache->globalScope.handlers.size();
        report.canShowTopicHandlerCount = m_luaSessionCache->globalScope.canShowTopicHandlers.size();

        for (uint16_t eventId : globalProgram->eventIds())
        {
            if (!m_luaSessionCache->globalScope.handlers.contains(eventId))
            {
                report.missingGlobalHandlerEventIds.push_back(eventId);
            }
        }

        report.canShowTopicEventCount = globalProgram->canShowTopicEventIds().size();

        for (uint16_t topicId : globalProgram->canShowTopicEventIds())
        {
            if (!m_luaSessionCache->globalScope.canShowTopicHandlers.contains(topicId))
            {
                report.missingCanShowTopicEventIds.push_back(topicId);
            }
        }
    }

    return report.missingLocalHandlerEventIds.empty()
        && report.missingGlobalHandlerEventIds.empty()
        && report.missingCanShowTopicEventIds.empty();
}

void executeOpenedChestHooks(
    const EventRuntime &eventRuntime,
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram,
    size_t openedChestBeginIndex,
    EventRuntimeState &runtimeState,
    Party *pParty,
    ISceneEventContext *pSceneEventContext)
{
    const size_t openedChestEndIndex = runtimeState.openedChestIds.size();

    if (openedChestBeginIndex >= openedChestEndIndex)
    {
        return;
    }

    const std::optional<EventRuntimeState::ActiveHookContext> previousHookContext = runtimeState.activeHookContext;

    for (size_t openedChestIndex = openedChestBeginIndex; openedChestIndex < openedChestEndIndex; ++openedChestIndex)
    {
        EventRuntimeState::ActiveHookContext hookContext = {};
        hookContext.kind = EventRuntimeHookKind::ChestOpen;
        hookContext.chestId = runtimeState.openedChestIds[openedChestIndex];
        hookContext.heldItemId = pParty != nullptr ? pParty->heldItemIdForQueries() : 0;
        runtimeState.activeHookContext = std::move(hookContext);
        eventRuntime.executeHooks(
            localProgram,
            globalProgram,
            EventRuntimeHookKind::ChestOpen,
            runtimeState,
            pParty,
            pSceneEventContext);
    }

    runtimeState.activeHookContext = previousHookContext;
}

void notifyEventCompleted(const EventRuntime &runtime, const std::optional<ScriptedEventProgram> &local,
    const std::optional<ScriptedEventProgram> &global, uint16_t id, bool globalScope, LuaExecutionContext &execution)
{
    if (!(local && local->observes(ModHook::EventCompleted)) && !(global && global->observes(ModHook::EventCompleted)))
    {
        return;
    }
    EventRuntimeState &state = *execution.pRuntimeState;
    if (execution.modHandlerFailed || execution.handlerEndedByScript || state.pendingInputPrompt
        || (id >= ModLuaObserverEventFirst && id <= ModLuaObserverEventLast))
    {
        return;
    }
    auto outer = std::move(state.activeHookContext);
    auto &context = state.activeHookContext.emplace();
    context.kind = EventRuntimeHookKind::ModGameplay;
    context.gameplay.hook = ModHook::EventCompleted;
    context.gameplay.event = id;
    context.gameplay.global = globalScope;
    runtime.executeHooks(local, global, context.kind, state, execution.pParty, execution.pSceneEventContext);
    state.activeHookContext = std::move(outer);
}

bool EventRuntime::executeEventById(
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram,
    uint16_t eventId,
    EventRuntimeState &runtimeState,
    Party *pParty,
    ISceneEventContext *pSceneEventContext,
    std::optional<uint8_t> continueStep,
    bool allowGlobalFallback,
    std::optional<ScriptedEventScope> requiredScope,
    bool preservePendingOutputsOnBegin
) const
{
    if (eventId == 0)
    {
        return false;
    }

    if (!ensureLuaSession(*this, localProgram, globalProgram) || m_luaSessionCache == nullptr)
    {
        return false;
    }

    LuaExecutionContext executionContext = {};
    executionContext.pEventRuntime = this;
    executionContext.pRuntimeState = &runtimeState;
    executionContext.pParty = pParty;
    executionContext.pSceneEventContext = pSceneEventContext;
    executionContext.currentEventId = eventId;
    executionContext.preservePendingOutputsOnBegin = preservePendingOutputsOnBegin;

    const bool allowLocalScope = !requiredScope || *requiredScope == ScriptedEventScope::Map;
    const bool allowGlobalScope = !requiredScope || *requiredScope == ScriptedEventScope::Global;
    const auto localIterator = m_luaSessionCache->localScope.handlers.find(eventId);

    if (allowLocalScope && localIterator != m_luaSessionCache->localScope.handlers.end())
    {
        const size_t openedChestBeginIndex = runtimeState.openedChestIds.size();
        GAMEPLAY_DEBUG_TRACE(
            "lua_event_execute map=\"" + runtimeState.mapFileName + "\""
            + " scope=\"local\""
            + " event_id=" + std::to_string(eventId)
            + " continue_step="
            + (continueStep.has_value() ? std::to_string(*continueStep) : std::string("none")));
        const bool invoked = invokeLuaHandler(*this, localIterator->second, executionContext, continueStep);

        if (invoked)
        {
            notifyEventCompleted(*this, localProgram, globalProgram, eventId,
                executionContext.executingGlobalHandler, executionContext);
            executeOpenedChestHooks(
                *this,
                localProgram,
                globalProgram,
                openedChestBeginIndex,
                runtimeState,
                pParty,
                pSceneEventContext);
        }

        return invoked;
    }

    if (allowLocalScope && localProgram && localProgram->isHintOnlyEvent(eventId))
    {
        return true;
    }

    if (!allowGlobalFallback || !allowGlobalScope)
    {
        return false;
    }

    const auto globalIterator = m_luaSessionCache->globalScope.handlers.find(eventId);

    if (globalIterator != m_luaSessionCache->globalScope.handlers.end())
    {
        executionContext.executingGlobalHandler = true;
        const size_t openedChestBeginIndex = runtimeState.openedChestIds.size();
        GAMEPLAY_DEBUG_TRACE(
            "lua_event_execute map=\"" + runtimeState.mapFileName + "\""
            + " scope=\"global\""
            + " event_id=" + std::to_string(eventId)
            + " continue_step="
            + (continueStep.has_value() ? std::to_string(*continueStep) : std::string("none")));
        const bool invoked = invokeLuaHandler(*this, globalIterator->second, executionContext, continueStep);

        if (invoked)
        {
            notifyEventCompleted(*this, localProgram, globalProgram, eventId,
                executionContext.executingGlobalHandler, executionContext);
            executeOpenedChestHooks(
                *this,
                localProgram,
                globalProgram,
                openedChestBeginIndex,
                runtimeState,
                pParty,
                pSceneEventContext);
        }

        return invoked;
    }

    if (globalProgram && globalProgram->isHintOnlyEvent(eventId))
    {
        return true;
    }

    return false;
}

bool executeHookScope(
    const EventRuntime &eventRuntime,
    const LuaScopeProgram &scopeProgram,
    EventRuntimeHookKind kind,
    LuaExecutionContext &executionContext);

bool EventRuntime::executeNpcTopicEventById(
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram,
    uint16_t eventId,
    EventRuntimeState &runtimeState,
    Party *pParty,
    ISceneEventContext *pSceneEventContext,
    std::optional<uint8_t> continueStep
) const
{
    if (eventId == 0)
    {
        return false;
    }

    if (!ensureLuaSession(*this, localProgram, globalProgram) || m_luaSessionCache == nullptr)
    {
        return false;
    }

    LuaExecutionContext executionContext = {};
    executionContext.pEventRuntime = this;
    executionContext.pRuntimeState = &runtimeState;
    executionContext.pParty = pParty;
    executionContext.pSceneEventContext = pSceneEventContext;
    executionContext.currentEventId = eventId;
    executionContext.allowStandaloneMapEventDialogueContext = false;

    const bool continueExistingMapEventDialogue =
        runtimeState.pendingDialogueContext
        && runtimeState.pendingDialogueContext->kind == DialogueContextKind::MapEvent;

    if (continueExistingMapEventDialogue)
    {
        const auto localIterator = m_luaSessionCache->localScope.handlers.find(eventId);

        if (localIterator != m_luaSessionCache->localScope.handlers.end())
        {
            const bool invoked = invokeLuaHandler(*this, localIterator->second, executionContext, continueStep);
            if (invoked)
            {
                notifyEventCompleted(*this, localProgram, globalProgram, eventId, false, executionContext);
            }
            return invoked;
        }

        if (localProgram && localProgram->isHintOnlyEvent(eventId))
        {
            return true;
        }
    }

    // Content mods' dialogue_topic observers, once the topic's own event ran from its click (not an answer's step).
    const auto runTopicObservers =
        [this, eventId, &runtimeState, &executionContext, continueStep]()
        {
            const LuaScopeProgram &globalScope = m_luaSessionCache->globalScope;
            const LuaScopeProgram &localScope = m_luaSessionCache->localScope;

            if (continueStep || (globalScope.dialogueTopicHookEventIds.empty()
                                 && localScope.dialogueTopicHookEventIds.empty()))
            {
                return;
            }

            const std::optional<EventRuntimeState::ActiveHookContext> outerContext = runtimeState.activeHookContext;
            EventRuntimeState::ActiveHookContext hookContext = {};
            hookContext.kind = EventRuntimeHookKind::DialogueTopic;
            hookContext.topicId = eventId;
            runtimeState.activeHookContext = hookContext;
            executionContext.preservePendingOutputsOnBegin = true;
            executionContext.preserveRuntimeOutputsOnBegin = true;
            executionContext.executingGlobalHandler = true;
            executeHookScope(*this, globalScope, EventRuntimeHookKind::DialogueTopic, executionContext);
            executionContext.executingGlobalHandler = false;
            executeHookScope(*this, localScope, EventRuntimeHookKind::DialogueTopic, executionContext);
            runtimeState.activeHookContext = outerContext;
        };

    const auto globalIterator = m_luaSessionCache->globalScope.handlers.find(eventId);

    if (globalIterator != m_luaSessionCache->globalScope.handlers.end())
    {
        executionContext.executingGlobalHandler = true;
        const bool executed = invokeLuaHandler(*this, globalIterator->second, executionContext, continueStep);

        if (executed)
        {
            notifyEventCompleted(*this, localProgram, globalProgram, eventId,
                executionContext.executingGlobalHandler, executionContext);
            runTopicObservers();
        }

        return executed;
    }

    const auto localIterator = m_luaSessionCache->localScope.handlers.find(eventId);

    if (localIterator != m_luaSessionCache->localScope.handlers.end())
    {
        const bool executed = invokeLuaHandler(*this, localIterator->second, executionContext, continueStep);

        if (executed)
        {
            notifyEventCompleted(*this, localProgram, globalProgram, eventId,
                executionContext.executingGlobalHandler, executionContext);
            runTopicObservers();
        }

        return executed;
    }

    if ((globalProgram && globalProgram->isHintOnlyEvent(eventId))
        || (localProgram && localProgram->isHintOnlyEvent(eventId)))
    {
        return true;
    }

    return false;
}

void orderActorHidden(EventRuntimeState &state, uint32_t actorId, uint32_t groupId,
    const std::vector<uint32_t> &groupActorIds, bool hidden)
{
    using Masks = std::unordered_map<uint32_t, uint32_t>;
    const uint32_t invisible = static_cast<uint32_t>(EvtActorAttribute::Invisible);
    const auto drop = [invisible](Masks &masks, uint32_t id)
    {
        if (const Masks::iterator mask = masks.find(id); mask != masks.end())
        {
            mask->second &= ~invisible;

            if (mask->second == 0)
            {
                masks.erase(mask);
            }
        }
    };
    Masks &groupOpposite = hidden ? state.actorGroupClearMasks : state.actorGroupSetMasks;
    Masks &opposite = hidden ? state.actorClearMasks : state.actorSetMasks;
    Masks &same = hidden ? state.actorSetMasks : state.actorClearMasks;

    if (const Masks::const_iterator mask = groupOpposite.find(groupId);
        mask != groupOpposite.end() && (mask->second & invisible) != 0)
    {
        for (const uint32_t other : groupActorIds)
        {
            if (other != actorId)
            {
                opposite[other] |= invisible;
                drop(same, other);
            }
        }

        drop(groupOpposite, groupId);
    }

    drop(opposite, actorId);

    // A hidden actor stays hidden by an order of its own. One shown again needs none: the map may hide it anew when it
    // is filled again.
    if (hidden)
    {
        same[actorId] |= invisible;
    }
}

bool EventRuntime::canShowTopic(
    const std::optional<ScriptedEventProgram> &globalProgram,
    uint16_t topicId,
    const EventRuntimeState &runtimeState,
    const Party *pParty,
    const ISceneEventContext *pSceneEventContext,
    std::string *pTitle
) const
{
    if (topicId == 0 || !globalProgram)
    {
        return topicId != 0;
    }

    if (isTradingTriangleBuyTopic(topicId))
    {
        return true;
    }

    if (!ensureLuaSession(*this, std::nullopt, globalProgram) || m_luaSessionCache == nullptr)
    {
        return false;
    }

    const auto iterator = m_luaSessionCache->globalScope.canShowTopicHandlers.find(topicId);

    if (iterator == m_luaSessionCache->globalScope.canShowTopicHandlers.end())
    {
        return true;
    }

    LuaExecutionContext executionContext = {};
    executionContext.pEventRuntime = this;
    executionContext.pReadonlyRuntimeState = &runtimeState;
    executionContext.pReadonlyParty = pParty;
    executionContext.pReadonlySceneEventContext = pSceneEventContext;
    executionContext.readonly = true;
    std::optional<bool> visible = std::nullopt;
    std::string title;

    if (!invokeLuaHandler(*this, iterator->second, executionContext, std::nullopt, &visible, &title))
    {
        return false;
    }

    if (pTitle != nullptr)
    {
        // A dialogue line is one line.
        std::replace_if(title.begin(), title.end(),
            [](char character) { return uint8_t(character) < 0x20 || character == 0x7f; }, ' ');
        *pTitle = title.find_first_not_of(' ') != std::string::npos ? std::move(title) : std::string();
    }

    return visible.value_or(true);
}

const std::vector<uint16_t> &hookEventIdsForKind(
    const LuaScopeProgram &scopeProgram,
    EventRuntimeHookKind kind,
    const EventRuntimeState *pState)
{
    switch (kind)
    {
        case EventRuntimeHookKind::ModGameplay:
            return scopeProgram.modHooks[size_t(pState->activeHookContext->gameplay.hook)];
        case EventRuntimeHookKind::NpcEnter:
            return scopeProgram.npcEnterHookEventIds;
        case EventRuntimeHookKind::NpcExit:
            return scopeProgram.npcExitHookEventIds;
        case EventRuntimeHookKind::HouseTopicFilter:
            return scopeProgram.houseTopicFilterHookEventIds;
        case EventRuntimeHookKind::HouseTopicClick:
            return scopeProgram.houseTopicClickHookEventIds;
        case EventRuntimeHookKind::RestFoodCost:
            return scopeProgram.restFoodCostHookEventIds;
        case EventRuntimeHookKind::GameplayAction:
            return scopeProgram.gameplayActionHookEventIds;
        case EventRuntimeHookKind::MapRefill:
            return scopeProgram.mapRefillHookEventIds;
        case EventRuntimeHookKind::MapTransition:
            return scopeProgram.mapTransitionHookEventIds;
        case EventRuntimeHookKind::MonsterKilled:
            return scopeProgram.monsterKilledHookEventIds;
        case EventRuntimeHookKind::MonsterDamage:
            return scopeProgram.monsterDamageHookEventIds;
        case EventRuntimeHookKind::ChestOpen:
            return scopeProgram.chestOpenHookEventIds;
        case EventRuntimeHookKind::InventoryOpen:
            return scopeProgram.inventoryOpenHookEventIds;
        case EventRuntimeHookKind::DialogueTopic:
            return scopeProgram.dialogueTopicHookEventIds;
    }

    return scopeProgram.npcEnterHookEventIds;
}

bool executeHookScope(
    const EventRuntime &eventRuntime,
    const LuaScopeProgram &scopeProgram,
    EventRuntimeHookKind kind,
    LuaExecutionContext &executionContext)
{
    bool executedAny = false;

    EventRuntimeState *pState = executionContext.pRuntimeState;
    for (uint16_t eventId : hookEventIdsForKind(scopeProgram, kind, pState))
    {
        if (kind == EventRuntimeHookKind::ModGameplay)
        {
            const auto &context = *pState->activeHookContext;
            if (context.damageOverride == 0)
            {
                break;
            }
            const GameplayFilter &filter = scopeProgram.filters.at(eventId);
            if (filter.disabled || !filter.matches(context.gameplay, pState->mapFileName))
            {
                continue;
            }
        }
        const auto iterator = scopeProgram.handlers.find(eventId);

        if (iterator == scopeProgram.handlers.end())
        {
            continue;
        }

        executionContext.currentEventId = eventId;

        const bool ok = invokeLuaHandler(eventRuntime, iterator->second, executionContext);
        if (kind == EventRuntimeHookKind::ModGameplay && (!ok || executionContext.modHandlerFailed))
        {
            scopeProgram.filters.at(eventId).disabled = true;
        }
        executedAny |= ok;
    }

    return executedAny;
}

bool scriptedProgramHasHook(
    const std::optional<ScriptedEventProgram> &program,
    EventRuntimeHookKind kind)
{
    if (!program)
    {
        return false;
    }

    switch (kind)
    {
        case EventRuntimeHookKind::MonsterKilled:
            return !program->monsterKilledHookEventIds().empty();

        case EventRuntimeHookKind::MonsterDamage:
            return !program->monsterDamageHookEventIds().empty();

        default:
            return true;
    }
}

bool EventRuntime::executeHooks(
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram,
    EventRuntimeHookKind kind,
    EventRuntimeState &runtimeState,
    Party *pParty,
    ISceneEventContext *pSceneEventContext) const
{
    if (!runtimeState.activeHookContext)
    {
        return false;
    }

    if (kind == EventRuntimeHookKind::ModGameplay)
    {
        const ModHook hook = runtimeState.activeHookContext->gameplay.hook;
        if (!(localProgram && localProgram->observes(hook)) && !(globalProgram && globalProgram->observes(hook)))
        {
            return false;
        }
    }

    if (!scriptedProgramHasHook(localProgram, kind) && !scriptedProgramHasHook(globalProgram, kind))
    {
        return false;
    }

    if (!ensureLuaSession(*this, localProgram, globalProgram) || m_luaSessionCache == nullptr)
    {
        return false;
    }

    LuaExecutionContext executionContext = {};
    executionContext.pEventRuntime = this;
    executionContext.pRuntimeState = &runtimeState;
    executionContext.pParty = pParty;
    executionContext.pSceneEventContext = pSceneEventContext;
    executionContext.preservePendingOutputsOnBegin = true;
    executionContext.preserveRuntimeOutputsOnBegin = true;

    const bool globalExecuted = executeHookScope(*this, m_luaSessionCache->globalScope, kind, executionContext);
    const bool localExecuted = executeHookScope(*this, m_luaSessionCache->localScope, kind, executionContext);
    return globalExecuted || localExecuted;
}

bool EventRuntime::executeMapRefillHooks(
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram,
    const std::optional<MapDeltaData> &mapDeltaData,
    EventRuntimeState &runtimeState,
    Party *pParty,
    ISceneEventContext *pSceneEventContext) const
{
    if (!mapDeltaData || mapDeltaData->locationInfo.respawnCount <= runtimeState.processedMapRespawnCount)
    {
        return false;
    }

    runtimeState.processedMapRespawnCount = mapDeltaData->locationInfo.respawnCount;

    EventRuntimeState::ActiveHookContext hookContext = {};
    hookContext.kind = EventRuntimeHookKind::MapRefill;
    runtimeState.activeHookContext = hookContext;
    const bool executed = executeHooks(
        localProgram,
        globalProgram,
        EventRuntimeHookKind::MapRefill,
        runtimeState,
        pParty,
        pSceneEventContext);
    runtimeState.activeHookContext.reset();
    return executed;
}

void EventRuntime::advanceMechanisms(
    const std::optional<MapDeltaData> &mapDeltaData,
    float deltaMilliseconds,
    EventRuntimeState &runtimeState
) const
{
    if (!mapDeltaData || deltaMilliseconds == 0)
    {
        return;
    }

    for (const MapDeltaDoor &door : mapDeltaData->doors)
    {
        const std::unordered_map<uint32_t, RuntimeMechanismState>::iterator iterator =
            runtimeState.mechanisms.find(door.doorId);

        if (iterator == runtimeState.mechanisms.end() || !iterator->second.isMoving)
        {
            continue;
        }

        RuntimeMechanismState &runtimeMechanism = iterator->second;
        runtimeMechanism.timeSinceTriggeredMs += deltaMilliseconds;
        runtimeMechanism.currentDistance =
            calculateMechanismDistance(door, runtimeMechanism);
        const auto logMechanismCompleted =
            [&door](const RuntimeMechanismState &mechanism, float elapsedMs)
            {
                GAMEPLAY_DEBUG_TRACE(
                    "mechanism_completed kind=indoor_door id=" + std::to_string(door.doorId)
                    + " state=" + gameplayDebugTraceMechanismStateName(mechanism.state)
                    + " elapsed_seconds=" + std::to_string(elapsedMs / 1000.0f)
                    + " door_slot=" + std::to_string(door.slotIndex)
                    + " move_length=" + std::to_string(door.moveLength)
                    + " open_speed=" + std::to_string(door.openSpeed)
                    + " close_speed=" + std::to_string(door.closeSpeed));
            };

        if (door.moveLength <= 0)
        {
            const float elapsedMs = runtimeMechanism.timeSinceTriggeredMs;
            runtimeMechanism.state =
                runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Closing)
                    ? static_cast<uint16_t>(EvtMechanismState::Closed)
                    : static_cast<uint16_t>(EvtMechanismState::Open);
            runtimeMechanism.timeSinceTriggeredMs = 0.0f;
            runtimeMechanism.currentDistance = 0.0f;
            runtimeMechanism.isMoving = false;
            logMechanismCompleted(runtimeMechanism, elapsedMs);
            continue;
        }

        if (runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Closing))
        {
            if (door.closeSpeed <= 0)
            {
                const float elapsedMs = runtimeMechanism.timeSinceTriggeredMs;
                runtimeMechanism.state = static_cast<uint16_t>(EvtMechanismState::Closed);
                runtimeMechanism.timeSinceTriggeredMs = 0.0f;
                runtimeMechanism.currentDistance = static_cast<float>(door.moveLength);
                runtimeMechanism.isMoving = false;
                logMechanismCompleted(runtimeMechanism, elapsedMs);
                continue;
            }

            const float closedDistance = runtimeMechanism.timeSinceTriggeredMs * float(door.closeSpeed) / 1000.0f;

            if (closedDistance >= float(door.moveLength))
            {
                const float elapsedMs = runtimeMechanism.timeSinceTriggeredMs;
                runtimeMechanism.state = static_cast<uint16_t>(EvtMechanismState::Closed);
                runtimeMechanism.timeSinceTriggeredMs = 0.0f;
                runtimeMechanism.currentDistance = static_cast<float>(door.moveLength);
                runtimeMechanism.isMoving = false;
                logMechanismCompleted(runtimeMechanism, elapsedMs);
            }
        }
        else if (runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Opening))
        {
            if (door.openSpeed <= 0)
            {
                const float elapsedMs = runtimeMechanism.timeSinceTriggeredMs;
                runtimeMechanism.state = static_cast<uint16_t>(EvtMechanismState::Open);
                runtimeMechanism.timeSinceTriggeredMs = 0.0f;
                runtimeMechanism.currentDistance = 0.0f;
                runtimeMechanism.isMoving = false;
                logMechanismCompleted(runtimeMechanism, elapsedMs);
                continue;
            }

            const float openedDistance = runtimeMechanism.timeSinceTriggeredMs * float(door.openSpeed) / 1000.0f;

            if (openedDistance >= float(door.moveLength))
            {
                const float elapsedMs = runtimeMechanism.timeSinceTriggeredMs;
                runtimeMechanism.state = static_cast<uint16_t>(EvtMechanismState::Open);
                runtimeMechanism.timeSinceTriggeredMs = 0.0f;
                runtimeMechanism.currentDistance = 0.0f;
                runtimeMechanism.isMoving = false;
                logMechanismCompleted(runtimeMechanism, elapsedMs);
            }
        }
        else
        {
            runtimeMechanism.isMoving = false;
        }
    }
}


int32_t EventRuntime::getInventoryItemCount(
    const EventRuntimeState &runtimeState,
    const Party *pParty,
    uint32_t objectDescriptionId,
    const std::optional<size_t> &memberIndex
)
{
    int32_t itemCount = pParty != nullptr ? pParty->inventoryItemCount(objectDescriptionId, memberIndex) : 0;

    // The originals' Cmp of an inventory item finds the one on the cursor too, whoever is asked.
    if (pParty != nullptr && objectDescriptionId != 0 && pParty->heldItemIdForQueries() == objectDescriptionId)
    {
        ++itemCount;
    }

    if (!memberIndex)
    {
        for (const InventoryItem &item : runtimeState.grantedItems)
        {
            if (item.objectDescriptionId == objectDescriptionId)
            {
                itemCount += static_cast<int32_t>(std::max<uint32_t>(1, item.quantity));
            }
        }

        for (uint32_t grantedItemId : runtimeState.grantedItemIds)
        {
            if (grantedItemId == objectDescriptionId)
            {
                itemCount += 1;
            }
        }

        // Given items that wait for room are the party's already.
        if (pParty != nullptr)
        {
            for (const InventoryItem &item : pParty->waitingGivenItems())
            {
                if (item.objectDescriptionId == objectDescriptionId)
                {
                    itemCount += static_cast<int32_t>(std::max<uint32_t>(1, item.quantity));
                }
            }
        }

        for (uint32_t removedItemId : runtimeState.removedItemIds)
        {
            if (removedItemId == objectDescriptionId)
            {
                itemCount = std::max(0, itemCount - 1);
            }
        }
    }

    return itemCount;
}

void EventRuntime::applyMechanismAction(
    RuntimeMechanismState &runtimeMechanism,
    const MapDeltaDoor *pDoor,
    MechanismAction action
)
{
    if (action == MechanismAction::Trigger)
    {
        if (runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Opening)
            || runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Closing))
        {
            return;
        }

        runtimeMechanism.timeSinceTriggeredMs = 0.0f;

        if (runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Closed))
        {
            runtimeMechanism.state = static_cast<uint16_t>(EvtMechanismState::Opening);
        }
        else
        {
            runtimeMechanism.state = static_cast<uint16_t>(EvtMechanismState::Closing);
        }

        runtimeMechanism.isMoving = true;
        return;
    }

    if (action == MechanismAction::Open)
    {
        if (runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Open)
            || runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Opening))
        {
            return;
        }

        if (pDoor != nullptr && runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Closing))
        {
            const float openDistance =
                std::max(0.0f, static_cast<float>(pDoor->moveLength) - runtimeMechanism.currentDistance);
            runtimeMechanism.timeSinceTriggeredMs =
                openDistance * 1000.0f / std::max(1.0f, static_cast<float>(pDoor->openSpeed));
        }
        else
        {
            runtimeMechanism.timeSinceTriggeredMs = 0.0f;
        }

        runtimeMechanism.state = static_cast<uint16_t>(EvtMechanismState::Opening);
        runtimeMechanism.isMoving = true;
        return;
    }

    if (action == MechanismAction::Close)
    {
        if (runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Closed)
            || runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Closing))
        {
            return;
        }

        if (pDoor != nullptr && runtimeMechanism.state == static_cast<uint16_t>(EvtMechanismState::Opening))
        {
            runtimeMechanism.timeSinceTriggeredMs =
                runtimeMechanism.currentDistance * 1000.0f / std::max(1.0f, static_cast<float>(pDoor->closeSpeed));
        }
        else
        {
            runtimeMechanism.timeSinceTriggeredMs = 0.0f;
        }

        runtimeMechanism.state = static_cast<uint16_t>(EvtMechanismState::Closing);
        runtimeMechanism.isMoving = true;
    }
}

namespace
{
// Variables read from one character, which a read without a single target cannot answer.
bool isCharacterVariableKind(EventRuntime::VariableKind kind)
{
    switch (kind)
    {
        case EventRuntime::VariableKind::Experience:
        case EventRuntime::VariableKind::CurrentHealth:
        case EventRuntime::VariableKind::MaxHealth:
        case EventRuntime::VariableKind::CurrentSpellPoints:
        case EventRuntime::VariableKind::MaxSpellPoints:
        case EventRuntime::VariableKind::BaseLevel:
        case EventRuntime::VariableKind::LevelBonus:
        case EventRuntime::VariableKind::Sex:
        case EventRuntime::VariableKind::Race:
        case EventRuntime::VariableKind::Age:
        case EventRuntime::VariableKind::ArmorClass:
        case EventRuntime::VariableKind::ArmorClassBonus:
        case EventRuntime::VariableKind::BaseStat:
        case EventRuntime::VariableKind::ActualStat:
        case EventRuntime::VariableKind::StatMoreThanBase:
        case EventRuntime::VariableKind::StatBonus:
        case EventRuntime::VariableKind::BaseResistance:
        case EventRuntime::VariableKind::ResistanceBonus:
        case EventRuntime::VariableKind::Skill:
        case EventRuntime::VariableKind::Condition:
        case EventRuntime::VariableKind::MajorCondition:
            return true;

        default:
            return false;
    }
}

bool evaluateCompareValue(
    const EventRuntimeState &runtimeState,
    uint64_t rawVariableId,
    int32_t compareValue,
    const Party *pParty,
    const std::vector<size_t> &targetMemberIndices,
    bool usePartyWideInventory,
    const ISceneEventContext *pSceneEventContext
)
{
    const EventRuntime::VariableRef variable = EventRuntime::decodeVariable(rawVariableId);

    // Cmp of a character's variable under several characters (ForPlayer All) passes when any of them passes, as in
    // the original games' event interpreter.
    if (targetMemberIndices.size() > 1 && isCharacterVariableKind(variable.kind))
    {
        for (size_t targetMemberIndex : targetMemberIndices)
        {
            if (evaluateCompareValue(
                    runtimeState,
                    rawVariableId,
                    compareValue,
                    pParty,
                    {targetMemberIndex},
                    usePartyWideInventory,
                    pSceneEventContext))
            {
                return true;
            }
        }

        return false;
    }

    const EvtVariable variableId = static_cast<EvtVariable>(variable.tag);
    const std::optional<size_t> memberIndex =
        usePartyWideInventory && variable.kind == EventRuntime::VariableKind::Inventory
            ? std::nullopt
            : singleTargetMemberIndex(targetMemberIndices);
    const int32_t currentValue =
        EventRuntime::getVariableValue(runtimeState, variable, pParty, memberIndex, pSceneEventContext);

    if (variable.kind == EventRuntime::VariableKind::ClassId)
    {
        if (targetMemberIndices.empty())
        {
            return classIdMatchesPromotionFamily(pParty, currentValue, compareValue);
        }

        for (size_t targetMemberIndex : targetMemberIndices)
        {
            const int32_t targetValue =
                EventRuntime::getVariableValue(
                    runtimeState,
                    variable,
                    pParty,
                    targetMemberIndex,
                    pSceneEventContext);

            if (classIdMatchesPromotionFamily(pParty, targetValue, compareValue))
            {
                return true;
            }
        }

        return false;
    }

    if (variable.kind == EventRuntime::VariableKind::Awards
        || variable.kind == EventRuntime::VariableKind::Players)
    {
        return currentValue != 0;
    }

    if (variable.kind == EventRuntime::VariableKind::Generic)
    {
        const std::unordered_map<uint32_t, int32_t>::const_iterator iterator =
            runtimeState.variables.find(variable.rawId);
        return iterator != runtimeState.variables.end() && iterator->second >= compareValue;
    }

    if (variable.kind == EventRuntime::VariableKind::AutoNote
        || variable.kind == EventRuntime::VariableKind::History
        || variable.kind == EventRuntime::VariableKind::QBits
        || variable.kind == EventRuntime::VariableKind::BoolFlag
        || variable.kind == EventRuntime::VariableKind::Condition
        || variable.kind == EventRuntime::VariableKind::StatMoreThanBase)
    {
        return currentValue != 0;
    }

    if (variable.kind == EventRuntime::VariableKind::Inventory)
    {
        return currentValue != 0;
    }

    if (variable.kind == EventRuntime::VariableKind::DayOfWeek
        || variable.kind == EventRuntime::VariableKind::DayOfYear
        || variable.kind == EventRuntime::VariableKind::Hour)
    {
        return currentValue == compareValue;
    }

    if ((variable.kind == EventRuntime::VariableKind::MaxHealth
         || variable.kind == EventRuntime::VariableKind::MaxSpellPoints)
        && memberIndex)
    {
        const Character *pMember = pParty != nullptr ? pParty->member(*memberIndex) : nullptr;

        if (pMember == nullptr)
        {
            return false;
        }

        if (variable.kind == EventRuntime::VariableKind::MaxHealth)
        {
            return pMember->health >= resolveCharacterEffectiveMaxHealth(*pMember);
        }

        return pMember->spellPoints >= resolveCharacterEffectiveMaxSpellPoints(*pMember);
    }

    if (variable.kind == EventRuntime::VariableKind::PartyState)
    {
        if (variableId == EvtVariable::PlayerBits)
        {
            return currentValue != 0;
        }

        if (variableId == EvtVariable::MonthIs)
        {
            return currentValue == compareValue;
        }

        if (variableId >= EvtVariable::Counter1 && variableId <= EvtVariable::Counter10)
        {
            if (currentValue == 0)
            {
                return false;
            }

            return currentGameMinutesFromRuntimeState(runtimeState) >= currentValue + compareValue * 60;
        }

        if (variableId == EvtVariable::Unknown1)
        {
            return currentValue == compareValue;
        }

        if (variableId == EvtVariable::Invisible || variableId == EvtVariable::IsFlying)
        {
            return currentValue != 0;
        }

        if (variableId == EvtVariable::ItemEquipped)
        {
            if (!memberIndex || pParty == nullptr)
            {
                return false;
            }

            const Character *pMember = pParty->member(*memberIndex);

            if (pMember == nullptr)
            {
                return false;
            }

            const uint32_t itemId = static_cast<uint32_t>(compareValue);
            return pMember->equipment.offHand == itemId
                || pMember->equipment.mainHand == itemId
                || pMember->equipment.bow == itemId
                || pMember->equipment.armor == itemId
                || pMember->equipment.helm == itemId
                || pMember->equipment.belt == itemId
                || pMember->equipment.cloak == itemId
                || pMember->equipment.gauntlets == itemId
                || pMember->equipment.boots == itemId
                || pMember->equipment.amulet == itemId
                || pMember->equipment.ring1 == itemId
                || pMember->equipment.ring2 == itemId
                || pMember->equipment.ring3 == itemId
                || pMember->equipment.ring4 == itemId
                || pMember->equipment.ring5 == itemId
                || pMember->equipment.ring6 == itemId;
        }
    }

    return currentValue >= compareValue;
}

}


float EventRuntimeState::DecorationAim::back() const
{
    if (recoilSeconds <= 0.0f || recoilElapsedSeconds >= recoilSeconds)
    {
        return 0.0f;
    }

    const float progress = recoilElapsedSeconds / recoilSeconds;
    const float home = 1.0f - (progress - 0.1f) / 0.9f;
    return recoilDistance * (progress < 0.1f ? progress / 0.1f : home * home);
}

void advanceDecorationAims(EventRuntimeState &state, float deltaSeconds)
{
    for (auto &[key, aim] : state.decorationAims)
    {
        // The short way round.
        const float step = aim.radiansPerSecond * deltaSeconds;
        const float remaining = std::remainder(aim.targetRadians - aim.currentRadians, 2.0f * 3.14159265f);
        aim.currentRadians += std::abs(remaining) <= step || aim.radiansPerSecond <= 0.0f
            ? remaining
            : std::copysign(step, remaining);
        aim.recoilElapsedSeconds = std::min(aim.recoilElapsedSeconds + deltaSeconds, aim.recoilSeconds);
        aim.offsetElapsedSeconds = std::min(aim.offsetElapsedSeconds + deltaSeconds, aim.offsetSeconds);
        const float t = aim.offsetSeconds > 0.0f ? aim.offsetElapsedSeconds / aim.offsetSeconds : 1.0f;

        for (size_t axis = 0; axis < 3; ++axis)
        {
            aim.offset[axis] = aim.offsetFrom[axis] + (aim.offsetTo[axis] - aim.offsetFrom[axis]) * t;
        }
    }
}

void moveDecoration(EventRuntimeState &state, uint32_t key, const std::array<float, 3> &offset, float seconds)
{
    EventRuntimeState::DecorationAim &aim = state.decorationAims[key];
    aim.offsetFrom = aim.offset;
    aim.offsetTo = offset;
    aim.offsetSeconds = std::max(seconds, 0.0f);
    aim.offsetElapsedSeconds = 0.0f;

    if (aim.offsetSeconds <= 0.0f)
    {
        aim.offset = offset;
    }
}

void advanceDecorationClips(EventRuntimeState &state, float deltaSeconds)
{
    for (auto &[key, clip] : state.decorationClips)
    {
        if (clip.seconds < std::numeric_limits<float>::max())
        {
            // Past any clip's end once it is far out; a looping clip wraps at its own length when drawn.
            clip.seconds = std::min(clip.seconds + deltaSeconds, 1.0e6f);
        }
    }
}

void openChestDecoration(EventRuntimeState &state, const EventRuntimeState::OpenedChestRequest &request)
{
    closeChestDecoration(state);
    if (request.decorationKey)
    {
        state.decorationClips[*request.decorationKey] = {"open", 0.0f, false};
        state.openChestDecorationKey = request.decorationKey;
    }
}

void closeChestDecoration(EventRuntimeState &state)
{
    if (state.openChestDecorationKey)
    {
        state.decorationClips[*state.openChestDecorationKey] = {"close", 0.0f, false};
        state.openChestDecorationKey.reset();
    }
}

bool decorationClipFor(const EventRuntimeState *pState, uint32_t key, std::string &clip, float &seconds, bool &loop)
{
    if (pState == nullptr)
    {
        return false;
    }
    const auto found = pState->decorationClips.find(key);
    if (found == pState->decorationClips.end())
    {
        return false;
    }
    clip = found->second.clip;
    seconds = found->second.seconds;
    loop = found->second.loop;
    return true;
}

void advanceActorPresentations(EventRuntimeState &state, float deltaSeconds)
{
    for (auto &[actorIndex, presentation] : state.actorPresentations)
    {
        presentation.clipSeconds += deltaSeconds;

        if (presentation.yawRadians)
        {
            presentation.turnElapsedSeconds = std::min(presentation.turnElapsedSeconds + deltaSeconds,
                presentation.turnSeconds);
            const float t = presentation.turnSeconds > 0.0f
                ? presentation.turnElapsedSeconds / presentation.turnSeconds : 1.0f;
            const float turn = std::remainder(presentation.yawToRadians - presentation.yawFromRadians,
                2.0f * 3.14159265f);
            presentation.yawRadians = presentation.yawFromRadians + turn * t;
        }
    }
}
}
