#pragma once

#include "game/events/ModLuaApi.h"
#include "game/events/ScriptedEventTimer.h"

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

struct lua_State;

namespace OpenYAMM::Game
{
enum class ModHook : uint8_t { Damage, DamageApplied, EquipmentChanged, SpellCast, EventCompleted };
inline constexpr std::array<const char *, 5> ModHookNames = {
    "damage", "damage_applied", "equipment_changed", "spell_cast", "event_completed"};

class ScriptedEventProgram
{
public:
    using TimerTrigger = ScriptedEventTimerDefinition;

    struct ContextActionMetadata
    {
        std::string kind;
        std::string source;
        std::optional<uint32_t> houseId;
        std::optional<std::string> targetMap;
        std::optional<std::string> targetName;
        std::vector<uint32_t> chestIds;
        bool hidden = false;
    };

    // A way through a topic event to clearing journal quest QBits (the global metadata's questHandIns, which the Lua
    // exporter derives from the legacy event's steps): the quests it clears and the checks on the way. unknown: a check
    // on the way that the metadata cannot state, so the hand-in is never known to be ready (QuestHandInMarkers.h).
    struct QuestHandIn
    {
        std::vector<uint32_t> clearedQBits;
        std::vector<uint32_t> setQBits;
        std::vector<uint32_t> unsetQBits;
        std::vector<uint32_t> heldItems;
        std::vector<uint32_t> missingItems;
        // Item range checks (evt.CheckItemsCount) as {first item, last item, count}: at least that many of the range,
        // fewer than that many.
        std::vector<std::array<uint32_t, 3>> itemCounts;
        std::vector<std::array<uint32_t, 3>> missingItemCounts;
        bool unknown = false;
    };

    // An effect the event's hover name shows once the party has the autonote that records it.
    struct LearnedEffect
    {
        uint32_t autonoteId = 0;
        std::string effect;
    };

    // A map's own cell of the faction relation table (hostile.txt), as MMMerge's map scripts patch Game.HostileTxt
    // after LocalHostileTxt(): how faction `faction` treats faction `otherFaction` (0 is the party) on this map.
    // Factions are the table's numbers: monster id m belongs to faction (m - 1) / 3 + 1.
    struct FactionRelation
    {
        uint32_t faction = 0;
        uint32_t otherFaction = 0;
        int relation = 0;
    };

    static std::optional<ScriptedEventProgram> loadFromLuaText(
        const std::string &luaSourceText,
        const std::string &luaSourceName,
        ScriptedEventScope scope,
        std::string &error);
    // The game's program text, then content mods' scripts, each in its mod's environment (ModLuaSandbox), in the
    // order given (the enabled order). A mod's script that fails (a syntax error, a refused call at its top level)
    // is left out of the program, its problem added to modErrors as "Mod <mod>: <file>:<line>: <message>"; the
    // game's text failing fails the load.
    static std::optional<ScriptedEventProgram> loadFromLuaText(
        const std::string &luaSourceText,
        const std::string &luaSourceName,
        ScriptedEventScope scope,
        const std::vector<ModLuaChunk> &modChunks,
        std::string &error,
        std::vector<std::string> &modErrors);

    const std::optional<std::string> &luaSourceText() const;
    const std::optional<std::string> &luaSourceName() const;
    // The content mods' scripts that run after the program's text (they all loaded).
    const std::vector<ModLuaChunk> &modChunks() const;
    // The mod that registered the event, or empty for the game's.
    std::string eventOwner(uint16_t eventId) const;
    // The shipped events mods replace (mod.replaceEvent), each with the last mod that does.
    const std::unordered_map<uint16_t, std::string> &replacedEvents() const;
    uint64_t cacheId() const;
    ScriptedEventScope scope() const;
    const std::vector<uint16_t> &eventIds() const;
    const std::vector<uint16_t> &canShowTopicEventIds() const;
    const std::vector<uint16_t> &onLoadEventIds() const;
    const std::vector<uint16_t> &onLeaveEventIds() const;
    const std::vector<uint16_t> &monsterKilledHookEventIds() const;
    const std::vector<uint16_t> &monsterDamageHookEventIds() const;
    bool observes(ModHook hook) const
    {
        return m_observes[size_t(hook)];
    }
    const std::vector<std::string> &textureNames() const;
    const std::vector<std::string> &spriteNames() const;
    const std::vector<uint32_t> &castSpellIds() const;
    const std::vector<FactionRelation> &factionRelations() const;
    const std::vector<TimerTrigger> &timerTriggers() const;
    bool hasEvent(uint16_t eventId) const;
    bool isLevitateSensitivePressurePlate(uint16_t eventId, uint32_t faceAttributes) const;
    bool isHintOnlyEvent(uint16_t eventId) const;
    std::optional<std::string> getHint(uint16_t eventId) const;
    // The event registered with this title (RegisterEvent's second argument, English): a map's "hook:<name>".
    std::optional<uint16_t> findEventByTitle(const std::string &title) const;
    std::optional<std::string> summarizeEvent(uint16_t eventId) const;
    std::optional<LearnedEffect> learnedEffect(uint16_t eventId) const;
    std::vector<uint32_t> getOpenedChestIds(uint16_t eventId) const;
    std::optional<ContextActionMetadata> getContextActionMetadata(uint16_t eventId) const;
    // The topic event's quest hand-ins; null when it clears no journal quest.
    const std::vector<QuestHandIn> *questHandIns(uint16_t eventId) const;

private:
    // A title, hint or target name of an event in the interface language (docs/LOCALIZATION.md): a mod's event
    // through the mod's own catalogue, under the translation context its metadata records for that text (a map
    // addition's "map_addition:<stem>/<id>.hint"), else its context-free entry.
    std::string localizedText(uint16_t eventId, const std::string &english,
        const std::unordered_map<uint16_t, std::string> *pContexts = nullptr) const;
    static bool populateMetadataFromLua(
        lua_State *pLuaState,
        ScriptedEventScope scope,
        ScriptedEventProgram &program,
        std::string &error);

    std::optional<std::string> m_luaSourceText;
    std::optional<std::string> m_luaSourceName;
    std::vector<ModLuaChunk> m_modChunks;
    std::unordered_map<uint16_t, std::string> m_eventOwners;
    std::unordered_map<uint16_t, std::string> m_replacedEvents;
    // The translation contexts of a mod's event's title and hint (meta.textContexts[event] = {title, hint}).
    std::unordered_map<uint16_t, std::string> m_titleContexts;
    std::unordered_map<uint16_t, std::string> m_hintContexts;
    uint64_t m_cacheId = 0;
    ScriptedEventScope m_scope = ScriptedEventScope::Map;
    std::vector<uint16_t> m_eventIds;
    std::vector<uint16_t> m_canShowTopicEventIds;
    std::vector<uint16_t> m_onLoadEventIds;
    std::vector<uint16_t> m_onLeaveEventIds;
    std::vector<uint16_t> m_monsterKilledHookEventIds;
    std::vector<uint16_t> m_monsterDamageHookEventIds;
    std::array<bool, ModHookNames.size()> m_observes = {};
    std::unordered_map<uint16_t, std::string> m_hints;
    std::unordered_map<uint16_t, std::string> m_summaries;
    std::unordered_map<uint16_t, LearnedEffect> m_learnedEffects;
    std::unordered_map<uint16_t, std::vector<uint32_t>> m_openedChestIdsByEventId;
    std::unordered_map<uint16_t, ContextActionMetadata> m_contextActionsByEventId;
    std::unordered_map<uint16_t, std::vector<QuestHandIn>> m_questHandInsByEventId;
    std::vector<std::string> m_textureNames;
    std::vector<std::string> m_spriteNames;
    std::vector<uint32_t> m_castSpellIds;
    std::vector<FactionRelation> m_factionRelations;
    uint32_t m_levitateTrapFaceMask = 0;
    std::vector<uint16_t> m_levitateTrapEvents;
    std::vector<TimerTrigger> m_timerTriggers;
};

std::vector<ScriptedEventTimerDefinition> scriptedEventTimerDefinitionsFromPrograms(
    const std::optional<ScriptedEventProgram> &localProgram,
    const std::optional<ScriptedEventProgram> &globalProgram);
}
