#include "game/gameplay/GameplayCombatController.h"
#include "engine/Localization.h"

#include "game/debug/GameplayDebugTrace.h"
#include "game/gameplay/ClassAbilityCasts.h"
#include "game/gameplay/GameplayBolsterRuntime.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/party/PlaythroughStatistics.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/Mm9ActorRules.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/ItemRuntime.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/GameRules.h"
#include "game/rules/SoloTalents.h"
#include "game/tables/ItemTable.h"
#include "game/tables/SpellTable.h"
#include "game/gameplay/ActorNameText.h"

#include <algorithm>
#include <cmath>
#include <iterator>
#include <limits>
#include <random>
#include <sstream>
#include <unordered_map>

namespace OpenYAMM::Game
{
uint32_t evtDamageTypeFromCombatDamageType(CombatDamageType damageType)
{
    switch (damageType)
    {
        case CombatDamageType::Fire: return 0;
        case CombatDamageType::Air: return 1;
        case CombatDamageType::Water: return 2;
        case CombatDamageType::Earth: return 3;
        case CombatDamageType::Physical: return 4;
        case CombatDamageType::Irresistible: return 5;
        case CombatDamageType::Spirit: return 6;
        case CombatDamageType::Mind: return 7;
        case CombatDamageType::Body: return 8;
        case CombatDamageType::Light: return 9;
        case CombatDamageType::Dark: return 10;
        case CombatDamageType::Energy: return 12;
        case CombatDamageType::Arcane: return 13;
        default: return 4;
    }
}

void IGameplayWorldRuntime::dispatchModEvent(ModGameplayEvent &event)
{
    EventRuntimeState *pState = eventRuntimeState();
    if (pState == nullptr)
    {
        return;
    }
    auto outer = std::move(pState->activeHookContext);
    EventRuntimeState::ActiveHookContext &context = pState->activeHookContext.emplace();
    context.kind = EventRuntimeHookKind::ModGameplay;
    context.gameplay = event;
    executeEventHooks(context.kind);
    event.amount = context.damageOverride.value_or(event.amount);
    pState->activeHookContext = std::move(outer);
}

void IGameplayWorldRuntime::dispatchPendingModEvents()
{
    if (observes(ModHook::EquipmentChanged) && party() != nullptr)
    {
        for (const Party::EquipmentChange &change : party()->takeEquipmentChanges())
        {
            ModGameplayEvent event = {};
            event.hook = ModHook::EquipmentChanged;
            event.member = change.member;
            event.slot = change.slot;
            event.previousItem = change.previousItem;
            event.item = change.item;
            dispatchModEvent(event);
        }
    }
    if (observes(ModHook::DamageApplied) || observes(ModHook::SpellCast))
    {
        EventRuntimeState *pState = eventRuntimeState();
        if (pState != nullptr && !pState->pendingModEvents.empty())
        {
            std::vector<ModGameplayEvent> events;
            events.swap(pState->pendingModEvents);
            for (ModGameplayEvent &event : events)
            {
                dispatchModEvent(event);
            }
            if (pState->pendingModEvents.empty())
            {
                events.clear();
                events.swap(pState->pendingModEvents);
            }
        }
    }
}

void IGameplayWorldRuntime::modifyDamage(ModGameplayEvent &event, int &amount)
{
    event.originalAmount = event.amount = amount;
    if (observes(ModHook::Damage))
    {
        dispatchModEvent(event);
        amount = event.amount;
    }
}

void IGameplayWorldRuntime::modifyPartyHit(ModGameplayEvent &event, const PartyDamageSource &source,
    size_t actor, int monster, bool critical, int hp, int maxHp, int &amount)
{
    if (source.pResolved == nullptr || party() == nullptr || source.member >= party()->members().size()
        || monster <= 0 || amount <= 0)
    {
        return;
    }
    event.byParty = true;
    event.member = uint32_t(source.member);
    event.spellId = source.spellId;
    event.weaponItemId = source.weapon;
    event.ranged = source.ranged;
    event.actor = uint32_t(actor);
    event.monster = uint32_t(monster);
    event.critical = critical;
    event.hpBefore = hp;
    event.maxHp = maxHp;
    event.damageType = evtDamageTypeFromCombatDamageType(source.type);
    modifyDamage(event, amount);
    *source.pResolved = amount;
}

void IGameplayWorldRuntime::finishDamage(ModGameplayEvent &event, int hp, bool killed)
{
    if (event.originalAmount > 0 && observes(ModHook::DamageApplied) && eventRuntimeState() != nullptr)
    {
        event.hook = ModHook::DamageApplied;
        event.hpAfter = hp;
        event.killed = killed;
        eventRuntimeState()->pendingModEvents.push_back(event);
    }
}

namespace
{
constexpr uint32_t KillSpeechChancePercent = 20;
constexpr float OeRealtimeRecoveryScale = 2.133333333333333f;

struct DamagedMember
{
    size_t memberIndex = 0;
    int damage = 0;
};

struct BreakItemCandidate
{
    InventoryItem *pInventoryItem = nullptr;
    EquippedItemRuntimeState *pEquippedRuntime = nullptr;
    const ItemDefinition *pItemDefinition = nullptr;
    // The slot of an equipped candidate.
    std::optional<EquipmentSlot> slot;
};

struct MonsterImpactHitCheck
{
    bool hit = false;
    int baseArmorClass = 0;
    int adjustedArmorClass = 0;
    int monsterLevel = 0;
    int attackBonus = 0;
    bool bolsterAffectsArmorClass = false;
};

constexpr EquipmentSlot BreakItemEquipmentSlots[] = {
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

std::optional<GameplayCombatActorInfo> resolveActor(
    const GameplayCombatController::PendingCombatEventContext &context,
    uint32_t actorId)
{
    if (context.pWorldRuntime == nullptr)
    {
        return std::nullopt;
    }

    return context.pWorldRuntime->combatActorInfoById(actorId);
}

// A party's own missile or its blast reaching a party: its source id is its caster's slot + 1, never a map actor's
// index (D-222).
bool partySourced(const GameplayCombatController::CombatEvent &event)
{
    return event.type == GameplayCombatController::CombatEventType::PartyProjectileImpact
        && event.sourceKind == GameplayProjectileService::ProjectileState::SourceKind::Party;
}

// The monster behind a hit on a party: only a monster's blow or missile has one. A party's missile and an event's
// have none, whatever map actor's index their source id happens to equal.
std::optional<GameplayCombatActorInfo> resolveSourceActor(
    const GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event)
{
    return event.sourceKind == GameplayProjectileService::ProjectileState::SourceKind::Actor
        ? resolveActor(context, event.sourceId)
        : std::nullopt;
}

const char *boolText(bool value)
{
    return value ? "true" : "false";
}

const char *combatDamageTypeName(CombatDamageType damageType)
{
    switch (damageType)
    {
        case CombatDamageType::Physical: return "physical";
        case CombatDamageType::Fire: return "fire";
        case CombatDamageType::Air: return "air";
        case CombatDamageType::Water: return "water";
        case CombatDamageType::Earth: return "earth";
        case CombatDamageType::Spirit: return "spirit";
        case CombatDamageType::Mind: return "mind";
        case CombatDamageType::Body: return "body";
        case CombatDamageType::Light: return "light";
        case CombatDamageType::Dark: return "dark";
        case CombatDamageType::Energy: return "energy";
        case CombatDamageType::Irresistible: return "irresistible";
        case CombatDamageType::Arcane: return "arcane";
    }

    return "unknown";
}

const char *actorAbilityName(GameplayActorAttackAbility ability)
{
    switch (ability)
    {
        case GameplayActorAttackAbility::Attack1: return "attack1";
        case GameplayActorAttackAbility::Attack2: return "attack2";
        case GameplayActorAttackAbility::Spell1: return "spell1";
        case GameplayActorAttackAbility::Spell2: return "spell2";
    }

    return "unknown";
}

const char *combatEventTypeName(GameplayCombatController::CombatEventType type)
{
    switch (type)
    {
        case GameplayCombatController::CombatEventType::MonsterMeleeImpact: return "monster_melee_impact";
        case GameplayCombatController::CombatEventType::MonsterRangedRelease: return "monster_ranged_release";
        case GameplayCombatController::CombatEventType::PartyProjectileImpact: return "party_projectile_impact";
        case GameplayCombatController::CombatEventType::PartyProjectileActorImpact:
            return "party_projectile_actor_impact";
    }

    return "unknown";
}

const char *characterAttackModeName(CharacterAttackMode mode)
{
    switch (mode)
    {
        case CharacterAttackMode::None: return "none";
        case CharacterAttackMode::Melee: return "melee";
        case CharacterAttackMode::Bow: return "bow";
        case CharacterAttackMode::Wand: return "wand";
        case CharacterAttackMode::Blaster: return "blaster";
        case CharacterAttackMode::DragonBreath: return "dragon_breath";
    }

    return "unknown";
}

const char *projectileSourceKindName(GameplayProjectileService::ProjectileState::SourceKind kind)
{
    switch (kind)
    {
        case GameplayProjectileService::ProjectileState::SourceKind::Actor: return "actor";
        case GameplayProjectileService::ProjectileState::SourceKind::Event: return "event";
        case GameplayProjectileService::ProjectileState::SourceKind::Party: return "party";
    }

    return "unknown";
}

void appendCombatEventSummary(std::ostream &out, const GameplayCombatController::CombatEvent &event)
{
    out << " event_type=" << combatEventTypeName(event.type)
        << " source_kind=" << projectileSourceKindName(event.sourceKind)
        << " source_id=" << event.sourceId
        << " source_party_member_index=" << event.sourcePartyMemberIndex
        << " target_actor_id=" << event.targetActorId
        << " input_damage=" << event.damage
        << " attack_bonus=" << event.attackBonus
        << " spell_id=" << event.spellId
        << " damage_type=" << combatDamageTypeName(event.damageType)
        << " ability=" << actorAbilityName(event.ability)
        << " affects_all_party=" << boolText(event.affectsAllParty)
        << " event_hit=" << boolText(event.hit)
        << " event_killed=" << boolText(event.killed);

    if (partySourced(event))
    {
        out << " blast_distance=" << event.blastDistance;

        if (event.partyBlast)
        {
            out << " party_blast=" << event.partyBlast->diceMin << "-" << event.partyBlast->diceMax << "+"
                << event.partyBlast->add << "x" << event.partyBlast->rolls << "@" << event.partyBlast->casterBaseLevel;
        }
    }
}

void appendActorSummary(std::ostream &out, const std::optional<GameplayCombatActorInfo> &actor)
{
    if (!actor)
    {
        out << " actor_present=false";
        return;
    }

    out << " actor_present=true"
        << " actor_id=" << actor->actorId
        << " actor_monster_id=" << actor->monsterId
        << " actor_name=\"" << actor->displayName << "\""
        << " actor_level=" << actor->monsterLevel
        << " actor_max_hp=" << actor->maxHp
        << " actor_attack_bonus=" << actor->attackBonus
        << " actor_attack_preferences=" << actor->attackPreferences
        << " actor_special_attack=" << static_cast<int>(actor->specialAttackKind)
        << " actor_special_attack_level=" << actor->specialAttackLevel
        << " actor_bolster_affects_player_ac=" << boolText(actor->bolsterAffectsPlayerArmorClass);
}

void appendMemberDefenseSummary(
    std::ostream &out,
    const Character &member,
    const GameplayScreenRuntime *pRuntime)
{
    const ItemTable *pItemTable = pRuntime != nullptr ? pRuntime->itemTable() : nullptr;
    const StandardItemEnchantTable *pStandardItemEnchantTable =
        pRuntime != nullptr ? pRuntime->standardItemEnchantTable() : nullptr;
    const SpecialItemEnchantTable *pSpecialItemEnchantTable =
        pRuntime != nullptr ? pRuntime->specialItemEnchantTable() : nullptr;
    const CharacterSheetSummary summary = GameMechanics::buildCharacterSheetSummary(
        member,
        pItemTable,
        pStandardItemEnchantTable,
        pSpecialItemEnchantTable);

    out << " member_name=\"" << member.name << "\""
        << " member_health=" << member.health
        << " member_max_health=" << member.maxHealth
        << " member_level=" << member.level
        << " member_ac_actual=" << summary.armorClass.actual
        << " member_ac_modifier=" << member.armorClassModifier
        << " member_luck_actual=" << summary.luck.actual
        << " member_fire_resist=" << summary.fireResistance.actual
        << " member_air_resist=" << summary.airResistance.actual
        << " member_water_resist=" << summary.waterResistance.actual
        << " member_earth_resist=" << summary.earthResistance.actual
        << " member_mind_resist=" << summary.mindResistance.actual
        << " member_body_resist=" << summary.bodyResistance.actual
        << " member_physical_immune=" << boolText(member.physicalDamageImmune)
        << " member_half_missile_damage=" << boolText(member.halfMissileDamage);
}

void triggerPortraitFaceAnimation(
    GameplayScreenRuntime *pRuntime,
    size_t memberIndex,
    FaceAnimationId animationId)
{
    if (pRuntime != nullptr)
    {
        pRuntime->triggerPortraitFaceAnimation(memberIndex, animationId);
    }
}

void triggerMonsterSpecialPortraitFx(
    GameplayScreenRuntime *pRuntime,
    size_t memberIndex)
{
    if (pRuntime != nullptr)
    {
        pRuntime->triggerPortraitEventFxWithoutSpeech(memberIndex, PortraitFxEventKind::MonsterSpecial);
    }
}

SoundId soundForMonsterSpecialAttack(MonsterSpecialAttackKind specialAttackKind)
{
    switch (specialAttackKind)
    {
        case MonsterSpecialAttackKind::Curse:
        case MonsterSpecialAttackKind::Weak:
        case MonsterSpecialAttackKind::Sleep:
        case MonsterSpecialAttackKind::Drunk:
        case MonsterSpecialAttackKind::Fear:
            return SoundId::Star1;

        case MonsterSpecialAttackKind::PoisonWeak:
        case MonsterSpecialAttackKind::PoisonMedium:
        case MonsterSpecialAttackKind::PoisonSevere:
        case MonsterSpecialAttackKind::DiseaseWeak:
        case MonsterSpecialAttackKind::DiseaseMedium:
        case MonsterSpecialAttackKind::DiseaseSevere:
            return SoundId::Star2;

        case MonsterSpecialAttackKind::Insane:
        case MonsterSpecialAttackKind::Paralyze:
        case MonsterSpecialAttackKind::Unconscious:
            return SoundId::Star4;

        case MonsterSpecialAttackKind::Dead:
        case MonsterSpecialAttackKind::Petrify:
        case MonsterSpecialAttackKind::Eradicate:
            return SoundId::Eradicate;

        case MonsterSpecialAttackKind::BreakAny:
        case MonsterSpecialAttackKind::BreakArmor:
        case MonsterSpecialAttackKind::BreakWeapon:
            return SoundId::MetalVsMetal03;

        case MonsterSpecialAttackKind::Aging:
        case MonsterSpecialAttackKind::ManaDrain:
            return SoundId::ElecCircle;

        default:
            return SoundId::None;
    }
}

void playMonsterSpecialAttackSound(
    GameplayScreenRuntime *pRuntime,
    MonsterSpecialAttackKind specialAttackKind)
{
    if (pRuntime == nullptr)
    {
        return;
    }

    const SoundId soundId = soundForMonsterSpecialAttack(specialAttackKind);
    if (soundId != SoundId::None)
    {
        pRuntime->playCommonUiSound(soundId);
    }
}

void triggerPortraitFaceAnimationForAllLivingMembers(
    GameplayScreenRuntime *pRuntime,
    FaceAnimationId animationId)
{
    if (pRuntime != nullptr)
    {
        pRuntime->triggerPortraitFaceAnimationForAllLivingMembers(animationId);
    }
}

void playSpeechReaction(
    GameplayScreenRuntime *pRuntime,
    size_t memberIndex,
    SpeechId speechId,
    bool triggerFaceAnimation)
{
    if (pRuntime != nullptr)
    {
        pRuntime->playSpeechReaction(memberIndex, speechId, triggerFaceAnimation);
    }
}

// A spell's English name, the statistics' identity; "a spell" where no spell table is at hand.
std::string englishSpellName(const SpellTable *pSpells, int spellId)
{
    const SpellEntry *pSpell = pSpells != nullptr ? pSpells->findById(spellId) : nullptr;
    return pSpell != nullptr && !pSpell->name.empty() ? pSpell->name : "a spell";
}

std::string englishSpellName(GameplayScreenRuntime *pRuntime, int spellId)
{
    return englishSpellName(pRuntime != nullptr ? pRuntime->spellTable() : nullptr, spellId);
}

// A spell's name for the combat log, as the player reads it.
std::string combatLogSpellName(const SpellTable *pSpells, int spellId)
{
    const SpellEntry *pSpell = pSpells != nullptr ? pSpells->findById(spellId) : nullptr;
    return pSpell != nullptr && !pSpell->name.empty() ? Engine::localize(pSpell->name, "spell") : Engine::tr("a spell");
}

std::string combatLogSpellName(GameplayScreenRuntime *pRuntime, int spellId)
{
    return combatLogSpellName(pRuntime != nullptr ? pRuntime->spellTable() : nullptr, spellId);
}

// The spell table at hand for a hit: the screen's, or the world's where the hit is worked out without a screen (a
// co-op host's game for a guest's party).
const SpellTable *contextSpellTable(const GameplayCombatController::PendingCombatEventContext &context)
{
    const SpellTable *pSpells = context.pRuntime != nullptr ? context.pRuntime->spellTable() : nullptr;
    return pSpells != nullptr || context.pWorldRuntime == nullptr ? pSpells : context.pWorldRuntime->spellTable();
}

// What a party's own missile is called where a monster's hit names the monster: its spell, the way a trap names
// itself ("chest trap"); an arrow's blast is an explosion. English for the statistics (the cause of a death).
std::string ownMissileCause(
    const GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event)
{
    return event.spellId > 0 ? englishSpellName(contextSpellTable(context), event.spellId) : "explosion";
}

// A monster's name as the player reads it; the actor keeps its English name for statistics and lookups.
std::string displayedActorName(const std::string &name)
{
    return localizedActorName(name);
}

void showHitStatus(
    GameplayScreenRuntime *pRuntime,
    const std::string &status)
{
    if (pRuntime == nullptr || status.empty() || !pRuntime->settingsSnapshot().showHits)
    {
        return;
    }

    pRuntime->setStatusBarEvent(status);
}

// pCovered: whose blow it was; none when a party of one covers itself and halves it.
std::string coverText(const Character &coverer, const Character *pCovered)
{
    return pCovered == nullptr
        ? Engine::tr("{name} covers the blow", {{"name", coverer.displayName()}})
        : Engine::tr("{name} covers {covered}",
            {{"name", coverer.displayName()}, {"covered", pCovered->displayName()}});
}

// The log says so too, before the blow the coverer takes.
void logCover(const Character &coverer, const Character *pCovered)
{
    if (CombatLog *pLog = recordingCombatLog())
    {
        CombatLogEntry entry;
        entry.kind = CombatLogKind::Cover;
        entry.attacker = coverer.displayName();
        entry.target = pCovered != nullptr ? pCovered->displayName() : std::string();
        pLog->add(std::move(entry), false);
    }
}

uint32_t animationTicks(const GameplayScreenRuntime *pRuntime)
{
    if (pRuntime != nullptr)
    {
        return pRuntime->animationTicks();
    }

    return 0;
}

int incomingAttackArmorClass(
    const Character &member,
    const GameplayScreenRuntime *pRuntime,
    const Party &party)
{
    const ItemTable *pItemTable = pRuntime != nullptr ? pRuntime->itemTable() : party.itemTable();
    const StandardItemEnchantTable *pStandardItemEnchantTable =
        pRuntime != nullptr ? pRuntime->standardItemEnchantTable() : party.standardItemEnchantTable();
    const SpecialItemEnchantTable *pSpecialItemEnchantTable =
        pRuntime != nullptr ? pRuntime->specialItemEnchantTable() : party.specialItemEnchantTable();
    const CharacterSheetSummary summary = GameMechanics::buildCharacterSheetSummary(
        member,
        pItemTable,
        pStandardItemEnchantTable,
        pSpecialItemEnchantTable);

    return std::max(0, summary.armorClass.actual + member.armorClassModifier);
}

std::mt19937 buildMonsterAttackRng(
    const GameplayCombatController::CombatEvent &event,
    size_t targetMemberIndex,
    uint32_t frameTicks)
{
    uint32_t seed = frameTicks
        ^ (event.sourceId * 2654435761u)
        ^ (static_cast<uint32_t>(targetMemberIndex + 1) * 40503u)
        ^ (static_cast<uint32_t>(std::max(0, event.damage)) * 1103515245u)
        ^ (static_cast<uint32_t>(std::max(0, event.spellId)) * 2246822519u);

    if (seed == 0)
    {
        seed = 1;
    }

    return std::mt19937(seed);
}

bool monsterImpactRequiresArmorHitRoll(
    const GameplayCombatController::CombatEvent &event,
    const std::optional<GameplayCombatActorInfo> &sourceActor)
{
    if (!sourceActor)
    {
        return false;
    }

    if (event.type == GameplayCombatController::CombatEventType::MonsterMeleeImpact)
    {
        return true;
    }

    return event.type == GameplayCombatController::CombatEventType::PartyProjectileImpact
        && !event.affectsAllParty
        && event.spellId == 0;
}

// The token of a monster's missile attack ("Fire", "Arrow"), from its monster's attack; empty for blows and spells.
std::string monsterMissileToken(
    const GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event)
{
    const MonsterTable *pMonsterTable =
        context.pWorldRuntime != nullptr ? context.pWorldRuntime->monsterTable() : nullptr;

    if (event.type != GameplayCombatController::CombatEventType::PartyProjectileImpact || event.spellId != 0
        || pMonsterTable == nullptr)
    {
        return {};
    }

    const std::optional<GameplayCombatActorInfo> source = resolveSourceActor(context, event);
    const MonsterTable::MonsterStatsEntry *pStats =
        source ? pMonsterTable->findStatsById(source->monsterId) : nullptr;

    if (pStats == nullptr)
    {
        return {};
    }

    return event.ability == GameplayActorAttackAbility::Attack2 ? pStats->attack2MissileType
        : event.ability == GameplayActorAttackAbility::Attack1  ? pStats->attack1MissileType
                                                                : std::string();
}

MonsterAttackOnCharacter monsterAttackOnCharacter(
    const GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event,
    const Character &member,
    int monsterLevel)
{
    MonsterAttackOnCharacter attack = {};
    attack.pCharacter = &member;
    attack.pItemTable = context.pRuntime != nullptr ? context.pRuntime->itemTable() : context.party.itemTable();
    attack.pStandardItemEnchantTable = context.pRuntime != nullptr
        ? context.pRuntime->standardItemEnchantTable() : context.party.standardItemEnchantTable();
    attack.pSpecialItemEnchantTable = context.pRuntime != nullptr
        ? context.pRuntime->specialItemEnchantTable() : context.party.specialItemEnchantTable();
    attack.type = event.damageType;
    attack.melee = event.type == GameplayCombatController::CombatEventType::MonsterMeleeImpact;
    attack.spellId = event.spellId;
    attack.affectsAllParty = event.affectsAllParty;
    attack.monsterLevel = monsterLevel;
    attack.partyCount = int(std::max<size_t>(1, context.party.members().size()));
    attack.missileToken = monsterMissileToken(context, event);
    return attack;
}

MonsterImpactHitCheck resolveMonsterImpactHitCheck(
    const GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event,
    const GameplayCombatActorInfo &sourceActor,
    size_t targetMemberIndex)
{
    MonsterImpactHitCheck result = {};
    result.monsterLevel = sourceActor.monsterLevel;
    result.bolsterAffectsArmorClass = sourceActor.bolsterAffectsPlayerArmorClass;
    result.attackBonus = event.attackBonus > 0 ? event.attackBonus : sourceActor.attackBonus;

    const Character *pMember = context.party.combatant(targetMemberIndex);

    if (pMember == nullptr)
    {
        return result;
    }

    result.baseArmorClass = incomingAttackArmorClass(*pMember, context.pRuntime, context.party);

    if (event.spellId != 0)
    {
        result.baseArmorClass += pMember->magicArmorClassBonus;
    }
    else if (event.type == GameplayCombatController::CombatEventType::MonsterMeleeImpact)
    {
        result.baseArmorClass += pMember->meleeArmorClassBonus;
    }
    else
    {
        result.baseArmorClass += pMember->missileArmorClassBonus;
    }

    result.baseArmorClass = std::max(0, result.baseArmorClass);
    result.adjustedArmorClass =
        gameplayBolsterPlayerArmorClass(
            result.baseArmorClass,
            result.monsterLevel,
            static_cast<int>(std::max<uint32_t>(1, pMember->level)),
            result.bolsterAffectsArmorClass);
    std::mt19937 rng = buildMonsterAttackRng(event, targetMemberIndex, animationTicks(context.pRuntime));
    MonsterAttackOnCharacter attack = monsterAttackOnCharacter(context, event, *pMember, sourceActor.monsterLevel);
    attack.pAttackerFacts = &sourceActor.rulesetFacts;
    attack.armorClass = result.adjustedArmorClass;
    attack.attackBonus = result.attackBonus;
    attack.pRng = &rng;
    result.hit = context.party.rules().combat.monsterAttackLands(attack);
    return result;
}

bool characterEvadesMonsterImpact(
    const GameplayCombatController::PendingCombatEventContext &context,
    const Character &character,
    const GameplayCombatController::CombatEvent &event,
    const std::optional<GameplayCombatActorInfo> &sourceActor,
    size_t targetMemberIndex)
{
    std::mt19937 rng =
        buildMonsterAttackRng(event, targetMemberIndex, animationTicks(context.pRuntime) ^ 0x9e3779b9u);
    MonsterAttackOnCharacter attack =
        monsterAttackOnCharacter(context, event, character, sourceActor ? sourceActor->monsterLevel : 0);
    attack.pAttackerFacts = sourceActor ? &sourceActor->rulesetFacts : nullptr;
    attack.pRng = &rng;
    return context.party.rules().combat.characterEvades(attack);
}

// A personal shield sound through the world's pending sounds (played by name, its placeholder fallback meanwhile).
void playPersonalShieldSound(
    const GameplayCombatController::PendingCombatEventContext &context,
    const MonsterTable *pMonsterTable,
    const std::string &soundName)
{
    EventRuntimeState *pEventRuntimeState =
        context.pWorldRuntime != nullptr ? context.pWorldRuntime->eventRuntimeState() : nullptr;

    if (pEventRuntimeState == nullptr || soundName.empty())
    {
        return;
    }

    EventRuntimeState::PendingSound request = {};
    request.soundScope = SoundScope::World;
    request.soundName = soundName;
    const ShieldSoundDefinition *pSound =
        pMonsterTable != nullptr ? pMonsterTable->shields().findSound(soundName) : nullptr;
    request.fallbackSoundName = pSound != nullptr ? pSound->fallback : std::string();
    pEventRuntimeState->pendingSounds.push_back(std::move(request));
}

bool applyMemberHit(const GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event, const std::optional<GameplayCombatActorInfo> &actor,
    size_t index, int &amount, bool allowUnconscious)
{
    IGameplayWorldRuntime *pWorld = context.pWorldRuntime;
    if (pWorld == nullptr || !pWorld->observesDamage() || !actor || actor->pet || actor->monsterId <= 0
        || event.deathBlast || amount <= 0 || index >= context.party.members().size())
    {
        return context.party.applyDamageToMember(index, amount, "", allowUnconscious);
    }

    const Character &member = context.party.members()[index];
    ModGameplayEvent hit = {};
    hit.actor = actor->actorIndex;
    hit.monster = actor->monsterId;
    hit.member = uint32_t(index);
    hit.spellId = uint32_t(std::max(0, event.spellId));
    hit.damageType = evtDamageTypeFromCombatDamageType(event.damageType);
    hit.ranged = event.type != GameplayCombatController::CombatEventType::MonsterMeleeImpact;
    hit.hpBefore = member.health;
    hit.maxHp = Party::effectiveMaximumHealth(member);
    const bool dead = member.conditions.test(size_t(CharacterCondition::Dead));
    pWorld->modifyDamage(hit, amount);
    const bool applied = context.party.applyDamageToMember(index, amount, "", allowUnconscious);
    pWorld->finishDamage(hit, member.health, !dead && member.conditions.test(size_t(CharacterCondition::Dead)));
    return applied;
}

// The damage of a monster's hit on this party: less for the attack missiles of a monster that spares low-level parties
// (Mm9AiProfile::fullShotLevel).
int shotDamageForPartyLevel(
    const GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event,
    const GameplayCombatActorInfo &sourceActor)
{
    if (event.type != GameplayCombatController::CombatEventType::PartyProjectileImpact || event.spellId != 0
        || event.damage <= 0)
    {
        return event.damage;
    }

    const MonsterTable *pMonsterTable = context.pWorldRuntime->monsterTable();
    const MonsterModifierSet *pModifiers =
        pMonsterTable != nullptr ? pMonsterTable->findModifiers(sourceActor.monsterId) : nullptr;

    return pModifiers != nullptr && pModifiers->mm9Ai
        ? mm9ShotDamage(event.damage, int(context.party.averageLevel()), pModifiers->mm9Ai->fullShotLevel)
        : event.damage;
}

// The member's personal shield takes the hit first (Physical and Energy; every school at Shield Tech Master); what
// passes it reaches the body, Energy from a monster that follows the shield rules (shields.yml) x the exposed
// multiplier once the shield is down (x1.25 at Shield Tech Grandmaster). Members without a shield, hit by monsters
// without a shield profile (every MM6-MM9 monster), take the damage unchanged.
int personalShieldPassedDamage(
    const GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event,
    const std::optional<GameplayCombatActorInfo> &sourceActor,
    size_t memberIndex)
{
    const Character *pMember = context.party.combatant(memberIndex);
    const MonsterTable *pMonsterTable =
        context.pWorldRuntime != nullptr ? context.pWorldRuntime->monsterTable() : nullptr;
    const bool attackerFollowsShieldRules = pMonsterTable != nullptr && sourceActor
        && pMonsterTable->findShieldProfile(sourceActor->monsterId) != nullptr;

    if (pMember == nullptr || event.damage <= 0
        || (pMember->personalShieldCapacity <= 0 && !attackerFollowsShieldRules))
    {
        return event.damage;
    }

    const CharacterSkill *pShieldTech = pMember->findSkill("ShieldTech");
    const SkillMastery shieldTechMastery = pShieldTech != nullptr ? pShieldTech->mastery : SkillMastery::None;
    const bool absorbable = event.damageType == CombatDamageType::Physical
        || event.damageType == CombatDamageType::Energy
        || shieldTechMastery >= SkillMastery::Master;
    int damage = event.damage;

    if (absorbable)
    {
        const Party::PersonalShieldHit hit = context.party.absorbPersonalShieldHit(memberIndex, damage);
        damage = hit.passedDamage;
        const PartyShieldRules &rules = context.party.personalShieldRules();

        if (hit.broke)
        {
            playPersonalShieldSound(context, pMonsterTable, rules.breakSound);
        }
        else if (hit.absorbed)
        {
            playPersonalShieldSound(context, pMonsterTable, rules.hitSound);
        }
    }

    if (attackerFollowsShieldRules && event.damageType == CombatDamageType::Energy && damage > 0
        && pMember->personalShield <= 0.0f)
    {
        const float multiplier = shieldTechMastery >= SkillMastery::Grandmaster
            ? context.party.personalShieldRules().hardenedExposedMultiplier
            : pMonsterTable->shields().exposedEnergyMultiplier();
        damage = int(std::lround(float(damage) * multiplier));
    }

    return damage;
}

int adjustedIncomingDamageForMember(
    const GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event,
    const std::optional<GameplayCombatActorInfo> &sourceActor,
    const Character &member,
    size_t memberIndex,
    bool isPhysicalProjectile,
    int incomingDamage,
    bool coverHalved = false)
{
    std::mt19937 rng = buildMonsterAttackRng(event, memberIndex, animationTicks(context.pRuntime));
    CharacterDamageHit hit = {};
    hit.amount = incomingDamage;
    hit.type = event.damageType;
    hit.pCharacter = &member;
    hit.pItemTable = context.pRuntime != nullptr ? context.pRuntime->itemTable() : context.party.itemTable();
    hit.pStandardItemEnchantTable = context.pRuntime != nullptr
        ? context.pRuntime->standardItemEnchantTable() : context.party.standardItemEnchantTable();
    hit.pSpecialItemEnchantTable = context.pRuntime != nullptr
        ? context.pRuntime->specialItemEnchantTable() : context.party.specialItemEnchantTable();
    // A party's own missile is no monster's attack: it skips the stages that are for those and takes the rules'
    // own-blast stage where they have one.
    const bool partyMissile = partySourced(event);
    hit.monsterAttack = !partyMissile;
    hit.physicalProjectile = isPhysicalProjectile;
    hit.missile =
        event.type == GameplayCombatController::CombatEventType::PartyProjectileImpact && !partyMissile;
    hit.partyMissile = partyMissile;
    hit.partyBlast = event.partyBlast;
    hit.blastDistance = event.blastDistance;
    hit.firedFromDistance = event.firedDistance;
    hit.attackerLevel = sourceActor ? sourceActor->monsterLevel : 0;
    hit.attackerFacts = sourceActor ? sourceActor->rulesetFacts : ActorRulesetFacts{};
    hit.attackerCurrentHp = sourceActor ? sourceActor->currentHp : 0;
    hit.attackerMaxHp = sourceActor ? sourceActor->maxHp : 0;
    hit.attack2 = event.ability == GameplayActorAttackAbility::Attack2;
    hit.deathBlast = event.deathBlast;
    hit.spellId = event.spellId;
    hit.rolledAmount = event.damage;
    hit.attackerDebuffed = sourceActor && sourceActor->damageDebuffed;
    hit.coverHalved = coverHalved;
    hit.partyCount = int(std::max<size_t>(1, context.party.members().size()));
    hit.pRng = &rng;
    // What shields absorb is taken where every hit lands (Party::applyDamageToMember).
    return context.party.rules().combat.damageToCharacter(hit);
}

float recoverySecondsFromTicks(int ticks)
{
    return std::max(0.0f, static_cast<float>(ticks) / 128.0f * OeRealtimeRecoveryScale);
}

uint32_t equippedItemId(const Character &character, EquipmentSlot slot)
{
    switch (slot)
    {
        case EquipmentSlot::OffHand:
            return character.equipment.offHand;
        case EquipmentSlot::MainHand:
            return character.equipment.mainHand;
        case EquipmentSlot::Bow:
            return character.equipment.bow;
        case EquipmentSlot::Armor:
            return character.equipment.armor;
        case EquipmentSlot::Helm:
            return character.equipment.helm;
        case EquipmentSlot::Belt:
            return character.equipment.belt;
        case EquipmentSlot::Cloak:
            return character.equipment.cloak;
        case EquipmentSlot::Gauntlets:
            return character.equipment.gauntlets;
        case EquipmentSlot::Boots:
            return character.equipment.boots;
        case EquipmentSlot::Amulet:
            return character.equipment.amulet;
        case EquipmentSlot::Ring1:
            return character.equipment.ring1;
        case EquipmentSlot::Ring2:
            return character.equipment.ring2;
        case EquipmentSlot::Ring3:
            return character.equipment.ring3;
        case EquipmentSlot::Ring4:
            return character.equipment.ring4;
        case EquipmentSlot::Ring5:
            return character.equipment.ring5;
        case EquipmentSlot::Ring6:
            return character.equipment.ring6;
    }

    return 0;
}

EquippedItemRuntimeState *equippedItemRuntimeState(Character &character, EquipmentSlot slot)
{
    switch (slot)
    {
        case EquipmentSlot::OffHand:
            return &character.equipmentRuntime.offHand;
        case EquipmentSlot::MainHand:
            return &character.equipmentRuntime.mainHand;
        case EquipmentSlot::Bow:
            return &character.equipmentRuntime.bow;
        case EquipmentSlot::Armor:
            return &character.equipmentRuntime.armor;
        case EquipmentSlot::Helm:
            return &character.equipmentRuntime.helm;
        case EquipmentSlot::Belt:
            return &character.equipmentRuntime.belt;
        case EquipmentSlot::Cloak:
            return &character.equipmentRuntime.cloak;
        case EquipmentSlot::Gauntlets:
            return &character.equipmentRuntime.gauntlets;
        case EquipmentSlot::Boots:
            return &character.equipmentRuntime.boots;
        case EquipmentSlot::Amulet:
            return &character.equipmentRuntime.amulet;
        case EquipmentSlot::Ring1:
            return &character.equipmentRuntime.ring1;
        case EquipmentSlot::Ring2:
            return &character.equipmentRuntime.ring2;
        case EquipmentSlot::Ring3:
            return &character.equipmentRuntime.ring3;
        case EquipmentSlot::Ring4:
            return &character.equipmentRuntime.ring4;
        case EquipmentSlot::Ring5:
            return &character.equipmentRuntime.ring5;
        case EquipmentSlot::Ring6:
            return &character.equipmentRuntime.ring6;
    }

    return nullptr;
}

int parseIntegerOrZero(const std::string &text)
{
    if (text.empty())
    {
        return 0;
    }

    try
    {
        return std::stoi(text);
    }
    catch (...)
    {
        return 0;
    }
}

int breakItemSaveBonus(const ItemDefinition &itemDefinition)
{
    return 3 * (static_cast<int>(itemDefinition.rarity) + parseIntegerOrZero(itemDefinition.mod2));
}

bool itemMatchesBreakSpecial(
    const ItemDefinition &itemDefinition,
    MonsterSpecialAttackKind specialAttackKind)
{
    const ItemEnchantCategory category = ItemEnchantRuntime::categoryForItem(itemDefinition);

    switch (specialAttackKind)
    {
        case MonsterSpecialAttackKind::BreakAny:
            return ItemRuntime::isRegularEquipment(itemDefinition);
        case MonsterSpecialAttackKind::BreakArmor:
            return category == ItemEnchantCategory::Armor || category == ItemEnchantCategory::Shield;
        case MonsterSpecialAttackKind::BreakWeapon:
            return category == ItemEnchantCategory::OneHandedWeapon
                || category == ItemEnchantCategory::TwoHandedWeapon
                || category == ItemEnchantCategory::Missile;
        default:
            return false;
    }
}

std::vector<BreakItemCandidate> collectBreakItemCandidates(
    Character &member,
    const ItemTable *pItemTable,
    MonsterSpecialAttackKind specialAttackKind)
{
    std::vector<BreakItemCandidate> candidates;

    if (pItemTable == nullptr)
    {
        return candidates;
    }

    if (specialAttackKind == MonsterSpecialAttackKind::BreakAny)
    {
        for (InventoryItem &item : member.inventory)
        {
            const ItemDefinition *pItemDefinition = pItemTable->get(item.objectDescriptionId);

            if (pItemDefinition != nullptr
                && !item.broken
                && std::find(
                    pItemDefinition->contentEffect.flags.begin(),
                    pItemDefinition->contentEffect.flags.end(),
                    "Everlasting") == pItemDefinition->contentEffect.flags.end()
                && itemMatchesBreakSpecial(*pItemDefinition, specialAttackKind))
            {
                candidates.push_back({&item, nullptr, pItemDefinition});
            }
        }
    }

    for (EquipmentSlot slot : BreakItemEquipmentSlots)
    {
        const uint32_t itemId = equippedItemId(member, slot);
        EquippedItemRuntimeState *pRuntimeState = equippedItemRuntimeState(member, slot);
        const ItemDefinition *pItemDefinition = pItemTable->get(itemId);

        if (itemId != 0
            && pRuntimeState != nullptr
            && pItemDefinition != nullptr
            && !pRuntimeState->broken
            && std::find(
                pItemDefinition->contentEffect.flags.begin(),
                pItemDefinition->contentEffect.flags.end(),
                "Everlasting") == pItemDefinition->contentEffect.flags.end()
            && itemMatchesBreakSpecial(*pItemDefinition, specialAttackKind))
        {
            candidates.push_back({nullptr, pRuntimeState, pItemDefinition, slot});
        }
    }

    return candidates;
}

std::optional<CharacterCondition> conditionForMonsterSpecialAttack(MonsterSpecialAttackKind specialAttackKind)
{
    switch (specialAttackKind)
    {
        case MonsterSpecialAttackKind::Curse:
            return CharacterCondition::Cursed;
        case MonsterSpecialAttackKind::Weak:
            return CharacterCondition::Weak;
        case MonsterSpecialAttackKind::Sleep:
            return CharacterCondition::Asleep;
        case MonsterSpecialAttackKind::Fear:
            return CharacterCondition::Fear;
        case MonsterSpecialAttackKind::Drunk:
            return CharacterCondition::Drunk;
        case MonsterSpecialAttackKind::Insane:
            return CharacterCondition::Insane;
        case MonsterSpecialAttackKind::PoisonWeak:
            return CharacterCondition::PoisonWeak;
        case MonsterSpecialAttackKind::PoisonMedium:
            return CharacterCondition::PoisonMedium;
        case MonsterSpecialAttackKind::PoisonSevere:
            return CharacterCondition::PoisonSevere;
        case MonsterSpecialAttackKind::DiseaseWeak:
            return CharacterCondition::DiseaseWeak;
        case MonsterSpecialAttackKind::DiseaseMedium:
            return CharacterCondition::DiseaseMedium;
        case MonsterSpecialAttackKind::DiseaseSevere:
            return CharacterCondition::DiseaseSevere;
        case MonsterSpecialAttackKind::Paralyze:
            return CharacterCondition::Paralyzed;
        case MonsterSpecialAttackKind::Unconscious:
            return CharacterCondition::Unconscious;
        case MonsterSpecialAttackKind::Dead:
            return CharacterCondition::Dead;
        case MonsterSpecialAttackKind::Petrify:
            return CharacterCondition::Petrified;
        case MonsterSpecialAttackKind::Eradicate:
            return CharacterCondition::Eradicated;
        default:
            return std::nullopt;
    }
}

bool monsterSpecialAttackSetsZeroHealth(MonsterSpecialAttackKind specialAttackKind)
{
    switch (specialAttackKind)
    {
        case MonsterSpecialAttackKind::Unconscious:
        case MonsterSpecialAttackKind::Dead:
        case MonsterSpecialAttackKind::Eradicate:
            return true;

        default:
            return false;
    }
}

FaceAnimationId faceAnimationForMonsterSpecialAttack(MonsterSpecialAttackKind specialAttackKind)
{
    switch (specialAttackKind)
    {
        case MonsterSpecialAttackKind::Curse:
            return FaceAnimationId::Cursed;
        case MonsterSpecialAttackKind::Weak:
            return FaceAnimationId::Weak;
        case MonsterSpecialAttackKind::Sleep:
            return FaceAnimationId::Tired;
        case MonsterSpecialAttackKind::Fear:
            return FaceAnimationId::Afraid;
        case MonsterSpecialAttackKind::Drunk:
            return FaceAnimationId::Drunk;
        case MonsterSpecialAttackKind::Insane:
            return FaceAnimationId::Insane;
        case MonsterSpecialAttackKind::PoisonWeak:
        case MonsterSpecialAttackKind::PoisonMedium:
        case MonsterSpecialAttackKind::PoisonSevere:
            return FaceAnimationId::Poisoned;
        case MonsterSpecialAttackKind::DiseaseWeak:
        case MonsterSpecialAttackKind::DiseaseMedium:
        case MonsterSpecialAttackKind::DiseaseSevere:
            return FaceAnimationId::Diseased;
        case MonsterSpecialAttackKind::Paralyze:
            return FaceAnimationId::Afraid;
        case MonsterSpecialAttackKind::Unconscious:
            return FaceAnimationId::Unconscious;
        case MonsterSpecialAttackKind::Dead:
            return FaceAnimationId::Death;
        case MonsterSpecialAttackKind::Petrify:
            return FaceAnimationId::Stoned;
        case MonsterSpecialAttackKind::Eradicate:
            return FaceAnimationId::Eradicated;
        case MonsterSpecialAttackKind::BreakAny:
        case MonsterSpecialAttackKind::BreakArmor:
        case MonsterSpecialAttackKind::BreakWeapon:
            return FaceAnimationId::ItemBrokenStolen;
        case MonsterSpecialAttackKind::Aging:
            return FaceAnimationId::Aged;
        case MonsterSpecialAttackKind::ManaDrain:
            return FaceAnimationId::SpellPointsDrained;
        default:
            return FaceAnimationId::Damaged;
    }
}

int monsterSpecialAttackSaveBonus(
    const Character &member,
    const CharacterSheetSummary &summary,
    MonsterSpecialAttackKind specialAttackKind,
    const BreakItemCandidate *pBreakCandidate)
{
    switch (specialAttackKind)
    {
        case MonsterSpecialAttackKind::Curse:
            return GameMechanics::primaryStatBonus(summary.personality.actual);
        case MonsterSpecialAttackKind::Weak:
        case MonsterSpecialAttackKind::Sleep:
        case MonsterSpecialAttackKind::Drunk:
        case MonsterSpecialAttackKind::DiseaseWeak:
        case MonsterSpecialAttackKind::DiseaseMedium:
        case MonsterSpecialAttackKind::DiseaseSevere:
        case MonsterSpecialAttackKind::Unconscious:
        case MonsterSpecialAttackKind::Aging:
            return GameMechanics::primaryStatBonus(summary.endurance.actual);
        case MonsterSpecialAttackKind::Insane:
        case MonsterSpecialAttackKind::Paralyze:
        case MonsterSpecialAttackKind::Fear:
            return summary.mindResistance.actual;
        case MonsterSpecialAttackKind::Petrify:
            return summary.earthResistance.actual;
        case MonsterSpecialAttackKind::PoisonWeak:
        case MonsterSpecialAttackKind::PoisonMedium:
        case MonsterSpecialAttackKind::PoisonSevere:
        case MonsterSpecialAttackKind::Dead:
        case MonsterSpecialAttackKind::Eradicate:
            return summary.bodyResistance.actual;
        case MonsterSpecialAttackKind::ManaDrain:
            return (GameMechanics::primaryStatBonus(summary.intellect.actual)
                + GameMechanics::primaryStatBonus(summary.personality.actual)) / 2;
        case MonsterSpecialAttackKind::BreakAny:
        case MonsterSpecialAttackKind::BreakArmor:
        case MonsterSpecialAttackKind::BreakWeapon:
            if (pBreakCandidate != nullptr && pBreakCandidate->pItemDefinition != nullptr)
            {
                return breakItemSaveBonus(*pBreakCandidate->pItemDefinition);
            }
            return 0;
        default:
            break;
    }

    (void)member;
    return 0;
}

bool memberSavesAgainstMonsterSpecialAttack(
    const Character &member,
    const CharacterSheetSummary &summary,
    MonsterSpecialAttackKind specialAttackKind,
    const BreakItemCandidate *pBreakCandidate,
    std::mt19937 &rng)
{
    // MM8 rolls rand() % (stat bonus + Luck bonus + 30) and saves on 30 or more (MM8-Rel.exe 0x48ef5c).
    const int saveCheck = GameMechanics::primaryStatBonus(summary.luck.actual)
        + monsterSpecialAttackSaveBonus(member, summary, specialAttackKind, pBreakCandidate)
        + 30;

    if (saveCheck <= 0)
    {
        return false;
    }

    return std::uniform_int_distribution<int>(0, saveCheck - 1)(rng) >= 30;
}

bool memberImmuneToMonsterSpecialAttack(
    const CharacterSheetSummary &summary,
    MonsterSpecialAttackKind specialAttackKind)
{
    switch (specialAttackKind)
    {
        case MonsterSpecialAttackKind::Insane:
        case MonsterSpecialAttackKind::Paralyze:
        case MonsterSpecialAttackKind::Fear:
            return summary.mindResistance.infinite;

        case MonsterSpecialAttackKind::Petrify:
            return summary.earthResistance.infinite;

        case MonsterSpecialAttackKind::PoisonWeak:
        case MonsterSpecialAttackKind::PoisonMedium:
        case MonsterSpecialAttackKind::PoisonSevere:
        case MonsterSpecialAttackKind::Dead:
        case MonsterSpecialAttackKind::Eradicate:
            return summary.bodyResistance.infinite;

        default:
            return false;
    }
}

// What a monster's hit on a party member may leave, its chance in percent, and the game minutes until it wears off
// (0: until cured).
struct MonsterHitCondition
{
    MonsterSpecialAttackKind kind = MonsterSpecialAttackKind::None;
    int chancePercent = 0;
    float minutes = 0.0f;
};

// A hit by its Spell1 or Spell2 leaves that spell's spell_conditions condition (none without one); a melee hit or a
// single-target Attack1 missile its special attack, at monster level x special attack level percent.
std::optional<MonsterHitCondition> monsterHitCondition(
    const GameplayCombatController::CombatEvent &event,
    const GameplayCombatActorInfo &sourceActor)
{
    const bool projectile = event.type == GameplayCombatController::CombatEventType::PartyProjectileImpact;

    if (projectile && event.spellId != 0)
    {
        const MonsterSpecialAttackKind kind = event.ability == GameplayActorAttackAbility::Spell1
            ? sourceActor.spell1Condition
            : event.ability == GameplayActorAttackAbility::Spell2 ? sourceActor.spell2Condition
                                                                   : MonsterSpecialAttackKind::None;
        if (kind == MonsterSpecialAttackKind::None)
        {
            return std::nullopt;
        }
        const float minutes = event.ability == GameplayActorAttackAbility::Spell1 ? sourceActor.spell1ConditionMinutes
                                                                                  : sourceActor.spell2ConditionMinutes;
        return MonsterHitCondition {kind, int(std::lround(sourceActor.spellConditionChance * 100.0f)), minutes};
    }

    const bool monsterMelee = event.type == GameplayCombatController::CombatEventType::MonsterMeleeImpact;
    const bool attack1Projectile =
        projectile && !event.affectsAllParty && event.ability == GameplayActorAttackAbility::Attack1;

    if ((!monsterMelee && !attack1Projectile)
        || sourceActor.specialAttackKind == MonsterSpecialAttackKind::None
        || sourceActor.specialAttackLevel <= 0
        || sourceActor.monsterLevel <= 0)
    {
        return std::nullopt;
    }

    const int chancePercent = sourceActor.monsterLevel * sourceActor.specialAttackLevel;
    return MonsterHitCondition {sourceActor.specialAttackKind, chancePercent};
}

bool rollMonsterHitCondition(const MonsterHitCondition &condition, std::mt19937 &rng)
{
    return condition.chancePercent >= 100
        || std::uniform_int_distribution<int>(0, 99)(rng) < condition.chancePercent;
}

// A first-person hero's held weapon (main hand, off hand, bow) that the rules' auto-repair would mend anyway (MAW's
// Repair skill) does not break: it would only swap the arms to the other weapon until the next repair tick (user, 2026-11-16).
bool soloKeepsAutoRepairedWeapon(const Party &party, const BreakItemCandidate &candidate)
{
    const bool weapon = candidate.slot
        && (*candidate.slot == EquipmentSlot::MainHand || *candidate.slot == EquipmentSlot::OffHand
            || *candidate.slot == EquipmentSlot::Bow);
    return weapon && candidate.pItemDefinition != nullptr && (party.soloRun() || party.loneHero())
        && party.rules().combat.autoRepairs(party, *candidate.pItemDefinition);
}

bool applyMonsterSpecialAttack(
    GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event,
    const GameplayCombatActorInfo &sourceActor,
    size_t memberIndex)
{
    Character *pMember = context.party.combatant(memberIndex);

    if (pMember == nullptr || pMember->health <= 0)
    {
        return false;
    }

    std::mt19937 rng = buildMonsterAttackRng(
        event,
        memberIndex,
        animationTicks(context.pRuntime) ^ 0x85ebca6bu);

    const std::optional<MonsterHitCondition> hitCondition = monsterHitCondition(event, sourceActor);

    if (!hitCondition
        || !rollMonsterHitCondition(*hitCondition, rng)
        || context.party.rules().combat.monsterMissileRules(monsterMissileToken(context, event)).noSpecialAttack)
    {
        return false;
    }

    const MonsterSpecialAttackKind kind = hitCondition->kind;

    std::vector<BreakItemCandidate> breakCandidates;
    const BreakItemCandidate *pBreakCandidate = nullptr;
    const ItemTable *pItemTable =
        context.pRuntime != nullptr ? context.pRuntime->itemTable() : context.party.itemTable();
    const StandardItemEnchantTable *pStandardItemEnchantTable =
        context.pRuntime != nullptr
            ? context.pRuntime->standardItemEnchantTable()
            : context.party.standardItemEnchantTable();
    const SpecialItemEnchantTable *pSpecialItemEnchantTable =
        context.pRuntime != nullptr
            ? context.pRuntime->specialItemEnchantTable()
            : context.party.specialItemEnchantTable();

    if (kind == MonsterSpecialAttackKind::BreakAny
        || kind == MonsterSpecialAttackKind::BreakArmor
        || kind == MonsterSpecialAttackKind::BreakWeapon)
    {
        breakCandidates = collectBreakItemCandidates(
            *pMember,
            pItemTable,
            kind);

        if (breakCandidates.empty())
        {
            return false;
        }

        pBreakCandidate = &breakCandidates[std::uniform_int_distribution<size_t>(
            0,
            breakCandidates.size() - 1)(rng)];
    }

    const CharacterSheetSummary summary = GameMechanics::buildCharacterSheetSummary(
        *pMember,
        pItemTable,
        pStandardItemEnchantTable,
        pSpecialItemEnchantTable);

    if (memberImmuneToMonsterSpecialAttack(summary, kind)
        || context.party.rules().combat.immuneToMonsterSpecialAttacks(*pMember))
    {
        return false;
    }

    if (memberSavesAgainstMonsterSpecialAttack(
            *pMember,
            summary,
            kind,
            pBreakCandidate,
            rng)
        && !context.party.rules().combat.piercesConditionSave(context.party))
    {
        return false;
    }

    bool applied = false;
    const std::optional<CharacterCondition> condition =
        conditionForMonsterSpecialAttack(kind);

    if (condition)
    {
        const size_t conditionIndex = static_cast<size_t>(*condition);
        const bool alreadyHadCondition =
            conditionIndex < CharacterConditionCount && pMember->conditions.test(conditionIndex);

        if (!alreadyHadCondition && context.party.rules().combat.blocksMonsterCondition(context.party, *condition))
        {
            return false;
        }

        const float gameMinutes = context.pWorldRuntime != nullptr ? context.pWorldRuntime->gameMinutes() : 0.0f;
        const float expireGameMinutes = hitCondition->minutes > 0.0f ? gameMinutes + hitCondition->minutes : 0.0f;
        applied =
            context.party.applyBlockableMemberCondition(memberIndex, *condition, gameMinutes, expireGameMinutes);

        if (applied && monsterSpecialAttackSetsZeroHealth(kind))
        {
            pMember->health = 0;
        }
    }
    else if (kind == MonsterSpecialAttackKind::ManaDrain)
    {
        if (!pMember->manaDrainImmune)
        {
            applied = pMember->spellPoints > 0;
            pMember->spellPoints = 0;
        }
    }
    else if (kind == MonsterSpecialAttackKind::Aging)
    {
        if (!pMember->agingImmune)
        {
            ++pMember->ageModifier;
            applied = true;
        }
    }
    else if (pBreakCandidate != nullptr && soloKeepsAutoRepairedWeapon(context.party, *pBreakCandidate))
    {
        return false;
    }
    else if (pBreakCandidate != nullptr)
    {
        // A hardened item stays a candidate, as in the original game; the attack just fails to break it.
        if (pBreakCandidate->pInventoryItem != nullptr
            && !ItemRuntime::isHardened(pBreakCandidate->pInventoryItem->hardened, *pBreakCandidate->pItemDefinition))
        {
            applied = !pBreakCandidate->pInventoryItem->broken;
            pBreakCandidate->pInventoryItem->broken = true;
        }
        else if (pBreakCandidate->pEquippedRuntime != nullptr
            && !ItemRuntime::isHardened(pBreakCandidate->pEquippedRuntime->hardened, *pBreakCandidate->pItemDefinition))
        {
            applied = !pBreakCandidate->pEquippedRuntime->broken;
            pBreakCandidate->pEquippedRuntime->broken = true;
        }
    }

    if (applied)
    {
        triggerMonsterSpecialPortraitFx(context.pRuntime, memberIndex);
        playMonsterSpecialAttackSound(context.pRuntime, kind);
        triggerPortraitFaceAnimation(
            context.pRuntime,
            memberIndex,
            faceAnimationForMonsterSpecialAttack(kind));
    }

    return applied;
}

void applyIncomingHitSideEffects(
    GameplayCombatController::PendingCombatEventContext &context,
    size_t memberIndex)
{
    context.party.clearMemberCondition(memberIndex, CharacterCondition::Asleep);
}

void applyPainReflection(
    GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event,
    size_t memberIndex,
    int damage)
{
    // Only a monster's hit is sent back: nobody stands behind a party's own missile or an event's.
    if (context.pWorldRuntime == nullptr || damage <= 0
        || event.sourceKind != GameplayProjectileService::ProjectileState::SourceKind::Actor)
    {
        return;
    }

    if (context.party.characterBuff(memberIndex, CharacterBuffId::PainReflection) == nullptr
        || context.party.rules().combat.monsterMissileRules(monsterMissileToken(context, event)).noPainReflection)
    {
        return;
    }

    context.pWorldRuntime->applyReflectedDamageToActor(
        event.sourceId,
        damage,
        event.damageType,
        static_cast<uint32_t>(memberIndex));
}

} // namespace

GameplayCombatController::CombatEvent GameplayCombatController::buildMonsterMeleeImpactEvent(
    uint32_t sourceId,
    int damage,
    int attackBonus,
    CombatDamageType damageType,
    GameplayActorAttackAbility ability)
{
    CombatEvent event = {};
    event.type = CombatEventType::MonsterMeleeImpact;
    event.sourceId = sourceId;
    event.damage = damage;
    event.attackBonus = attackBonus;
    event.damageType = damageType;
    event.ability = ability;
    return event;
}

GameplayCombatController::CombatEvent GameplayCombatController::buildMonsterRangedReleaseEvent(
    uint32_t sourceId,
    int damage,
    CombatDamageType damageType)
{
    CombatEvent event = {};
    event.type = CombatEventType::MonsterRangedRelease;
    event.sourceId = sourceId;
    event.damage = damage;
    event.damageType = damageType;
    return event;
}

GameplayCombatController::CombatEvent GameplayCombatController::buildPartyProjectileImpactEvent(
    uint32_t sourceId,
    int damage,
    int attackBonus,
    int spellId,
    bool affectsAllParty,
    CombatDamageType damageType,
    GameplayActorAttackAbility ability)
{
    CombatEvent event = {};
    event.type = CombatEventType::PartyProjectileImpact;
    event.sourceId = sourceId;
    event.damage = damage;
    event.attackBonus = attackBonus;
    event.spellId = spellId;
    event.affectsAllParty = affectsAllParty;
    event.damageType = damageType;
    event.ability = ability;
    return event;
}

GameplayCombatController::CombatEvent GameplayCombatController::buildPartyProjectileActorImpactEvent(
    uint32_t sourceId,
    uint32_t sourcePartyMemberIndex,
    uint32_t targetActorId,
    int damage,
    CombatDamageType damageType,
    int spellId,
    bool hit,
    bool killed,
    bool critical,
    std::shared_ptr<bool> hitCredit)
{
    CombatEvent event = {};
    event.type = CombatEventType::PartyProjectileActorImpact;
    event.sourceId = sourceId;
    event.sourcePartyMemberIndex = sourcePartyMemberIndex;
    event.targetActorId = targetActorId;
    event.damage = hit ? damage : 0;
    event.damageType = damageType;
    event.spellId = spellId;
    event.hit = hit;
    event.killed = killed;
    event.critical = hit && critical;
    event.hitCredit = std::move(hitCredit);
    return event;
}

bool GameplayCombatController::partyHitLands(int appliedDamage, bool stunsTarget)
{
    return appliedDamage > 0 || stunsTarget;
}

std::string GameplayCombatController::formatPartyProjectileActorImpactStatusText(
    const std::string &sourceName,
    const std::string &targetName,
    const CombatEvent &event,
    const CombatRules *pRules,
    int monstersHit,
    int totalDamage,
    double totalWeaponDamage,
    const Character *pShooter,
    const std::string &abilityName)
{
    const std::string text = partyProjectileImpactText(
        sourceName, targetName, event, pRules, monstersHit, totalDamage, totalWeaponDamage, pShooter, abilityName);
    const std::string infusion = ClassWeapons::infusionElementName(event.infusionType);

    // The Marksman's Elemental infusion names its element after the line (a separate sentence for translators).
    if (text.empty() || infusion.empty())
    {
        return text;
    }

    return text + " " + Engine::tr("(infusion: {element})", {{"element", infusion}});
}

std::string GameplayCombatController::partyProjectileImpactText(
    const std::string &sourceName,
    const std::string &targetName,
    const CombatEvent &event,
    const CombatRules *pRules,
    int monstersHit,
    int totalDamage,
    double totalWeaponDamage,
    const Character *pShooter,
    const std::string &abilityName)
{
    if (!event.hit)
    {
        return {};
    }

    if (pRules != nullptr && (event.killed || partyHitLands(event.damage, false)))
    {
        PartyHitStatus status;
        status.attackerName = sourceName;
        status.targetName = targetName;
        status.damage = monstersHit >= 2 ? totalDamage : event.damage;
        status.killed = event.killed;
        status.critical = event.critical;
        status.missile = true;
        status.spellId = uint32_t(std::max(0, event.spellId));
        status.monstersHit = monstersHit;
        status.weaponDamage = monstersHit >= 2 ? totalWeaponDamage : event.weaponDamage;
        status.pAttacker = pShooter;

        if (const std::optional<std::string> text = pRules->partyHitStatusText(status))
        {
            return *text;
        }
    }

    if (event.killed)
    {
        return Engine::tr("{attacker} inflicts {damage} points killing {target}",
            {{"attacker", abilityName.empty() ? sourceName : abilityName}, {"damage", int64_t(event.damage)},
                {"target", targetName}});
    }

    if (!partyHitLands(event.damage, false))
    {
        return {};
    }

    // A class ability's missile is no shot: it names the ability, as MAW's line does.
    if (!abilityName.empty())
    {
        return Engine::tr("{spell} hits {target} for {damage} points",
            {{"spell", abilityName}, {"target", targetName}, {"damage", int64_t(event.damage)}});
    }

    return Engine::tr("{attacker} shoots {target} for {damage} points",
        {{"attacker", sourceName}, {"target", targetName}, {"damage", int64_t(event.damage)}});
}

std::string GameplayCombatController::formatPartyAttackStatusText(
    const std::string &attackerName,
    const std::string &targetName,
    const CharacterAttackResult &attack,
    bool killed,
    std::optional<int> appliedDamage,
    const CombatRules *pRules,
    const Character *pAttacker)
{
    if (!attack.canAttack)
    {
        return {};
    }

    if (attack.resolvesOnImpact)
    {
        return {};
    }

    if (targetName.empty())
    {
        return {};
    }

    if (!attack.hit)
    {
        return {};
    }

    const int statusDamage = std::max(0, appliedDamage.value_or(attack.damage));

    if (pRules != nullptr && (killed || partyHitLands(statusDamage, attack.stunTarget)))
    {
        PartyHitStatus status;
        status.attackerName = attackerName;
        status.targetName = targetName;
        status.damage = statusDamage;
        status.killed = killed;
        status.critical = attack.criticalDamage;
        status.missile = attack.mode == CharacterAttackMode::Bow || attack.mode == CharacterAttackMode::Wand
            || attack.mode == CharacterAttackMode::Blaster || attack.mode == CharacterAttackMode::DragonBreath;
        status.pAttacker = pAttacker;

        if (const std::optional<std::string> text = pRules->partyHitStatusText(status))
        {
            return *text;
        }
    }

    if (killed)
    {
        return Engine::tr("{attacker} inflicts {damage} points killing {target}",
            {{"attacker", attackerName}, {"damage", int64_t(statusDamage)}, {"target", targetName}});
    }

    if (!partyHitLands(statusDamage, attack.stunTarget))
    {
        return {};
    }

    if (attack.paralyzeTarget)
    {
        return Engine::tr("{attacker} paralyzes {target}", {{"attacker", attackerName}, {"target", targetName}});
    }

    if (attack.stunTarget)
    {
        return Engine::tr("{attacker} stuns {target}", {{"attacker", attackerName}, {"target", targetName}});
    }

    if (attack.mode == CharacterAttackMode::Bow
        || attack.mode == CharacterAttackMode::Wand
        || attack.mode == CharacterAttackMode::Blaster
        || attack.mode == CharacterAttackMode::DragonBreath)
    {
        return Engine::tr("{attacker} shoots {target} for {damage} points",
            {{"attacker", attackerName}, {"target", targetName}, {"damage", int64_t(statusDamage)}});
    }

    return Engine::tr("{attacker} hits {target} for {damage} damage",
        {{"attacker", attackerName}, {"target", targetName}, {"damage", int64_t(statusDamage)}});
}

namespace
{
// A party hit for the playthrough statistics: the damage by school and member, and the kill's credit.
void recordPartyHitStatistics(
    Party &party,
    size_t memberIndex,
    CombatDamageType damageType,
    int damage,
    bool critical,
    bool killed,
    StatKillMethod method,
    const std::string &source,
    const std::string &target)
{
    PlaythroughStatistics *pStatistics = party.statistics();

    if (pStatistics == nullptr)
    {
        return;
    }

    // MM9 hirelings fight beside the members; their hits count for the party, not for a member.
    const bool member = memberIndex < party.members().size() && !party.isHirelingCombatant(memberIndex);
    const StatMemberRef memberRef = member ? party.statsMember(memberIndex) : StatMemberRef{};
    const StatMemberRef *pMember = member ? &memberRef : nullptr;

    if (damage > 0)
    {
        pStatistics->recordDamageDealt(pMember, size_t(damageType), uint64_t(damage), critical, source, target);
    }

    if (killed)
    {
        pStatistics->recordKillCredit(pMember, method);
    }
}

StatDamageTakenKind monsterHitKind(const GameplayCombatController::CombatEvent &event)
{
    if (event.type == GameplayCombatController::CombatEventType::MonsterMeleeImpact)
    {
        return StatDamageTakenKind::Melee;
    }

    return event.spellId > 0 ? StatDamageTakenKind::Spell : StatDamageTakenKind::Missile;
}
}

void GameplayCombatController::handlePartyAttackPresentation(
    GameplayScreenRuntime *pRuntime,
    const PartyAttackPresentation &attack)
{
    GAMEPLAY_COMBAT_TRACE_BLOCK(
    {
        std::ostringstream out;
        out << "party_attack_attempt"
            << " member_index=" << attack.memberIndex
            << " attacker=\"" << attack.attackerName << "\""
            << " target=\"" << attack.targetName << "\""
            << " action_performed=" << boolText(attack.actionPerformed)
            << " attacked=" << boolText(attack.attacked)
            << " had_melee_target=" << boolText(attack.hadMeleeTarget)
            << " mode=" << characterAttackModeName(attack.attack.mode)
            << " can_attack=" << boolText(attack.attack.canAttack)
            << " hit=" << boolText(attack.attack.hit)
            << " resolves_on_impact=" << boolText(attack.attack.resolvesOnImpact)
            << " raw_damage=" << attack.attack.damage
            << " applied_damage=";
        if (attack.appliedDamage)
        {
            out << *attack.appliedDamage;
        }
        else
        {
            out << "none";
        }
        out << " attack_bonus=" << attack.attack.attackBonus
            << " target_ac=" << attack.attack.targetArmorClass
            << " target_distance=" << attack.attack.targetDistance
            << " recovery_seconds=" << attack.attack.recoverySeconds
            << " skill_level=" << attack.attack.skillLevel
            << " skill_mastery=" << attack.attack.skillMastery
            << " spell_id=" << attack.attack.spellId
            << " damage_type=" << combatDamageTypeName(attack.attack.damageType)
            << " critical=" << boolText(attack.attack.criticalDamage)
            << " stun=" << boolText(attack.attack.stunTarget)
            << " paralyze=" << boolText(attack.attack.paralyzeTarget)
            << " halve_target_ac=" << boolText(attack.attack.halveTargetArmorClass)
            << " killed=" << boolText(attack.killed)
            << " target_strong_enemy=" << boolText(attack.targetStrongEnemy);
        gameplayCombatTraceWrite(out.str());
    });

    if (attack.actionPerformed)
    {
        if (attack.attack.mode == CharacterAttackMode::Melee)
        {
            if (attack.hadMeleeTarget)
            {
                SpeechId speechId =
                    attack.attacked && attack.attack.hit ? SpeechId::AttackHit : SpeechId::AttackMiss;

                if (attack.killed)
                {
                    speechId = attack.targetStrongEnemy ? SpeechId::KillStrongEnemy : SpeechId::KillWeakEnemy;
                }

                triggerPortraitFaceAnimation(
                    pRuntime,
                    attack.memberIndex,
                    attack.attacked && attack.attack.hit ? FaceAnimationId::AttackHit : FaceAnimationId::AttackMiss);
                playSpeechReaction(pRuntime, attack.memberIndex, speechId, false);
            }
        }
        else
        {
            triggerPortraitFaceAnimation(pRuntime, attack.memberIndex, FaceAnimationId::Shoot);
            playSpeechReaction(pRuntime, attack.memberIndex, SpeechId::Shoot, false);
        }
    }

    // A successful hit roll can still be refused by the world, e.g. a protected pet.
    if (!attack.attacked)
    {
        return;
    }

    const std::string status = formatPartyAttackStatusText(
        attack.attackerName,
        displayedActorName(attack.targetName),
        attack.attack,
        attack.killed,
        attack.appliedDamage,
        &boundGameRules().combat,
        pRuntime != nullptr && pRuntime->party() != nullptr ? pRuntime->party()->member(attack.memberIndex) : nullptr);
    showHitStatus(pRuntime, status);

    // Missiles sound their criticals where they land (handlePendingCombatEvents).
    if (pRuntime != nullptr && attack.actionPerformed && attack.attack.mode == CharacterAttackMode::Melee
        && attack.attack.hit && attack.attack.criticalDamage && attack.appliedDamage
        && *attack.appliedDamage > 0)
    {
        pRuntime->playCriticalHitSound();
    }

    if (pRuntime != nullptr && pRuntime->party() != nullptr && attack.actionPerformed
        && attack.attack.mode == CharacterAttackMode::Melee && attack.attack.hit
        && attack.appliedDamage)
    {
        recordPartyHitStatistics(*pRuntime->party(), attack.memberIndex, attack.attack.damageType,
            *attack.appliedDamage, attack.attack.criticalDamage, attack.killed, StatKillMethod::Melee, "melee",
            attack.targetName);
    }

    // Missiles and spells are logged when they land (handlePendingCombatEvents).
    CombatLog *pLog = recordingCombatLog();

    if (pLog != nullptr && attack.actionPerformed && attack.attack.mode == CharacterAttackMode::Melee
        && attack.attack.hit && attack.appliedDamage && *attack.appliedDamage > 0)
    {
        CombatLogEntry entry;
        entry.kind = CombatLogKind::Dealt;
        entry.attacker = attack.attackerName;
        entry.verb = "hits";
        entry.target = displayedActorName(attack.targetName);
        entry.amount = *attack.appliedDamage;
        entry.critical = attack.attack.criticalDamage;
        entry.killed = attack.killed;
        pLog->add(std::move(entry));
    }
}

namespace
{
// A monster's hit on a party member, for the combat log: "<monster> hits <member> for N", killing when it fell.
void logMonsterHit(
    GameplayCombatController::PendingCombatEventContext &context,
    const GameplayCombatController::CombatEvent &event,
    const std::optional<GameplayCombatActorInfo> &sourceActor,
    size_t memberIndex,
    int damage)
{
    const Character *pMember = context.party.combatant(memberIndex);
    CombatLog *pLog = recordingCombatLog();

    if (pLog == nullptr || pMember == nullptr || damage <= 0)
    {
        return;
    }

    CombatLogEntry entry;
    entry.kind = CombatLogKind::Taken;

    if (partySourced(event))
    {
        // The party's own blast has no attacker but the spell: "Fireball hits Lys 91".
        entry.attacker = event.spellId > 0 ? combatLogSpellName(contextSpellTable(context), event.spellId)
                                           : Engine::tr("An explosion");
        entry.verb = "hits";
    }
    else
    {
        entry.attacker = sourceActor && !sourceActor->displayName.empty()
            ? displayedActorName(sourceActor->displayName)
            : Engine::tr("A monster");
        entry.verb = event.type == GameplayCombatController::CombatEventType::MonsterMeleeImpact ? "hits"
            : event.spellId > 0                                                                    ? "casts"
                                                                                                   : "shoots";
        entry.spell = event.spellId > 0 ? combatLogSpellName(context.pRuntime, event.spellId) : std::string();
    }

    entry.target = pMember->displayName();
    entry.amount = damage;
    entry.killed = pMember->conditions.test(size_t(CharacterCondition::Dead))
        || pMember->conditions.test(size_t(CharacterCondition::Eradicated));
    pLog->add(std::move(entry));
}
}

void GameplayCombatController::handlePendingCombatEvents(
    PendingCombatEventContext &context,
    const std::vector<CombatEvent> &events)
{
    // A spell that hit several monsters in one frame (an area spell's explosion): the status line can give its total.
    std::vector<std::pair<std::pair<uint32_t, int>, std::pair<int, int>>> spellTotals;
    std::vector<std::pair<uint32_t, int>> loggedSpellTotals;
    // The status line's count is of distinct monsters, and a Carnage bow's exploding arrows (a party arrow of a wearer
    // of ExplosiveArrows; a blaster's shot is energy) count like a spell (MAW's total message, Damage.lua:1560-1593).
    struct StatusTotal
    {
        std::pair<uint32_t, int> key;
        std::vector<uint32_t> targets;
        int damage = 0;
        // The part of it the caster's weapon added (MAW's Spellstrike).
        double weaponDamage = 0;
    };
    std::vector<StatusTotal> statusTotals;

    for (const CombatEvent &event : events)
    {
        if (event.type != CombatEventType::PartyProjectileActorImpact || !event.hit)
        {
            continue;
        }

        const Character *pShooter = context.party.combatant(event.sourcePartyMemberIndex);
        const bool explosiveArrow = event.spellId == 0 && event.damageType != CombatDamageType::Irresistible
            && pShooter != nullptr && pShooter->equippedItemEffectFlags.contains("ExplosiveArrows");

        if (event.spellId > 0 || explosiveArrow)
        {
            const std::pair<uint32_t, int> statusKey(event.sourcePartyMemberIndex, event.spellId);
            auto status = std::find_if(statusTotals.begin(), statusTotals.end(),
                [&statusKey](const StatusTotal &entry) { return entry.key == statusKey; });

            if (status == statusTotals.end())
            {
                status = statusTotals.insert(statusTotals.end(), StatusTotal{statusKey, {}, 0});
            }

            if (std::find(status->targets.begin(), status->targets.end(), event.targetActorId) == status->targets.end())
            {
                status->targets.push_back(event.targetActorId);
            }

            status->damage += event.damage;
            status->weaponDamage += event.weaponDamage;
        }

        if (event.spellId <= 0)
        {
            continue;
        }

        const std::pair<uint32_t, int> key(event.sourcePartyMemberIndex, event.spellId);
        const auto found = std::find_if(spellTotals.begin(), spellTotals.end(),
            [&key](const auto &entry) { return entry.first == key; });

        if (found == spellTotals.end())
        {
            spellTotals.push_back({key, {1, event.damage}});
        }
        else
        {
            found->second.first += 1;
            found->second.second += event.damage;
        }
    }

    for (const CombatEvent &recordedEvent : events)
    {
        CombatEvent event = recordedEvent;

        if (event.type == CombatEventType::PartyProjectileActorImpact)
        {
            const Character *pSourceMember = context.party.combatant(event.sourcePartyMemberIndex);
            const std::optional<GameplayCombatActorInfo> targetActor = resolveActor(context, event.targetActorId);
            const std::string sourceName = pSourceMember != nullptr && !pSourceMember->name.empty()
                ? pSourceMember->displayName()
                : Engine::tr("party");
            const std::string targetName = targetActor ? targetActor->displayName : "monster";
            const std::string displayedTargetName =
                targetActor ? displayedActorName(targetActor->displayName) : Engine::tr("monster");

            GAMEPLAY_COMBAT_TRACE_BLOCK(
            {
                std::ostringstream out;
                out << "party_projectile_actor_result"
                    << " source_name=\"" << sourceName << "\""
                    << " target_name=\"" << targetName << "\"";
                appendCombatEventSummary(out, event);
                appendActorSummary(out, targetActor);
                if (pSourceMember != nullptr)
                {
                    out << " source_member_name=\"" << pSourceMember->name << "\""
                        << " source_member_health=" << pSourceMember->health
                        << " source_member_level=" << pSourceMember->level
                        << " source_member_luck=" << pSourceMember->luck;
                }
                out << " result=" << (!event.hit ? "missed" : event.killed ? "killed" : "hit")
                    << " final_damage=" << event.damage;
                gameplayCombatTraceWrite(out.str());
            });

            if (!event.hit || (!event.killed && !partyHitLands(event.damage, false)))
            {
                triggerPortraitFaceAnimation(
                    context.pRuntime,
                    event.sourcePartyMemberIndex,
                    FaceAnimationId::AttackMiss);
                playSpeechReaction(context.pRuntime, event.sourcePartyMemberIndex, SpeechId::AttackMiss, false);
            }
            else if (event.killed)
            {
                triggerPortraitFaceAnimation(
                    context.pRuntime,
                    event.sourcePartyMemberIndex,
                    FaceAnimationId::AttackHit);
                SpeechId speechId = SpeechId::AttackHit;

                if ((animationTicks(context.pRuntime) + event.targetActorId) % 100u < KillSpeechChancePercent)
                {
                    speechId = targetActor && targetActor->maxHp >= 100
                        ? SpeechId::KillStrongEnemy
                        : SpeechId::KillWeakEnemy;
                }

                playSpeechReaction(context.pRuntime, event.sourcePartyMemberIndex, speechId, false);
            }
            else
            {
                triggerPortraitFaceAnimation(
                    context.pRuntime,
                    event.sourcePartyMemberIndex,
                    FaceAnimationId::AttackHit);
                playSpeechReaction(context.pRuntime, event.sourcePartyMemberIndex, SpeechId::AttackHit, false);
            }

            const auto total = std::find_if(spellTotals.begin(), spellTotals.end(),
                [&event](const auto &entry)
                {
                    return entry.first == std::pair<uint32_t, int>(event.sourcePartyMemberIndex, event.spellId);
                });
            const int monstersHit = total != spellTotals.end() ? total->second.first : 1;
            const auto statusTotal = std::find_if(statusTotals.begin(), statusTotals.end(),
                [&event](const StatusTotal &entry)
                {
                    return event.hit
                        && entry.key == std::pair<uint32_t, int>(event.sourcePartyMemberIndex, event.spellId);
                });

            // An area spell's hits are one line with their total, logged once (its first hit), without stages.
            if (CombatLog *pLog = recordingCombatLog(); pLog != nullptr && event.hit && event.damage > 0)
            {
                CombatLogEntry entry;
                entry.kind = CombatLogKind::Dealt;
                entry.attacker = sourceName;
                entry.verb = event.spellId > 0 ? "casts" : "shoots";
                entry.spell = event.spellId > 0 ? combatLogSpellName(context.pRuntime, event.spellId) : std::string();
                entry.target = displayedTargetName;
                entry.amount = event.damage;
                entry.critical = event.critical;
                entry.killed = event.killed;

                if (monstersHit <= 1)
                {
                    pLog->add(std::move(entry));
                }
                else if (std::find(loggedSpellTotals.begin(), loggedSpellTotals.end(), total->first)
                    == loggedSpellTotals.end())
                {
                    loggedSpellTotals.push_back(total->first);
                    entry.target = Engine::trn("{count} monster", "{count} monsters", uint64_t(monstersHit),
                        {{"count", monstersHit}});
                    entry.amount = total->second.second;
                    entry.killed = false;
                    pLog->add(std::move(entry), false);
                }
            }

            if (event.hit)
            {
                recordPartyHitStatistics(context.party, event.sourcePartyMemberIndex, event.damageType, event.damage,
                    event.critical, event.killed, event.spellId > 0 ? StatKillMethod::Spell : StatKillMethod::Missile,
                    event.spellId > 0 ? englishSpellName(context.pRuntime, event.spellId) : std::string("missile"),
                    targetName);
            }

            // A member's missile or spell that killed fills a class bar (ClassResources.h); a hireling has none.
            if (event.hit && event.killed && !context.party.isHirelingCombatant(event.sourcePartyMemberIndex))
            {
                if (Character *pKiller = context.party.member(event.sourcePartyMemberIndex))
                {
                    ClassResources::killed(*pKiller);
                }
            }

            // Thunder Bolt's hammer stuns the monster it struck and left standing (ClassAbilityCasts.h).
            if (event.hit && !event.killed && event.spellId == int(spellIdValue(SpellId::RunesThunderBolt))
                && targetActor && context.pWorldRuntime != nullptr)
            {
                for (size_t actorIndex = 0; actorIndex < context.pWorldRuntime->mapActorCount(); ++actorIndex)
                {
                    GameplayRuntimeActorState state;

                    if (context.pWorldRuntime->actorRuntimeState(actorIndex, state)
                        && state.actorId == targetActor->actorId)
                    {
                        thunderBoltStruck(context.party, *context.pWorldRuntime, event.sourcePartyMemberIndex,
                            actorIndex);
                        break;
                    }
                }
            }

            // Only rules with hit effects need the hit, and its actor found by a scan of the map's actors (STD3-4).
            // A hireling's missile has none of the members' hit effects (rulesets' skills and items).
            // Finger of Death's execution awards normal kill credit without triggering effects on damage.
            if (event.hit && !event.execution && event.damage > 0 && targetActor
                && (targetActor->rulesetFacts.bossAffix != 0 || context.party.rules().combat.usesPartyHitEffects())
                && !context.party.isHirelingCombatant(event.sourcePartyMemberIndex))
            {
                PartyHitOnMonster hit;
                hit.memberIndex = event.sourcePartyMemberIndex;
                hit.pTarget = &targetActor->rulesetFacts;
                hit.damage = event.damage;
                hit.type = event.damageType;
                hit.spellId = uint32_t(std::max(0, event.spellId));
                hit.killed = event.killed;
                hit.critical = event.critical;
                hit.pWorld = context.pWorldRuntime;

                for (size_t actorIndex = 0; context.pWorldRuntime != nullptr
                     && actorIndex < context.pWorldRuntime->mapActorCount();
                     ++actorIndex)
                {
                    GameplayRuntimeActorState state;

                    if (context.pWorldRuntime->actorRuntimeState(actorIndex, state)
                        && state.actorId == targetActor->actorId)
                    {
                        hit.targetActorIndex = actorIndex;
                        break;
                    }
                }

                context.party.rules().combat.applyPartyHitEffects(context.party, hit);
            }

            // After the hit effects: the line tells what they healed (MAW's Spellstrike channeled heals).
            const std::string status = formatPartyProjectileActorImpactStatusText(sourceName, displayedTargetName,
                event,
                &context.party.rules().combat,
                statusTotal != statusTotals.end() ? int(statusTotal->targets.size()) : 1,
                statusTotal != statusTotals.end() ? statusTotal->damage : event.damage,
                statusTotal != statusTotals.end() ? statusTotal->weaponDamage : event.weaponDamage,
                pSourceMember,
                event.spellId > 0 && isClassAbilitySpell(uint32_t(event.spellId))
                    ? combatLogSpellName(contextSpellTable(context), event.spellId)
                    : std::string());
            showHitStatus(context.pRuntime, status);

            // A weapon's missile (arrow, bolt, blaster shot), not a spell: one sound for the volley however many of
            // its arrows were critical (playCriticalHitSound).
            if (context.pRuntime != nullptr && event.critical && event.spellId <= 0 && event.damage > 0)
            {
                context.pRuntime->playCriticalHitSound();
            }

            // A solo run's ordinary bow attack: its first arrow to hit a monster takes the talents' cooldown_per_hit
            // off their cooldowns (Multishot).
            if (event.hit && event.damage > 0 && event.hitCredit && *event.hitCredit)
            {
                *event.hitCredit = false;

                if (Character *pShooter = context.party.member(event.sourcePartyMemberIndex))
                {
                    shortenTalentCooldowns(soloTalentTable(), *pShooter, true);
                }
            }

            // Each critical arrow of that attack takes cooldown_per_crit off (Power Shot). Only the attack's own arrows
            // carry the credit: a Chaining Arrows leap drops it, and a leap is never critical.
            if (event.hit && event.damage > 0 && event.critical && event.hitCredit)
            {
                if (Character *pShooter = context.party.member(event.sourcePartyMemberIndex))
                {
                    shortenTalentCooldownsOnCritical(soloTalentTable(), *pShooter);
                }
            }

            if (event.hit
                && event.damage > 0
                && event.spellId == 0
                && pSourceMember != nullptr
                && pSourceMember->vampiricHealFraction > 0.0f)
            {
                context.party.healMember(
                    event.sourcePartyMemberIndex,
                    std::max(1, static_cast<int>(
                        std::round(static_cast<float>(event.damage) * pSourceMember->vampiricHealFraction))));
            }

            // Hesper's Siphoner: its share of the damage, missiles and spells alike, back as HP and SP over 2 s.
            if (event.hit && event.damage > 0 && pSourceMember != nullptr && pSourceMember->implantSiphonPercent > 0.0f)
            {
                context.party.addImplantSiphon(event.sourcePartyMemberIndex, event.damage);
            }

            continue;
        }

        if (event.type != CombatEventType::MonsterMeleeImpact
            && event.type != CombatEventType::PartyProjectileImpact)
        {
            continue;
        }

        // Every blow, missile, blast and charge at a party lands here: none hurts one whose player watches a cinematic
        // and cannot answer (OY-866). What the party's own missiles do to monsters is worked out above as ever.
        if (context.party.watchingCinematic())
        {
            continue;
        }

        uint32_t sourceAttackPreferences = 0;

        // A party's own missile has no monster behind it: no attack preferences, hit roll, evasion, cover, special
        // attack, hit effects or reflection, and its name is the spell's.
        const bool ownMissile = partySourced(event);
        const std::optional<GameplayCombatActorInfo> sourceActor = resolveSourceActor(context, event);
        const std::string damageCause = sourceActor ? sourceActor->displayName
            : ownMissile                           ? ownMissileCause(context, event)
                                                   : std::string();
        if (sourceActor)
        {
            sourceAttackPreferences = sourceActor->attackPreferences;
            event.damage = shotDamageForPartyLevel(context, event, *sourceActor);
        }

        std::optional<size_t> targetMemberIndex = context.coveringMember;
        bool coverHalved = false;

        if (!event.affectsAllParty && !targetMemberIndex)
        {
            targetMemberIndex = sourceActor
                ? context.party.rules().combat.monsterAttackTarget(context.party, sourceActor->rulesetFacts)
                : std::nullopt;

            // A target the rules chose cannot be covered (MAW's Fixator).
            if (!targetMemberIndex)
            {
                targetMemberIndex = context.party.chooseMonsterAttackTarget(
                    sourceAttackPreferences,
                    event.sourceId ^ static_cast<uint32_t>(event.damage) ^ static_cast<uint32_t>(event.spellId));

                // Some missiles strike a conscious member at random instead (MAW's elemental missiles).
                if (context.party.rules().combat.monsterMissileRules(monsterMissileToken(context, event)).randomTarget)
                {
                    std::vector<size_t> conscious;

                    for (size_t memberIndex = 0; memberIndex < context.party.members().size(); ++memberIndex)
                    {
                        if (GameMechanics::canAct(*context.party.member(memberIndex)))
                        {
                            conscious.push_back(memberIndex);
                        }
                    }

                    if (!conscious.empty())
                    {
                        std::mt19937 targetRng =
                            buildMonsterAttackRng(event, 0x51ed270bu, animationTicks(context.pRuntime));
                        targetMemberIndex =
                            conscious[std::uniform_int_distribution<size_t>(0, conscious.size() - 1)(targetRng)];
                    }
                }

                if (targetMemberIndex && sourceActor)
                {
                    std::mt19937 coverRng =
                        buildMonsterAttackRng(event, *targetMemberIndex + 16, animationTicks(context.pRuntime));
                    const std::optional<CoverOutcome> cover = context.party.rules().combat.coverMonsterAttack(
                        context.party,
                        MonsterAttackCover {*targetMemberIndex, event.spellId != 0, event.damageType, &coverRng});

                    if (!cover && context.coverByOthers)
                    {
                        const Character *pTarget = context.party.combatant(*targetMemberIndex);

                        if (pTarget != nullptr && context.coverByOthers(recordedEvent, *pTarget))
                        {
                            if (context.pRuntime != nullptr)
                            {
                                context.pRuntime->triggerPortraitEventFxWithoutSpeech(
                                    *targetMemberIndex, PortraitFxEventKind::Cover);
                            }

                            continue;
                        }
                    }

                    if (cover)
                    {
                        const Character *pCoverer = context.party.member(cover->memberIndex);
                        const Character *pCovered = context.party.member(*targetMemberIndex);

                        if (pCoverer != nullptr && pCovered != nullptr)
                        {
                            const std::string text = coverText(*pCoverer, cover->halved ? nullptr : pCovered);
                            showHitStatus(context.pRuntime, text);

                            if (context.tellPlayer)
                            {
                                context.tellPlayer(text);
                            }

                            logCover(*pCoverer, cover->halved ? nullptr : pCovered);
                        }

                        // As MAW shows it (zzMaw-Monsters.lua:3970-3971): the Shield spell's portrait flash on the
                        // member the blow was meant for (SetPlayerBuffAnim, Shield) and the skill-increase face on
                        // the coverer (ShowFaceAnimation(14)).
                        if (context.pRuntime != nullptr)
                        {
                            context.pRuntime->triggerPortraitEventFxWithoutSpeech(
                                *targetMemberIndex, PortraitFxEventKind::Cover);
                            triggerPortraitFaceAnimation(
                                context.pRuntime, cover->memberIndex, FaceAnimationId::SkillIncreased);
                        }

                        targetMemberIndex = cover->memberIndex;
                        coverHalved = cover->halved;
                    }
                }
            }
        }

        Character *pTargetMember = targetMemberIndex ? context.party.combatant(*targetMemberIndex) : nullptr;
        const bool needsArmorHitRoll = monsterImpactRequiresArmorHitRoll(event, sourceActor);

        std::optional<MonsterImpactHitCheck> hitCheck = std::nullopt;
        if (needsArmorHitRoll && targetMemberIndex.has_value() && sourceActor)
        {
            hitCheck = resolveMonsterImpactHitCheck(context, event, *sourceActor, *targetMemberIndex);
        }

        if (hitCheck && !hitCheck->hit)
        {
            GAMEPLAY_COMBAT_TRACE_BLOCK(
            {
                std::ostringstream out;
                out << "monster_attack_result result=missed";
                appendCombatEventSummary(out, event);
                appendActorSummary(out, sourceActor);
                out << " target_member_index=" << *targetMemberIndex
                    << " target_selected=true"
                    << " needs_armor_hit_roll=" << boolText(needsArmorHitRoll)
                    << " hit_roll_result=false"
                    << " base_ac=" << hitCheck->baseArmorClass
                    << " adjusted_ac=" << hitCheck->adjustedArmorClass
                    << " monster_level=" << hitCheck->monsterLevel
                    << " attack_bonus_used=" << hitCheck->attackBonus
                    << " bolster_affects_ac=" << boolText(hitCheck->bolsterAffectsArmorClass);
                if (pTargetMember != nullptr)
                {
                    appendMemberDefenseSummary(out, *pTargetMember, context.pRuntime);
                }
                gameplayCombatTraceWrite(out.str());
            });
            continue;
        }

        const bool ignorePhysicalDamage =
            pTargetMember != nullptr
            && pTargetMember->physicalDamageImmune
            && event.damageType == CombatDamageType::Physical;

        if (ignorePhysicalDamage)
        {
            GAMEPLAY_COMBAT_TRACE_BLOCK(
            {
                std::ostringstream out;
                out << "monster_attack_result result=immune";
                appendCombatEventSummary(out, event);
                appendActorSummary(out, sourceActor);
                out << " target_member_index=";
                if (targetMemberIndex)
                {
                    out << *targetMemberIndex;
                }
                else
                {
                    out << "none";
                }
                out << " target_selected=" << boolText(targetMemberIndex.has_value())
                    << " needs_armor_hit_roll=" << boolText(needsArmorHitRoll);
                if (hitCheck)
                {
                    out << " hit_roll_result=" << boolText(hitCheck->hit)
                        << " base_ac=" << hitCheck->baseArmorClass
                        << " adjusted_ac=" << hitCheck->adjustedArmorClass
                        << " monster_level=" << hitCheck->monsterLevel
                        << " attack_bonus_used=" << hitCheck->attackBonus
                        << " bolster_affects_ac=" << boolText(hitCheck->bolsterAffectsArmorClass);
                }
                if (pTargetMember != nullptr)
                {
                    appendMemberDefenseSummary(out, *pTargetMember, context.pRuntime);
                }
                gameplayCombatTraceWrite(out.str());
            });
            continue;
        }

        // Hesper's Mirror Carapace: a chance to send a monster's physical missile (never a spell) back at its shooter,
        // owned by the wearer (the reflected-damage path, which co-op relays), at the damage it would have dealt.
        if (event.type == CombatEventType::PartyProjectileImpact && !event.affectsAllParty && pTargetMember != nullptr
            && targetMemberIndex && pTargetMember->reflectPercent > 0.0f && context.pWorldRuntime != nullptr
            && event.damage > 0 && event.spellId == 0 && !ownMissile)
        {
            std::mt19937 reflectRng = buildMonsterAttackRng(event, 0x7ef1ec7u, animationTicks(context.pRuntime));

            if (std::uniform_real_distribution<float>(0.0f, 100.0f)(reflectRng) < pTargetMember->reflectPercent)
            {
                context.pWorldRuntime->applyReflectedDamageToActor(
                    event.sourceId, event.damage, event.damageType, static_cast<uint32_t>(*targetMemberIndex));
                showHitStatus(context.pRuntime,
                    Engine::tr("{name} sends the missile back", {{"name", pTargetMember->displayName()}}));
                continue;
            }
        }

        const bool isPhysicalProjectile =
            event.type == CombatEventType::PartyProjectileImpact && event.damageType == CombatDamageType::Physical;
        bool damagedParty = false;
        std::vector<DamagedMember> damagedMembers;
        std::vector<size_t> specialAttackMembers;

        if (event.affectsAllParty)
        {
            // The whole party: the MM9 hirelings too (Party::combatant; the members alone without hirelings).
            for (size_t memberIndex = 0; memberIndex < context.party.combatantCount(); ++memberIndex)
            {
                Character *pMember = context.party.combatant(memberIndex);

                if (pMember == nullptr
                    || (pMember->health <= 0
                        && !pMember->conditions.test(static_cast<size_t>(CharacterCondition::Unconscious)))
                    || pMember->conditions.test(static_cast<size_t>(CharacterCondition::Dead))
                    || pMember->conditions.test(static_cast<size_t>(CharacterCondition::Petrified))
                    || pMember->conditions.test(static_cast<size_t>(CharacterCondition::Eradicated)))
                {
                    continue;
                }

                if (pMember->physicalDamageImmune
                    && event.damageType == CombatDamageType::Physical)
                {
                    GAMEPLAY_COMBAT_TRACE_BLOCK(
                    {
                        std::ostringstream out;
                        out << "monster_attack_result result=immune";
                        appendCombatEventSummary(out, event);
                        appendActorSummary(out, sourceActor);
                        out << " target_member_index=" << memberIndex
                            << " target_selected=true"
                            << " affects_all_member=true"
                            << " needs_armor_hit_roll=" << boolText(needsArmorHitRoll);
                        appendMemberDefenseSummary(out, *pMember, context.pRuntime);
                        gameplayCombatTraceWrite(out.str());
                    });
                    continue;
                }

                if (!ownMissile && characterEvadesMonsterImpact(context, *pMember, event, sourceActor, memberIndex))
                {
                    GAMEPLAY_COMBAT_TRACE_BLOCK(
                    {
                        std::ostringstream out;
                        out << "monster_attack_result result=evaded";
                        appendCombatEventSummary(out, event);
                        appendActorSummary(out, sourceActor);
                        out << " target_member_index=" << memberIndex
                            << " target_selected=true"
                            << " affects_all_member=true"
                            << " needs_armor_hit_roll=" << boolText(needsArmorHitRoll);
                        appendMemberDefenseSummary(out, *pMember, context.pRuntime);
                        gameplayCombatTraceWrite(out.str());
                    });
                    showHitStatus(context.pRuntime,
                        Engine::tr("{name} evades damage", {{"name", pMember->displayName()}}));
                    continue;
                }

                specialAttackMembers.push_back(memberIndex);

                const int shieldedDamage = personalShieldPassedDamage(context, event, sourceActor, memberIndex);
                int adjustedDamage = shieldedDamage > 0
                    ? adjustedIncomingDamageForMember(
                        context, event, sourceActor, *pMember, memberIndex, isPhysicalProjectile, shieldedDamage)
                    : 0;
                context.party.setIncomingDamageSource(monsterHitKind(event), damageCause);
                const bool applied = applyMemberHit(context, event, sourceActor, memberIndex, adjustedDamage, true);
                damagedParty = applied || damagedParty;

                GAMEPLAY_COMBAT_TRACE_BLOCK(
                {
                    std::ostringstream out;
                    out << "monster_attack_result result=" << (applied ? "damaged" : "no_damage_applied");
                    appendCombatEventSummary(out, event);
                    appendActorSummary(out, sourceActor);
                    out << " target_member_index=" << memberIndex
                        << " target_selected=true"
                        << " affects_all_member=true"
                        << " needs_armor_hit_roll=" << boolText(needsArmorHitRoll)
                        << " input_damage=" << event.damage
                        << " final_damage=" << adjustedDamage
                        << " resisted_or_adjusted_damage=" << (event.damage - adjustedDamage)
                        << " physical_projectile=" << boolText(isPhysicalProjectile)
                        << " applied=" << boolText(applied);
                    appendMemberDefenseSummary(out, *pMember, context.pRuntime);
                    gameplayCombatTraceWrite(out.str());
                });

                if (applied)
                {
                    damagedMembers.push_back({memberIndex, adjustedDamage});
                    logMonsterHit(context, event, sourceActor, memberIndex, adjustedDamage);
                }
            }
        }
        else
        {
            const bool evaded =
                !ownMissile && pTargetMember != nullptr && targetMemberIndex
                    ? characterEvadesMonsterImpact(context, *pTargetMember, event, sourceActor, *targetMemberIndex)
                    : false;

            if (evaded)
            {
                GAMEPLAY_COMBAT_TRACE_BLOCK(
                {
                    std::ostringstream out;
                    out << "monster_attack_result result=evaded";
                    appendCombatEventSummary(out, event);
                    appendActorSummary(out, sourceActor);
                    out << " target_member_index=" << (targetMemberIndex ? std::to_string(*targetMemberIndex) : "none")
                        << " target_selected=" << boolText(targetMemberIndex.has_value())
                        << " affects_all_member=false"
                        << " needs_armor_hit_roll=" << boolText(needsArmorHitRoll);
                    if (hitCheck)
                    {
                        out << " hit_roll_result=" << boolText(hitCheck->hit)
                            << " base_ac=" << hitCheck->baseArmorClass
                            << " adjusted_ac=" << hitCheck->adjustedArmorClass
                            << " monster_level=" << hitCheck->monsterLevel
                            << " attack_bonus_used=" << hitCheck->attackBonus
                            << " bolster_affects_ac=" << boolText(hitCheck->bolsterAffectsArmorClass);
                    }
                    if (pTargetMember != nullptr)
                    {
                        appendMemberDefenseSummary(out, *pTargetMember, context.pRuntime);
                    }
                    gameplayCombatTraceWrite(out.str());
                });
                showHitStatus(context.pRuntime,
                    Engine::tr("{name} evades damage", {{"name", pTargetMember->displayName()}}));
            }

            if (!evaded && targetMemberIndex.has_value())
            {
                specialAttackMembers.push_back(*targetMemberIndex);
            }

            // After the evasion roll, so an evaded hit leaves the personal shield untouched.
            const int shieldedDamage = pTargetMember != nullptr && targetMemberIndex && !evaded
                ? personalShieldPassedDamage(context, event, sourceActor, *targetMemberIndex)
                : event.damage;
            int adjustedDamage =
                pTargetMember != nullptr && targetMemberIndex
                    ? (shieldedDamage > 0
                        ? adjustedIncomingDamageForMember(
                            context,
                            event,
                            sourceActor,
                            *pTargetMember,
                            *targetMemberIndex,
                            isPhysicalProjectile,
                            shieldedDamage,
                            coverHalved)
                        : 0)
                    : event.damage;

            if (targetMemberIndex && !evaded)
            {
                context.party.setIncomingDamageSource(monsterHitKind(event), damageCause);
            }

            damagedParty = targetMemberIndex
                ? (!evaded && applyMemberHit(context, event, sourceActor, *targetMemberIndex, adjustedDamage, false))
                : false;

            if (!evaded)
            {
                GAMEPLAY_COMBAT_TRACE_BLOCK(
                {
                    std::ostringstream out;
                    out << "monster_attack_result result=" << (damagedParty ? "damaged" : "no_damage_applied");
                    appendCombatEventSummary(out, event);
                    appendActorSummary(out, sourceActor);
                    out << " target_member_index=" << (targetMemberIndex ? std::to_string(*targetMemberIndex) : "none")
                        << " target_selected=" << boolText(targetMemberIndex.has_value())
                        << " affects_all_member=false"
                        << " needs_armor_hit_roll=" << boolText(needsArmorHitRoll);
                    if (hitCheck)
                    {
                        out << " hit_roll_result=" << boolText(hitCheck->hit)
                            << " base_ac=" << hitCheck->baseArmorClass
                            << " adjusted_ac=" << hitCheck->adjustedArmorClass
                            << " monster_level=" << hitCheck->monsterLevel
                            << " attack_bonus_used=" << hitCheck->attackBonus
                            << " bolster_affects_ac=" << boolText(hitCheck->bolsterAffectsArmorClass);
                    }
                    out << " input_damage=" << event.damage
                        << " final_damage=" << adjustedDamage
                        << " resisted_or_adjusted_damage=" << (event.damage - adjustedDamage)
                        << " physical_projectile=" << boolText(isPhysicalProjectile)
                        << " applied=" << boolText(damagedParty);
                    if (pTargetMember != nullptr)
                    {
                        appendMemberDefenseSummary(out, *pTargetMember, context.pRuntime);
                    }
                    gameplayCombatTraceWrite(out.str());
                });
            }

            if (damagedParty && targetMemberIndex.has_value())
            {
                damagedMembers.push_back({*targetMemberIndex, adjustedDamage});
                logMonsterHit(context, event, sourceActor, *targetMemberIndex, adjustedDamage);
            }
        }

        if (damagedParty)
        {
            // Physical projectiles use the same armor-impact path as melee hits.
            if (event.type == CombatEventType::MonsterMeleeImpact || isPhysicalProjectile)
            {
                for (const DamagedMember &damagedMember : damagedMembers)
                {
                    context.party.requestDamageImpactSoundForMember(damagedMember.memberIndex);
                }
            }

            for (const DamagedMember &damagedMember : damagedMembers)
            {
                applyIncomingHitSideEffects(context, damagedMember.memberIndex);
                applyPainReflection(context, event, damagedMember.memberIndex, damagedMember.damage);

                if (sourceActor)
                {
                    context.party.rules().combat.applyMonsterHitEffects(
                        context.party,
                        context.pWorldRuntime,
                        damagedMember.memberIndex,
                        sourceActor->rulesetFacts,
                        sourceActor->actorId,
                        damagedMember.damage,
                        event.damageType,
                        context.pStruckParty);
                }
            }

            if (sourceActor)
            {
                for (size_t memberIndex : specialAttackMembers)
                {
                    applyMonsterSpecialAttack(context, event, *sourceActor, memberIndex);
                }
            }

            if (event.affectsAllParty)
            {
                triggerPortraitFaceAnimationForAllLivingMembers(context.pRuntime, FaceAnimationId::DamagedParty);
                playSpeechReaction(context.pRuntime, context.party.activeMemberIndex(), SpeechId::DamagedParty, false);
            }
            else
            {
                triggerPortraitFaceAnimation(context.pRuntime, *targetMemberIndex, FaceAnimationId::Damaged);
            }
        }
        else if (sourceActor)
        {
            for (size_t memberIndex : specialAttackMembers)
            {
                applyMonsterSpecialAttack(context, event, *sourceActor, memberIndex);
            }
        }
    }
}

void GameplayCombatController::clear()
{
    m_pendingCombatEvents.clear();
}

void GameplayCombatController::recordMonsterMeleeImpact(uint32_t sourceId, int damage)
{
    queueCombatEvent(
        buildMonsterMeleeImpactEvent(
            sourceId,
            damage,
            0,
            CombatDamageType::Physical,
            GameplayActorAttackAbility::Attack1));
}

void GameplayCombatController::recordMonsterMeleeImpact(uint32_t sourceId, int damage, int attackBonus)
{
    queueCombatEvent(
        buildMonsterMeleeImpactEvent(
            sourceId,
            damage,
            attackBonus,
            CombatDamageType::Physical,
            GameplayActorAttackAbility::Attack1));
}

void GameplayCombatController::recordMonsterMeleeImpact(
    uint32_t sourceId,
    int damage,
    int attackBonus,
    CombatDamageType damageType,
    GameplayActorAttackAbility ability)
{
    queueCombatEvent(
        buildMonsterMeleeImpactEvent(sourceId, damage, attackBonus, damageType, ability));
}

void GameplayCombatController::recordMonsterRangedRelease(
    uint32_t sourceId,
    int damage)
{
    recordMonsterRangedRelease(sourceId, damage, CombatDamageType::Physical);
}

void GameplayCombatController::recordMonsterRangedRelease(
    uint32_t sourceId,
    int damage,
    CombatDamageType damageType)
{
    queueCombatEvent(buildMonsterRangedReleaseEvent(sourceId, damage, damageType));
}

void GameplayCombatController::recordPartyProjectileImpact(
    uint32_t sourceId,
    int damage,
    int spellId,
    bool affectsAllParty)
{
    recordPartyProjectileImpact(sourceId, damage, spellId, affectsAllParty, CombatDamageType::Physical);
}

void GameplayCombatController::recordPartyProjectileImpact(
    uint32_t sourceId,
    int damage,
    int spellId,
    bool affectsAllParty,
    CombatDamageType damageType)
{
    recordPartyProjectileImpact(sourceId, damage, 0, spellId, affectsAllParty, damageType);
}

void GameplayCombatController::recordPartyProjectileImpact(
    uint32_t sourceId,
    int damage,
    int attackBonus,
    int spellId,
    bool affectsAllParty,
    CombatDamageType damageType)
{
    recordPartyProjectileImpact(
        sourceId,
        damage,
        attackBonus,
        spellId,
        affectsAllParty,
        damageType,
        GameplayActorAttackAbility::Attack1);
}

void GameplayCombatController::recordPartyProjectileImpact(
    uint32_t sourceId,
    int damage,
    int attackBonus,
    int spellId,
    bool affectsAllParty,
    CombatDamageType damageType,
    GameplayActorAttackAbility ability,
    float firedDistance)
{
    queueCombatEvent(
        buildPartyProjectileImpactEvent(sourceId, damage, attackBonus, spellId, affectsAllParty, damageType, ability));
    m_pendingCombatEvents.back().firedDistance = firedDistance;
}

void GameplayCombatController::recordPartyProjectileImpact(
    const GameplayProjectileService::ProjectileState &projectile,
    int damage,
    bool affectsAllParty,
    GameplayActorAttackAbility ability,
    float blastDistance)
{
    recordPartyProjectileImpact(
        projectile.sourceId,
        damage,
        projectile.attackBonus,
        projectile.spellId,
        affectsAllParty,
        projectile.damageType,
        ability,
        projectile.firedDistance);
    CombatEvent &event = m_pendingCombatEvents.back();
    event.sourceKind = projectile.sourceKind;
    event.partyBlast = projectile.partyBlast;
    event.blastDistance = blastDistance;
}

void GameplayCombatController::recordMonsterBlastImpact(
    uint32_t sourceId,
    int damage,
    CombatDamageType damageType,
    bool deathBlast)
{
    queueCombatEvent(buildPartyProjectileImpactEvent(
        sourceId, damage, 0, 0, true, damageType, GameplayActorAttackAbility::Attack1));
    m_pendingCombatEvents.back().deathBlast = deathBlast;
}

void GameplayCombatController::recordPartyProjectileActorImpact(
    uint32_t sourceId,
    uint32_t sourcePartyMemberIndex,
    uint32_t targetActorId,
    int damage,
    CombatDamageType damageType,
    int spellId,
    bool hit,
    bool killed,
    bool critical,
    std::shared_ptr<bool> hitCredit,
    double weaponDamage,
    CombatDamageType infusionType,
    bool execution)
{
    CombatEvent event = buildPartyProjectileActorImpactEvent(
        sourceId,
        sourcePartyMemberIndex,
        targetActorId,
        damage,
        damageType,
        spellId,
        hit,
        killed,
        critical,
        std::move(hitCredit));
    event.weaponDamage = hit ? weaponDamage : 0.0;
    event.execution = execution;
    event.infusionType = hit ? infusionType : CombatDamageType::Physical;
    queueCombatEvent(std::move(event));
}

const std::vector<GameplayCombatController::CombatEvent> &GameplayCombatController::pendingCombatEvents() const
{
    return m_pendingCombatEvents;
}

void GameplayCombatController::clearPendingCombatEvents()
{
    m_pendingCombatEvents.clear();
}

void GameplayCombatController::handleAndClearPendingCombatEvents(PendingCombatEventContext &context)
{
    handlePendingCombatEvents(context, m_pendingCombatEvents);
    m_pendingCombatEvents.clear();
}

void GameplayCombatController::handleAndClearPendingCombatEvents(
    const std::function<Party *(PlayerId)> &partyOf,
    IGameplayWorldRuntime *pWorldRuntime,
    GameplayScreenRuntime *pLocalRuntime,
    const CoverBetweenPlayers &cover)
{
    // `partyOf` also puts the party's own rule values in play, so it is asked anew at each change of party.
    const auto coverByOthers = [&](PlayerId struck, const CombatEvent &event, const Character &target)
    {
        const std::vector<PlayerId> others = cover.coverersFor(struck);

        if (others.empty())
        {
            return false;
        }

        const Party *pStruckParty = partyOf(struck);
        // A stream of its own: the struck party's rolls stay as they are without other players.
        std::mt19937 rng = buildMonsterAttackRng(event, 0x3c6ef35fu, animationTicks(pLocalRuntime));
        std::optional<PlayerId> coverer;
        size_t covererMember = 0;
        int covererHealth = 0;

        for (PlayerId player : others)
        {
            const Party *pParty = partyOf(player);
            const std::optional<CoverOutcome> outcome = pParty != nullptr
                ? pParty->rules().combat.rollCover(
                    *pParty, MonsterAttackCover {std::nullopt, event.spellId != 0, event.damageType, &rng})
                : std::nullopt;

            if (outcome && (!coverer || pParty->members()[outcome->memberIndex].health > covererHealth))
            {
                coverer = player;
                covererMember = outcome->memberIndex;
                covererHealth = pParty->members()[outcome->memberIndex].health;
            }
        }

        if (coverer)
        {
            Party &party = *partyOf(*coverer);
            party.rules().combat.coverTaken(party, covererMember, rng);
            const Character &member = party.members()[covererMember];
            const std::string text = coverText(member, &target);

            for (PlayerId player : {*coverer, struck})
            {
                if (player == LocalPlayer)
                {
                    showHitStatus(pLocalRuntime, text);
                }
                else if (cover.tell)
                {
                    cover.tell(player, text);
                }
            }

            logCover(member, &target);

            if (*coverer == LocalPlayer)
            {
                triggerPortraitFaceAnimation(pLocalRuntime, covererMember, FaceAnimationId::SkillIncreased);
            }

            // The whole blow, against the coverer's own defences, as within one party.
            PendingCombatEventContext context{
                .party = party,
                .pWorldRuntime = pWorldRuntime,
                .pRuntime = *coverer == LocalPlayer ? pLocalRuntime : nullptr,
                .coveringMember = covererMember,
                .pStruckParty = pStruckParty,
            };
            handlePendingCombatEvents(context, {event});
        }

        partyOf(struck);
        return coverer.has_value();
    };
    const std::vector<CombatEvent> events = std::move(m_pendingCombatEvents);
    m_pendingCombatEvents.clear();
    std::vector<PlayerId> players;

    for (const CombatEvent &event : events)
    {
        if (std::find(players.begin(), players.end(), event.player) == players.end())
        {
            players.push_back(event.player);
        }
    }

    for (PlayerId player : players)
    {
        Party *pParty = partyOf(player);

        if (pParty == nullptr)
        {
            continue;
        }

        // With several players a party that is down is out of the fight until a friend brings it back or it
        // returns to the arrival point (2026-11-21): no missile, blast, death explosion or charge hurts it further,
        // so that a heal is still enough and a friend's Fireball beside it is no punishment for the rescue.
        if (!pParty->hasActableMember())
        {
            continue;
        }

        std::vector<CombatEvent> playerEvents;
        std::copy_if(events.begin(), events.end(), std::back_inserter(playerEvents),
            [player](const CombatEvent &event) { return event.player == player; });
        PendingCombatEventContext context{
            .party = *pParty,
            .pWorldRuntime = pWorldRuntime,
            .pRuntime = player == LocalPlayer ? pLocalRuntime : nullptr,
        };

        if (cover.coverersFor)
        {
            context.coverByOthers = [&coverByOthers, player](const CombatEvent &event, const Character &target)
            {
                return coverByOthers(player, event, target);
            };
        }

        if (player != LocalPlayer && cover.tell)
        {
            context.tellPlayer = [&cover, player](const std::string &text)
            {
                cover.tell(player, text);
            };
        }

        handlePendingCombatEvents(context, playerEvents);
    }

    // As the one-party form: nothing recorded while events were handled is kept.
    m_pendingCombatEvents.clear();
}

void GameplayCombatController::setRecordingPlayer(PlayerId player)
{
    m_recordingPlayer = player;
}

void GameplayCombatController::queueCombatEvent(CombatEvent event)
{
    event.player = m_recordingPlayer;
    m_pendingCombatEvents.push_back(std::move(event));
}
} // namespace OpenYAMM::Game
